"""
Solar Position Algorithm (SPA) Engine
=====================================
Computes the sun's position (azimuth and elevation) for any given
geographic location, date, and time using simplified astronomical models
based on Michalsky's algorithm and NREL SPA approximations.

Developed: November 2025
Authors: Anmol Raturi, Abhay Bhatt
"""

import math
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Tuple, Optional


class SolarEngine:
    """
    Solar position computation engine.
    
    Implements solar geometry calculations including:
    - Julian date conversion
    - Solar declination and hour angle
    - Equation of time
    - Azimuth and elevation angles
    - Sunrise/sunset times
    - Annual and daily sun path generation
    """

    def __init__(self, latitude: float, longitude: float, timezone_offset: float = 5.5):
        """
        Initialize the solar engine with geographic parameters.
        
        Args:
            latitude: Site latitude in degrees (positive = North)
            longitude: Site longitude in degrees (positive = East)
            timezone_offset: UTC offset in hours (default 5.5 for IST)
        """
        self.latitude = latitude
        self.longitude = longitude
        self.timezone_offset = timezone_offset

    @staticmethod
    def _deg_to_rad(degrees: float) -> float:
        """Convert degrees to radians."""
        return degrees * math.pi / 180.0

    @staticmethod
    def _rad_to_deg(radians: float) -> float:
        """Convert radians to degrees."""
        return radians * 180.0 / math.pi

    @staticmethod
    def julian_date(year: int, month: int, day: int, 
                    hour: int = 12, minute: int = 0, second: int = 0) -> float:
        """
        Calculate Julian Date from calendar date and time.
        
        Uses the algorithm from Meeus (1991) "Astronomical Algorithms".
        
        Args:
            year, month, day: Calendar date components
            hour, minute, second: Time components (UTC)
            
        Returns:
            Julian Date as float
        """
        if month <= 2:
            year -= 1
            month += 12

        A = int(year / 100)
        B = 2 - A + int(A / 4)

        day_fraction = hour / 24.0 + minute / 1440.0 + second / 86400.0

        jd = (int(365.25 * (year + 4716)) + 
              int(30.6001 * (month + 1)) + 
              day + day_fraction + B - 1524.5)

        return jd

    @staticmethod
    def julian_century(jd: float) -> float:
        """
        Calculate Julian Century from Julian Date.
        
        Args:
            jd: Julian Date
            
        Returns:
            Julian Century (T) relative to J2000.0
        """
        return (jd - 2451545.0) / 36525.0

    def solar_declination(self, day_of_year: int) -> float:
        """
        Calculate solar declination angle using the Spencer (1971) formula.
        
        The declination is the angle between the sun's rays and the
        equatorial plane. It varies between ±23.45° throughout the year.
        
        Args:
            day_of_year: Day number (1-365/366)
            
        Returns:
            Solar declination in degrees
        """
        # Fractional year in radians (Spencer's formula)
        gamma = 2 * math.pi * (day_of_year - 1) / 365.0

        # Declination in radians (more accurate Spencer coefficients)
        declination = (0.006918 
                      - 0.399912 * math.cos(gamma) 
                      + 0.070257 * math.sin(gamma)
                      - 0.006758 * math.cos(2 * gamma) 
                      + 0.000907 * math.sin(2 * gamma)
                      - 0.002697 * math.cos(3 * gamma) 
                      + 0.00148 * math.sin(3 * gamma))

        return self._rad_to_deg(declination)

    def equation_of_time(self, day_of_year: int) -> float:
        """
        Calculate the Equation of Time (EoT) in minutes.
        
        The EoT accounts for the eccentricity of Earth's orbit and the
        tilt of Earth's axis, causing solar noon to differ from clock noon.
        
        Args:
            day_of_year: Day number (1-365/366)
            
        Returns:
            Equation of Time in minutes
        """
        gamma = 2 * math.pi * (day_of_year - 1) / 365.0

        eot = 229.18 * (0.000075 
                       + 0.001868 * math.cos(gamma)
                       - 0.032077 * math.sin(gamma)
                       - 0.014615 * math.cos(2 * gamma)
                       - 0.04089 * math.sin(2 * gamma))

        return eot

    def solar_noon(self, day_of_year: int) -> float:
        """
        Calculate solar noon in local time (hours).
        
        Args:
            day_of_year: Day number (1-365/366)
            
        Returns:
            Solar noon in decimal hours (local time)
        """
        eot = self.equation_of_time(day_of_year)
        # Standard meridian for the timezone
        standard_meridian = self.timezone_offset * 15.0
        # Longitude correction: 4 minutes per degree
        longitude_correction = 4.0 * (standard_meridian - self.longitude)
        
        solar_noon = 12.0 + (longitude_correction - eot) / 60.0
        return solar_noon

    def hour_angle(self, solar_time_hours: float) -> float:
        """
        Calculate the hour angle from solar time.
        
        The hour angle is 0° at solar noon, negative in the morning,
        and positive in the afternoon. Each hour = 15°.
        
        Args:
            solar_time_hours: Solar time in decimal hours
            
        Returns:
            Hour angle in degrees
        """
        return (solar_time_hours - 12.0) * 15.0

    def solar_time(self, local_time_hours: float, day_of_year: int) -> float:
        """
        Convert local clock time to solar time.
        
        Args:
            local_time_hours: Local time in decimal hours
            day_of_year: Day number (1-365/366)
            
        Returns:
            Solar time in decimal hours
        """
        eot = self.equation_of_time(day_of_year)
        standard_meridian = self.timezone_offset * 15.0
        longitude_correction = 4.0 * (self.longitude - standard_meridian)
        
        return local_time_hours + (eot + longitude_correction) / 60.0

    def sun_position(self, dt: datetime) -> Dict[str, float]:
        """
        Calculate the sun's azimuth and elevation for a given datetime.
        
        This is the core computation method that returns the complete
        solar position information.
        
        Args:
            dt: datetime object (should include timezone info or be in local time)
            
        Returns:
            Dictionary with keys:
            - azimuth: Sun azimuth angle in degrees (0° = North, 90° = East)
            - elevation: Sun elevation angle in degrees (0° = horizon, 90° = zenith)
            - zenith: Solar zenith angle in degrees
            - declination: Solar declination in degrees
            - hour_angle: Hour angle in degrees
            - equation_of_time: EoT in minutes
            - sunrise: Sunrise time in decimal hours
            - sunset: Sunset time in decimal hours
            - day_length: Day length in hours
        """
        day_of_year = dt.timetuple().tm_yday
        local_hours = dt.hour + dt.minute / 60.0 + dt.second / 3600.0

        # Solar declination
        decl = self.solar_declination(day_of_year)
        decl_rad = self._deg_to_rad(decl)

        # Equation of time
        eot = self.equation_of_time(day_of_year)

        # Solar time and hour angle
        st = self.solar_time(local_hours, day_of_year)
        ha = self.hour_angle(st)
        ha_rad = self._deg_to_rad(ha)

        # Latitude in radians
        lat_rad = self._deg_to_rad(self.latitude)

        # Solar elevation (altitude) angle
        sin_elevation = (math.sin(lat_rad) * math.sin(decl_rad) +
                        math.cos(lat_rad) * math.cos(decl_rad) * math.cos(ha_rad))
        sin_elevation = max(-1.0, min(1.0, sin_elevation))  # Clamp for numerical safety
        elevation = self._rad_to_deg(math.asin(sin_elevation))

        # Solar zenith angle
        zenith = 90.0 - elevation

        # Solar azimuth angle
        cos_azimuth = ((math.sin(decl_rad) - math.sin(lat_rad) * sin_elevation) /
                       (math.cos(lat_rad) * math.cos(self._deg_to_rad(elevation))))
        cos_azimuth = max(-1.0, min(1.0, cos_azimuth))
        azimuth = self._rad_to_deg(math.acos(cos_azimuth))

        # Adjust azimuth for afternoon (hour angle > 0)
        if ha > 0:
            azimuth = 360.0 - azimuth

        # Sunrise and sunset
        sunrise, sunset = self.sunrise_sunset(day_of_year)
        day_length = sunset - sunrise if sunset > sunrise else 0.0

        return {
            'azimuth': round(azimuth, 4),
            'elevation': round(elevation, 4),
            'zenith': round(zenith, 4),
            'declination': round(decl, 4),
            'hour_angle': round(ha, 4),
            'equation_of_time': round(eot, 4),
            'sunrise': round(sunrise, 4),
            'sunset': round(sunset, 4),
            'day_length': round(day_length, 4),
            'solar_time': round(st, 4)
        }

    def sunrise_sunset(self, day_of_year: int) -> Tuple[float, float]:
        """
        Calculate sunrise and sunset times in local time (decimal hours).
        
        Uses the standard formula with atmospheric refraction correction
        (solar zenith = 90.833° at sunrise/sunset).
        
        Args:
            day_of_year: Day number (1-365/366)
            
        Returns:
            Tuple of (sunrise, sunset) in decimal hours (local time)
        """
        decl = self.solar_declination(day_of_year)
        decl_rad = self._deg_to_rad(decl)
        lat_rad = self._deg_to_rad(self.latitude)

        # Hour angle at sunrise/sunset (with refraction correction)
        # Standard refraction correction: -0.833°
        zenith_rad = self._deg_to_rad(90.833)
        
        cos_ha = ((math.cos(zenith_rad) - math.sin(lat_rad) * math.sin(decl_rad)) /
                  (math.cos(lat_rad) * math.cos(decl_rad)))

        # Check for polar day/night
        if cos_ha > 1.0:
            return (12.0, 12.0)  # Polar night
        elif cos_ha < -1.0:
            return (0.0, 24.0)  # Midnight sun

        ha_sunrise = self._rad_to_deg(math.acos(cos_ha))
        
        noon = self.solar_noon(day_of_year)
        sunrise = noon - ha_sunrise / 15.0
        sunset = noon + ha_sunrise / 15.0

        return (round(sunrise, 4), round(sunset, 4))

    def daily_sun_path(self, date: datetime, interval_minutes: int = 15) -> List[Dict]:
        """
        Generate the sun's path throughout a full day.
        
        Args:
            date: Date for the sun path
            interval_minutes: Time interval between data points
            
        Returns:
            List of position dictionaries for each time step
        """
        path = []
        for minutes in range(0, 24 * 60, interval_minutes):
            hour = minutes // 60
            minute = minutes % 60
            dt = date.replace(hour=hour, minute=minute, second=0)
            position = self.sun_position(dt)
            position['time'] = f"{hour:02d}:{minute:02d}"
            position['time_decimal'] = round(hour + minute / 60.0, 4)
            path.append(position)
        return path

    def annual_sun_paths(self, year: int, 
                         representative_days: Optional[List[int]] = None) -> Dict[str, List]:
        """
        Generate sun paths for representative days throughout the year.
        
        Useful for visualizing the annual variation in the sun's trajectory.
        
        Args:
            year: Year for calculation
            representative_days: List of day-of-year values (default: solstices + equinoxes)
            
        Returns:
            Dictionary mapping date labels to sun path data
        """
        if representative_days is None:
            # Solstices and equinoxes (approximate)
            representative_days = [
                (21, "Winter Solstice (Dec 21)"),
                (80, "Spring Equinox (Mar 21)"),
                (172, "Summer Solstice (Jun 21)"),
                (266, "Autumn Equinox (Sep 23)")
            ]

        result = {}
        for doy, label in representative_days:
            dt = datetime(year, 1, 1) + timedelta(days=doy - 1)
            path = self.daily_sun_path(dt, interval_minutes=30)
            result[label] = path

        return result

    def optimal_panel_angle(self, day_of_year: int) -> float:
        """
        Calculate optimal fixed-tilt panel angle for a given day.
        
        For a south-facing panel (northern hemisphere), the optimal 
        tilt is approximately equal to the latitude minus the declination.
        
        Args:
            day_of_year: Day number (1-365/366)
            
        Returns:
            Optimal tilt angle in degrees from horizontal
        """
        decl = self.solar_declination(day_of_year)
        optimal_tilt = self.latitude - decl
        return round(max(0, min(90, optimal_tilt)), 2)

    def tracking_angles(self, dt: datetime) -> Dict[str, float]:
        """
        Calculate the required panel orientation for maximum solar capture.
        
        For a single-axis tracker (East-West horizontal axis):
        - The tracking angle rotates the panel to face the sun's elevation.
        
        Args:
            dt: Datetime for the calculation
            
        Returns:
            Dictionary with tracking parameters
        """
        pos = self.sun_position(dt)
        
        # For single-axis (E-W) tracker, rotation angle
        # tracks the sun's elevation through the day
        tracking_rotation = 90.0 - pos['elevation'] if pos['elevation'] > 0 else 90.0
        
        # Incidence angle (angle between panel normal and sun direction)
        lat_rad = self._deg_to_rad(self.latitude)
        decl_rad = self._deg_to_rad(pos['declination'])
        ha_rad = self._deg_to_rad(pos['hour_angle'])
        
        # For single-axis tracker aligned N-S
        cos_incidence = math.sqrt(
            1 - (math.cos(decl_rad) * math.sin(ha_rad))**2
        )
        incidence_angle = self._rad_to_deg(math.acos(min(1.0, cos_incidence)))
        
        return {
            'tracking_rotation': round(tracking_rotation, 2),
            'incidence_angle': round(incidence_angle, 2),
            'elevation': pos['elevation'],
            'azimuth': pos['azimuth'],
            'is_daytime': pos['elevation'] > 0
        }

    def compute_irradiance(self, elevation: float, 
                           day_of_year: int,
                           cloud_factor: float = 1.0) -> float:
        """
        Estimate solar irradiance on a surface perpendicular to the sun.
        
        Uses the simplified clear-sky model with atmospheric corrections.
        
        Args:
            elevation: Solar elevation angle in degrees
            day_of_year: Day of year (for sun-earth distance correction)
            cloud_factor: Cloud attenuation factor (0-1, 1=clear sky)
            
        Returns:
            Estimated irradiance in W/m²
        """
        if elevation <= 0:
            return 0.0

        # Solar constant
        I_sc = 1367.0  # W/m²
        
        # Earth-sun distance correction
        gamma = 2 * math.pi * (day_of_year - 1) / 365.0
        distance_factor = (1.00011 + 0.034221 * math.cos(gamma) 
                          + 0.001280 * math.sin(gamma)
                          + 0.000719 * math.cos(2 * gamma) 
                          + 0.000077 * math.sin(2 * gamma))

        # Air mass calculation (Kasten and Young, 1989)
        zenith = 90.0 - elevation
        zenith_rad = self._deg_to_rad(zenith)
        if zenith < 90:
            air_mass = 1.0 / (math.cos(zenith_rad) + 
                             0.50572 * (96.07995 - zenith)**(-1.6364))
        else:
            air_mass = 40.0  # Maximum air mass

        # Atmospheric transmittance (simplified Hottel clear-sky model)
        # For Dehradun elevation ~640m
        altitude_km = 0.640
        a0 = 0.4237 - 0.00821 * (6.0 - altitude_km)**2
        a1 = 0.5055 + 0.00595 * (6.5 - altitude_km)**2
        k = 0.2711 + 0.01858 * (2.5 - altitude_km)**2
        
        transmittance = a0 + a1 * math.exp(-k * air_mass)

        irradiance = I_sc * distance_factor * transmittance * cloud_factor

        return round(max(0, irradiance), 2)


# Convenience functions for API usage
def get_solar_position(latitude: float, longitude: float, 
                       dt: datetime, tz_offset: float = 5.5) -> Dict:
    """Quick function to get solar position for given parameters."""
    engine = SolarEngine(latitude, longitude, tz_offset)
    return engine.sun_position(dt)


def get_daily_path(latitude: float, longitude: float,
                   date: datetime, tz_offset: float = 5.5) -> List[Dict]:
    """Quick function to get full daily sun path."""
    engine = SolarEngine(latitude, longitude, tz_offset)
    return engine.daily_sun_path(date)


if __name__ == "__main__":
    # Test with Dehradun coordinates
    engine = SolarEngine(30.3165, 78.0322, 5.5)  # Dehradun, India
    
    test_dt = datetime(2026, 1, 15, 12, 0, 0)
    pos = engine.sun_position(test_dt)
    
    print("=" * 60)
    print(f"Solar Position for Dehradun at {test_dt}")
    print("=" * 60)
    for key, value in pos.items():
        print(f"  {key:>20s}: {value}")
    
    print(f"\n  Optimal Tilt Angle: {engine.optimal_panel_angle(test_dt.timetuple().tm_yday)}°")
    
    # Tracking angles
    tracking = engine.tracking_angles(test_dt)
    print(f"\n  Tracking Rotation: {tracking['tracking_rotation']}°")
    print(f"  Incidence Angle: {tracking['incidence_angle']}°")
    
    # Irradiance
    irr = engine.compute_irradiance(pos['elevation'], test_dt.timetuple().tm_yday)
    print(f"  Clear-sky Irradiance: {irr} W/m²")
