# System Architecture

## Overview

The Solar Tracker system follows a three-tier architecture connecting a web-based GUI, a Python computation backend, and Arduino hardware through well-defined interfaces.

## Architecture Diagram

```
   ┌───────────────────────────────────────────────────────┐
   │                    USER / BROWSER                      │
   └─────────────────────┬─────────────────────────────────┘
                         │ HTTP/HTTPS
   ┌─────────────────────┴─────────────────────────────────┐
   │              FRONTEND LAYER (Client-Side)              │
   │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ │
   │  │ Sun Path │ │   PID    │ │  Perf.   │ │ Hardware │ │
   │  │  Canvas  │ │  Charts  │ │  Charts  │ │ Control  │ │
   │  └──────────┘ └──────────┘ └──────────┘ └──────────┘ │
   │              app.js (Orchestrator)                     │
   └─────────────────────┬─────────────────────────────────┘
                         │ REST API (JSON)
   ┌─────────────────────┴─────────────────────────────────┐
   │               BACKEND LAYER (Flask Server)             │
   │  ┌──────────────┐  ┌───────────────┐  ┌────────────┐ │
   │  │ Solar Engine  │  │ PID Controller│  │ Performance│ │
   │  │ (SPA Algo)    │  │ + Simulator   │  │  Analyzer  │ │
   │  └──────────────┘  └───────────────┘  └────────────┘ │
   │  ┌──────────────┐  ┌───────────────┐                  │
   │  │ Serial Comm  │  │  Data Logger  │                  │
   │  └──────┬───────┘  └───────────────┘                  │
   └─────────┼─────────────────────────────────────────────┘
             │ Serial (USB, 9600 baud)
   ┌─────────┴─────────────────────────────────────────────┐
   │              HARDWARE LAYER (Arduino)                  │
   │  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐       │
   │  │Servo │ │LDR×4 │ │ Pot  │ │LM35  │ │Panel │       │
   │  │Motor │ │Sensor│ │(Fdbk)│ │(Temp)│ │      │       │
   │  └──────┘ └──────┘ └──────┘ └──────┘ └──────┘       │
   └───────────────────────────────────────────────────────┘
```

## Data Flow

1. **Solar Position Calculation**: Backend computes sun azimuth/elevation using the SPA algorithm based on user-specified location and time.

2. **PID Control Loop**: The target panel angle (from SPA) is fed into the PID controller, which computes the motor drive signal to minimize tracking error.

3. **Motor Actuation**: The control signal is sent to the Arduino via serial, which drives the servo motor to the calculated position.

4. **Sensor Feedback**: LDR sensors and potentiometer provide real-time feedback to verify panel alignment and make corrections.

5. **Data Logging**: All sensor readings, motor positions, and performance metrics are logged to CSV files for analysis.

6. **Visualization**: The web dashboard renders real-time charts and visualizations using Canvas and Chart.js.

## Key Design Decisions

- **Algorithm-first tracking**: Uses astronomical calculations as the primary tracking method, with LDR sensors as backup.
- **PID with anti-windup**: Prevents integral saturation when the motor reaches mechanical limits.
- **Simulation fallback**: System operates fully without hardware using simulated responses.
- **Stateless API**: Each API call is independent, enabling multiple simultaneous clients.
