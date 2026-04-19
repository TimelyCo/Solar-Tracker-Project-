# API Reference

## Base URL
```
http://localhost:5000/api
```

## Solar Position

### GET `/api/solar-position`
Calculate sun position for given coordinates and time.

**Parameters:**
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| lat | float | 30.3165 | Latitude (degrees, +N) |
| lng | float | 78.0322 | Longitude (degrees, +E) |
| tz | float | 5.5 | Timezone UTC offset |
| datetime | string | now | ISO datetime |

**Response:**
```json
{
    "position": {
        "azimuth": 180.5,
        "elevation": 45.3,
        "zenith": 44.7,
        "declination": -15.2,
        "hour_angle": 5.3,
        "equation_of_time": -12.4,
        "sunrise": 6.85,
        "sunset": 17.52,
        "day_length": 10.67,
        "solar_time": 12.33
    },
    "tracking": {
        "tracking_rotation": 44.7,
        "incidence_angle": 5.2,
        "is_daytime": true
    },
    "irradiance": 856.3,
    "optimal_tilt": 45.5
}
```

### GET `/api/solar-path`
Get full daily sun trajectory.

**Parameters:** lat, lng, tz, date, interval (minutes)

### GET `/api/annual-paths`
Get sun paths for solstices and equinoxes.

---

## PID Controller

### POST `/api/pid/simulate`
Run PID step response simulation.

**Body:**
```json
{
    "kp": 4.0,
    "ki": 2.0,
    "kd": 0.8,
    "setpoint": 90,
    "duration": 10
}
```

**Response:** Arrays of time, position, setpoint, error, control_signal, p_term, i_term, d_term, and performance metrics.

### GET `/api/pid/tune`
Auto-tune PID parameters.

**Parameters:** method (ziegler_nichols, cohen_coon, moderate)

---

## Performance

### GET `/api/performance/hourly`
Hourly tracked vs fixed comparison.

### GET `/api/performance/experiment`
Full 40-day experimental results with daily, weekly, and overall metrics.

---

## Hardware

### GET `/api/hardware/status`
Connection status and sensor values.

### POST `/api/hardware/connect`
Connect to Arduino. Body: `{"port": "COM3"}` or `{"port": null}` for auto-detect.

### POST `/api/hardware/set-angle`
Set panel angle. Body: `{"angle": 45.0}`

### POST `/api/hardware/command`
Send raw command. Body: `{"command": "PING", "params": []}`

---

## Data Export

### GET `/api/data/export?type=experimental`
Download data as CSV. Types: experimental, hourly, performance, weekly.
