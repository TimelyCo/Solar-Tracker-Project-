# Software Application with Hardware Integration for Optimized Solar Panel Positioning Using PID Control and Solar Path Algorithms

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)](https://flask.palletsprojects.com)
[![Arduino](https://img.shields.io/badge/Arduino-Uno-teal.svg)](https://arduino.cc)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> A comprehensive solar tracking system that integrates software algorithms with hardware control for maximized solar energy capture using PID control loops and astronomical solar path calculations.

**Team**: Anmol Raturi (2218382, Sec C1) • Abhay Bhatt (2218125, Sec B2)  
**Institution**: Graphic Era Hill University, Dehradun  
**Duration**: August 2025 – April 2026

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Screenshots](#screenshots)
- [Installation](#installation)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [API Reference](#api-reference)
- [Hardware Setup](#hardware-setup)
- [Experimental Results](#experimental-results)
- [Technologies](#technologies)
- [References](#references)

---

## 🌟 Overview

This project addresses the efficiency limitations of static solar panel installations by implementing an intelligent single-axis solar tracking system. The system combines:

1. **Solar Position Algorithm (SPA)** — Computes the sun's azimuth and elevation for any location using astronomical calculations (Michalsky's algorithm, Spencer's formula)
2. **PID Controller** — Provides smooth, stable motor actuation with anti-windup protection and derivative filtering
3. **Hardware Integration** — Arduino-based prototype with servo motors, LDR sensors, and position feedback
4. **Interactive Web Dashboard** — Real-time visualization, PID tuning, performance analysis, and data export

The system improves energy capture by **20-35%** compared to fixed-tilt panels, validated through a 40-day field experiment in Dehradun, India.

---

## ✨ Features

### Software
- 🌞 **Solar Path Calculation** — Accurate sun position for any location/date/time
- 🎛️ **PID Simulation** — Interactive controller tuning with step response analysis
- 📊 **Performance Dashboard** — Real-time charts comparing tracked vs. fixed panels
- 📈 **40-Day Experiment** — Complete experimental data with daily/weekly/monthly analysis
- 🔧 **Hardware Control** — Serial communication protocol with Arduino
- 📥 **Data Export** — CSV/JSON data export for further analysis

### Hardware
- ⚙️ **Servo Motor Control** — Precise single-axis rotation (0°–180°)
- 💡 **4× LDR Sensors** — Light intensity measurement for backup tracking
- 📐 **Position Feedback** — Potentiometer-based angle verification
- 🌡️ **Temperature Monitoring** — LM35 sensor for environmental data
- 🛡️ **Safety Features** — Emergency stop, mechanical limits, homing sequence

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│           Web Dashboard (Frontend)              │
│  HTML5 + CSS3 + JavaScript + Chart.js           │
│  - Sun Path Canvas Visualization                │
│  - PID Tuning Sliders + Response Charts         │
│  - Performance Comparison Dashboard             │
│  - Hardware Control Panel                       │
└──────────────────┬──────────────────────────────┘
                   │ REST API (HTTP/JSON)
┌──────────────────┴──────────────────────────────┐
│           Python Flask Backend                  │
│  - Solar Position Engine (SPA)                  │
│  - PID Controller + Motor Simulator             │
│  - Serial Communication Handler                 │
│  - Data Logger + Performance Analyzer           │
└──────────────────┬──────────────────────────────┘
                   │ Serial (USB, 9600 baud)
┌──────────────────┴──────────────────────────────┐
│           Arduino Firmware                      │
│  - Servo Motor Driver                           │
│  - LDR Sensor Reader                            │
│  - PID Tracking Algorithm                       │
│  - Command/Telemetry Protocol                   │
└─────────────────────────────────────────────────┘
```

---

## 🚀 Installation

### Prerequisites
- Python 3.9 or higher
- Arduino IDE (for firmware upload)
- Modern web browser (Chrome, Firefox, Edge)

### Backend Setup

```bash
# Clone the repository
git clone https://github.com/your-repo/solar-tracker.git
cd solar-tracker

# Create virtual environment
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

### Arduino Firmware (Optional — for hardware)
1. Open `firmware/solar_tracker/solar_tracker.ino` in Arduino IDE
2. Select Board: Arduino Uno
3. Select Port: (your COM port)
4. Upload

### Run the Application

```bash
cd backend
python app.py
```

Open your browser and visit: **http://localhost:5000**

> The system works fully without hardware (uses simulation mode).

---

## 📁 Project Structure

```
FinalYear-Project/
├── backend/
│   ├── app.py                  # Flask API server
│   ├── solar_engine.py         # Solar Position Algorithm (SPA)
│   ├── pid_controller.py       # PID controller + simulator
│   ├── serial_comm.py          # Arduino serial communication
│   ├── data_logger.py          # CSV data logging
│   └── performance_analyzer.py # Tracked vs. fixed comparison
│
├── frontend/
│   ├── index.html              # Dashboard UI
│   ├── css/
│   │   └── style.css           # Design system (dark theme)
│   └── js/
│       ├── app.js              # Application logic
│       ├── solar-viz.js        # Sun path canvas visualization
│       ├── pid-viz.js          # PID response charts
│       └── charts.js           # Performance charts
│
├── firmware/
│   └── solar_tracker/
│       └── solar_tracker.ino   # Arduino firmware
│
├── data/
│   ├── experimental_results.csv
│   ├── performance_comparison.csv
│   ├── weekly_results.csv
│   └── hourly_sample.csv
│
├── docs/
│   ├── system_architecture.md
│   ├── api_reference.md
│   ├── hardware_setup.md
│   └── pid_tuning_guide.md
│
├── requirements.txt
├── PROJECT_TIMELINE.md
└── README.md
```

---

## 🔌 API Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/solar-position` | GET | Get sun position (azimuth, elevation) |
| `/api/solar-path` | GET | Full daily sun trajectory |
| `/api/pid/simulate` | POST | Run PID step response simulation |
| `/api/pid/tune` | GET | Get auto-tuned PID parameters |
| `/api/performance/hourly` | GET | Hourly tracked vs. fixed comparison |
| `/api/performance/experiment` | GET | 40-day experimental results |
| `/api/hardware/status` | GET | Hardware connection status |
| `/api/hardware/set-angle` | POST | Set panel angle |
| `/api/data/export` | GET | Download data as CSV |

---

## 🔬 Experimental Results

**Location**: Dehradun, India (30.32°N, 78.02°E, 640m elevation)  
**Duration**: 40 days (January 5 – February 13, 2026)  
**Setup**: Tracked panel vs. fixed panel (30° tilt, south-facing)

### Key Findings

| Metric | Tracked | Fixed | Improvement |
|--------|---------|-------|-------------|
| Avg. Daily Energy | ~12-15 Wh | ~9-11 Wh | +25-35% |
| Peak Power | Higher morning/evening capture | Drops off at angles | Significant |
| Consistency | Stable output profile | Bell curve only | Better utilization |

The tracked panel showed consistent improvement across all weather conditions, with the largest gains during early morning and late afternoon periods when the angle of incidence is most unfavorable for fixed panels.

---

## 🛠️ Technologies

| Component | Technology |
|-----------|-----------|
| Backend | Python 3.9+, Flask, NumPy, Pandas |
| Frontend | HTML5, CSS3, JavaScript ES6+, Chart.js |
| Firmware | Arduino C++, Servo library |
| Hardware | Arduino Uno, SG90 Servo, LDR, LM35, Potentiometer |
| Communication | Serial (USB), REST API |

---

## 📚 References

1. Hussein, M. H. et al. "Design and Implementation of a Single-Axis Solar Tracker" — IEEE Trans. Sustainable Energy, 2016
2. Zhao, L. & Xie, T. "Analysis of Single-Axis Solar Tracker Performance" — Renewable Energy, 2017
3. Michalsky, J. J. "The Astronomical Almanac's Algorithm for Approximate Solar Position" — Solar Energy, 1988
4. Reda, I. & Andreas, A. "Solar Position Algorithm for Solar Radiation Applications" — NREL, 2012
5. Ogata, K. "Modern Control Engineering" — 5th Edition, Prentice Hall, 2010

---

## 📄 License

This project is developed as a final year project for academic purposes.  
© 2025-2026 Anmol Raturi & Abhay Bhatt, Graphic Era Hill University
