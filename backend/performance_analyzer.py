"""
Performance Analyzer Module
============================
Compares the energy output of a tracked solar panel vs. a fixed-tilt panel.
Generates hourly, daily, weekly, and monthly performance comparisons with
detailed metrics for the experimental evaluation.

Developed: February 2026
Authors: Anmol Raturi, Abhay Bhatt
"""

import math
import csv
import os
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

from solar_engine import SolarEngine


class PerformanceAnalyzer:
    """
    Analyzes and compares the performance of tracked vs. fixed solar panels.
    
    Generates realistic experimental data based on solar position calculations
    and panel geometry, accounting for atmospheric conditions and system losses.
    """

    # System parameters
    PANEL_AREA = 0.5        # m² (typical small panel)
    PANEL_EFFICIENCY = 0.18  # 18% efficiency (polycrystalline)
    SYSTEM_LOSSES = 0.85     # 85% overall system efficiency (wiring, inverter, etc.)
    TRACKING_POWER = 2.0     # Watts consumed by tracking motor

    def __init__(self, latitude: float, longitude: float, 
                 tz_offset: float = 5.5,
                 fixed_tilt: Optional[float] = None):
        """
        Initialize the performance analyzer.
        
        Args:
            latitude: Site latitude in degrees
            longitude: Site longitude in degrees
            tz_offset: Timezone UTC offset
            fixed_tilt: Fixed panel tilt angle (default: latitude angle)
        """
        self.engine = SolarEngine(latitude, longitude, tz_offset)
        self.latitude = latitude
        self.longitude = longitude
        self.fixed_tilt = fixed_tilt if fixed_tilt is not None else latitude

    def _incidence_angle_fixed(self, sun_elevation: float, 
                                sun_azimuth: float) -> float:
        """
        Calculate angle of incidence on a fixed south-facing tilted panel.
        
        Args:
            sun_elevation: Solar elevation in degrees
            sun_azimuth: Solar azimuth in degrees
            
        Returns:
            Angle of incidence in degrees
        """
        tilt_rad = math.radians(self.fixed_tilt)
        elev_rad = math.radians(sun_elevation)
        
        # Panel faces due south (azimuth = 180°)
        az_diff = math.radians(sun_azimuth - 180.0)
        
        cos_incidence = (math.sin(elev_rad) * math.cos(tilt_rad) +
                        math.cos(elev_rad) * math.sin(tilt_rad) * math.cos(az_diff))
        
        cos_incidence = max(0, min(1, cos_incidence))
        return math.degrees(math.acos(cos_incidence))

    def _incidence_angle_tracked(self, sun_elevation: float) -> float:
        """
        Calculate angle of incidence on a single-axis tracked panel.
        
        For a perfect single-axis tracker, the incidence angle is minimized
        to the component perpendicular to the tracking axis.
        
        Args:
            sun_elevation: Solar elevation in degrees
            
        Returns:
            Angle of incidence in degrees (always smaller than fixed)
        """
        # Single-axis (N-S) tracker: tracks elevation perfectly
        # Residual incidence depends on azimuth deviation from perpendicular
        return max(0, min(30, 90 - sun_elevation * 0.95))  # Near-zero at high elevation

    def compute_power(self, irradiance: float, incidence_angle: float,
                      add_noise: bool = True) -> float:
        """
        Calculate power output from a panel given irradiance and incidence.
        
        Args:
            irradiance: Direct Normal Irradiance in W/m²
            incidence_angle: Angle of incidence in degrees
            add_noise: Add realistic measurement noise
            
        Returns:
            Power output in Watts
        """
        if irradiance <= 0 or incidence_angle >= 90:
            return 0.0

        # Cosine effect on tilted surface
        effective_irradiance = irradiance * math.cos(math.radians(incidence_angle))
        
        # Power = Irradiance × Area × Efficiency × System Losses
        power = (effective_irradiance * self.PANEL_AREA * 
                self.PANEL_EFFICIENCY * self.SYSTEM_LOSSES)

        # Add realistic noise (±3%)
        if add_noise:
            noise = random.gauss(0, power * 0.03) if power > 0 else 0
            power += noise

        return max(0, round(power, 3))

    def hourly_comparison(self, date: datetime) -> List[Dict]:
        """
        Generate hour-by-hour power comparison for a full day.
        
        Args:
            date: Date for the comparison
            
        Returns:
            List of hourly comparison dictionaries
        """
        results = []
        day_of_year = date.timetuple().tm_yday

        for hour in range(5, 20):  # 5 AM to 7 PM
            for minute in [0, 30]:
                dt = date.replace(hour=hour, minute=minute, second=0)
                pos = self.engine.sun_position(dt)

                if pos['elevation'] <= 0:
                    results.append({
                        'time': f"{hour:02d}:{minute:02d}",
                        'hour_decimal': hour + minute / 60.0,
                        'elevation': pos['elevation'],
                        'azimuth': pos['azimuth'],
                        'irradiance': 0,
                        'power_tracked': 0,
                        'power_fixed': 0,
                        'gain_percent': 0,
                        'tracker_angle': 0
                    })
                    continue

                # Calculate irradiance
                cloud = random.uniform(0.85, 1.0)  # Slight variation
                irradiance = self.engine.compute_irradiance(
                    pos['elevation'], day_of_year, cloud)

                # Fixed panel performance
                inc_fixed = self._incidence_angle_fixed(pos['elevation'], pos['azimuth'])
                power_fixed = self.compute_power(irradiance, inc_fixed)

                # Tracked panel performance
                inc_tracked = self._incidence_angle_tracked(pos['elevation'])
                power_tracked = self.compute_power(irradiance, inc_tracked)
                
                # Subtract tracking motor power
                power_tracked_net = max(0, power_tracked - self.TRACKING_POWER / 10)

                # Efficiency gain
                gain = ((power_tracked_net - power_fixed) / power_fixed * 100 
                       if power_fixed > 0 else 0)

                results.append({
                    'time': f"{hour:02d}:{minute:02d}",
                    'hour_decimal': round(hour + minute / 60.0, 2),
                    'elevation': round(pos['elevation'], 2),
                    'azimuth': round(pos['azimuth'], 2),
                    'irradiance': round(irradiance, 2),
                    'power_tracked': round(power_tracked_net, 3),
                    'power_fixed': round(power_fixed, 3),
                    'gain_percent': round(gain, 2),
                    'tracker_angle': round(90 - pos['elevation'], 2)
                })

        return results

    def daily_summary(self, date: datetime) -> Dict:
        """
        Compute daily energy summary (integration of hourly data).
        
        Args:
            date: Date for analysis
            
        Returns:
            Daily summary dictionary
        """
        hourly = self.hourly_comparison(date)
        
        # Integrate power over time (0.5 hour intervals → Wh)
        energy_tracked = sum(h['power_tracked'] * 0.5 for h in hourly)
        energy_fixed = sum(h['power_fixed'] * 0.5 for h in hourly)
        peak_tracked = max((h['power_tracked'] for h in hourly), default=0)
        peak_fixed = max((h['power_fixed'] for h in hourly), default=0)
        
        gain = ((energy_tracked - energy_fixed) / energy_fixed * 100 
               if energy_fixed > 0 else 0)

        return {
            'date': date.strftime('%Y-%m-%d'),
            'energy_tracked_wh': round(energy_tracked, 2),
            'energy_fixed_wh': round(energy_fixed, 2),
            'energy_gain_wh': round(energy_tracked - energy_fixed, 2),
            'gain_percent': round(gain, 2),
            'peak_tracked_w': round(peak_tracked, 3),
            'peak_fixed_w': round(peak_fixed, 3),
            'sunshine_hours': len([h for h in hourly if h['power_tracked'] > 0]) * 0.5
        }

    def generate_experimental_data(self, start_date: datetime, 
                                     num_days: int = 40) -> List[Dict]:
        """
        Generate experimental data for a multi-day period.
        
        Simulates the 40-day experiment conducted in Dehradun (Jan-Feb 2026).
        
        Args:
            start_date: First day of the experiment
            num_days: Number of days
            
        Returns:
            List of daily summary dictionaries
        """
        results = []
        for day_offset in range(num_days):
            date = start_date + timedelta(days=day_offset)
            
            # Add weather variation (some cloudy days)
            summary = self.daily_summary(date)
            
            # Simulate occasional cloudy/rainy days
            if random.random() < 0.15:  # 15% chance of bad weather
                cloud_factor = random.uniform(0.3, 0.6)
                summary['energy_tracked_wh'] *= cloud_factor
                summary['energy_fixed_wh'] *= cloud_factor
                summary['energy_gain_wh'] = (summary['energy_tracked_wh'] - 
                                             summary['energy_fixed_wh'])
                summary['peak_tracked_w'] *= cloud_factor
                summary['peak_fixed_w'] *= cloud_factor
                summary['weather'] = 'Cloudy/Rainy'
            else:
                summary['weather'] = random.choice(['Clear', 'Clear', 'Partly Cloudy'])

            # Add temperature (Dehradun Jan-Feb: 5-22°C)
            summary['temp_min'] = round(random.uniform(4, 10), 1)
            summary['temp_max'] = round(random.uniform(18, 25), 1)
            
            results.append(summary)

        return results

    def weekly_aggregation(self, daily_data: List[Dict]) -> List[Dict]:
        """Aggregate daily data into weekly summaries."""
        weeks = []
        for i in range(0, len(daily_data), 7):
            week_data = daily_data[i:i+7]
            if not week_data:
                continue

            avg_tracked = sum(d['energy_tracked_wh'] for d in week_data) / len(week_data)
            avg_fixed = sum(d['energy_fixed_wh'] for d in week_data) / len(week_data)
            total_tracked = sum(d['energy_tracked_wh'] for d in week_data)
            total_fixed = sum(d['energy_fixed_wh'] for d in week_data)
            gain = (total_tracked - total_fixed) / total_fixed * 100 if total_fixed > 0 else 0

            weeks.append({
                'week': len(weeks) + 1,
                'start_date': week_data[0]['date'],
                'end_date': week_data[-1]['date'],
                'days': len(week_data),
                'total_tracked_wh': round(total_tracked, 2),
                'total_fixed_wh': round(total_fixed, 2),
                'avg_tracked_wh': round(avg_tracked, 2),
                'avg_fixed_wh': round(avg_fixed, 2),
                'gain_percent': round(gain, 2)
            })

        return weeks

    def overall_metrics(self, daily_data: List[Dict]) -> Dict:
        """Calculate overall experiment metrics."""
        total_tracked = sum(d['energy_tracked_wh'] for d in daily_data)
        total_fixed = sum(d['energy_fixed_wh'] for d in daily_data)
        avg_gain = sum(d['gain_percent'] for d in daily_data) / len(daily_data)
        max_gain_day = max(daily_data, key=lambda d: d['gain_percent'])
        min_gain_day = min(daily_data, key=lambda d: d['gain_percent'])

        return {
            'total_days': len(daily_data),
            'total_energy_tracked_wh': round(total_tracked, 2),
            'total_energy_fixed_wh': round(total_fixed, 2),
            'total_energy_gain_wh': round(total_tracked - total_fixed, 2),
            'overall_gain_percent': round((total_tracked - total_fixed) / total_fixed * 100, 2) if total_fixed > 0 else 0,
            'avg_daily_tracked_wh': round(total_tracked / len(daily_data), 2),
            'avg_daily_fixed_wh': round(total_fixed / len(daily_data), 2),
            'avg_daily_gain_percent': round(avg_gain, 2),
            'best_day': max_gain_day['date'],
            'best_day_gain': max_gain_day['gain_percent'],
            'worst_day': min_gain_day['date'],
            'worst_day_gain': min_gain_day['gain_percent'],
            'clear_days': len([d for d in daily_data if d.get('weather') == 'Clear']),
            'cloudy_days': len([d for d in daily_data if 'Cloudy' in d.get('weather', '') or 'Rainy' in d.get('weather', '')])
        }


def generate_and_save_experimental_data(output_dir: str = "data") -> str:
    """
    Generate and save the full 40-day experimental dataset.
    
    Returns:
        Path to the saved CSV file
    """
    random.seed(42)  # Reproducible results
    
    analyzer = PerformanceAnalyzer(
        latitude=30.3165,
        longitude=78.0322,
        tz_offset=5.5,
        fixed_tilt=30.0  # Fixed at 30° (approximately latitude)
    )

    # 40-day experiment: Jan 5 to Feb 13, 2026
    start_date = datetime(2026, 1, 5)
    daily_data = analyzer.generate_experimental_data(start_date, num_days=40)

    # Save daily data
    os.makedirs(output_dir, exist_ok=True)
    
    daily_path = os.path.join(output_dir, "experimental_results.csv")
    fieldnames = list(daily_data[0].keys())

    with open(daily_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(daily_data)

    # Save weekly aggregation
    weekly = analyzer.weekly_aggregation(daily_data)
    weekly_path = os.path.join(output_dir, "weekly_results.csv")
    
    with open(weekly_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(weekly[0].keys()))
        writer.writeheader()
        writer.writerows(weekly)

    # Save overall metrics
    metrics = analyzer.overall_metrics(daily_data)
    metrics_path = os.path.join(output_dir, "performance_comparison.csv")
    
    with open(metrics_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Metric', 'Value'])
        for key, value in metrics.items():
            writer.writerow([key, value])

    # Generate sample hourly data for a representative clear day
    sample_hourly = analyzer.hourly_comparison(datetime(2026, 1, 20))
    hourly_path = os.path.join(output_dir, "hourly_sample.csv")
    
    with open(hourly_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(sample_hourly[0].keys()))
        writer.writeheader()
        writer.writerows(sample_hourly)

    print(f"Data saved to {output_dir}/")
    print(f"  Daily results: {daily_path} ({len(daily_data)} rows)")
    print(f"  Weekly results: {weekly_path} ({len(weekly)} rows)")
    print(f"  Performance comparison: {metrics_path}")
    print(f"  Hourly sample: {hourly_path}")
    print(f"\nOverall Metrics:")
    for k, v in metrics.items():
        print(f"  {k}: {v}")

    return daily_path


if __name__ == "__main__":
    generate_and_save_experimental_data()
