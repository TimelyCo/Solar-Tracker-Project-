# Project Development Timeline

## Software Application with Hardware Integration for Optimized Solar Panel Positioning Using PID Control and Solar Path Algorithms

**Team**: Anmol Raturi (2218382) & Abhay Bhatt (2218125)

---

## Phase 1: Research & Literature Survey (August – September 2025)
- Conducted extensive literature review on solar tracking systems
- Studied single-axis vs dual-axis tracker architectures
- Reviewed solar position algorithms: Michalsky's algorithm, NREL SPA, simplified models
- Analyzed existing PID control implementations in embedded systems
- Identified research gaps in low-cost educational prototypes
- Documented findings in the Synopsis Report

### Key Deliverables:
- Synopsis Report submitted
- Literature survey covering 20+ research papers
- Research gap identification and project scope definition

---

## Phase 2: System Design & Architecture (October 2025)
- Designed overall system architecture (Software ↔ Hardware pipeline)
- Selected technology stack: Python/Flask backend, Web-based GUI, Arduino firmware
- Defined serial communication protocol between software and hardware
- Created component block diagrams and data flow diagrams
- Designed the REST API interface between frontend and backend

### Key Deliverables:
- System architecture document
- API specification draft
- Communication protocol design
- Component selection list

---

## Phase 3: Solar Position Algorithm Development (November 2025)
- Implemented the Solar Position Algorithm (SPA) in Python
- Validated calculations against NOAA Solar Calculator data
- Computed azimuth, elevation, sunrise/sunset for any location and date
- Developed Julian date conversion and equation of time calculations
- Tested with Dehradun coordinates (30.32°N, 78.02°E) as baseline

### Key Deliverables:
- `solar_engine.py` — Complete solar position calculation module
- Validation test results against NOAA reference data
- Sun path diagrams for multiple locations

---

## Phase 4: PID Controller Design & Simulation (December 2025)
- Designed the PID control loop for motor actuation
- Implemented configurable Kp, Ki, Kd gains with anti-windup protection
- Developed step response simulation for controller tuning
- Added derivative filtering to reduce noise sensitivity
- Tested controller stability across various setpoint scenarios

### Key Deliverables:
- `pid_controller.py` — Full PID controller with anti-windup
- Step response simulation results
- PID tuning guidelines document
- Stability analysis for selected gain values

---

## Phase 5: Hardware Prototyping & Firmware (January 2026)
- Assembled hardware prototype with Arduino Uno
- Integrated servo motors for single-axis rotation
- Connected 4 LDR sensors for light intensity measurement
- Added potentiometer for position feedback
- Developed Arduino firmware with serial command protocol
- Implemented safety limits, homing sequence, and manual override

### Key Deliverables:
- Working hardware prototype
- `solar_tracker.ino` — Arduino firmware
- Circuit diagram and wiring documentation
- Serial protocol specification

---

## Phase 6: Software-Hardware Integration (February 2026)
- Developed serial communication module in Python
- Implemented auto-detection of Arduino COM port
- Created command/response protocol handler
- Added real-time telemetry parsing and data logging
- Conducted 40-day field experiment in Dehradun
- Collected comparative data: tracked vs. fixed panel performance

### Key Deliverables:
- `serial_comm.py` — Serial communication handler
- `data_logger.py` — CSV data logging system
- 40-day experimental dataset
- Integration test results

---

## Phase 7: Web Dashboard Development (March 2026)
- Designed premium dark-themed web dashboard
- Implemented interactive sun path visualization on HTML5 Canvas
- Built PID tuning interface with real-time response plots
- Created performance comparison charts using Chart.js
- Added hardware monitoring panel with connection status
- Developed location configuration with coordinate input
- Implemented data export functionality

### Key Deliverables:
- Complete web-based GUI dashboard
- Interactive sun path visualizer
- PID tuning interface
- Performance analytics dashboard

---

## Phase 8: Performance Analysis & Documentation (April 2026)
- Analyzed 40-day experimental results
- Computed efficiency gains: tracked vs. fixed panels
- Generated performance comparison reports
- Prepared detailed project documentation
- Wrote research paper for publication
- Created final presentation materials

### Key Deliverables:
- Performance analysis report
- Research paper (IEEE format)
- Final project documentation
- Presentation slides
- Live system demonstration

---

## Summary of Milestones

| Month | Milestone | Status |
|-------|-----------|--------|
| Aug 2025 | Literature Survey Started | ✅ Complete |
| Sep 2025 | Synopsis Report Submitted | ✅ Complete |
| Oct 2025 | System Architecture Designed | ✅ Complete |
| Nov 2025 | Solar Algorithm Implemented | ✅ Complete |
| Dec 2025 | PID Controller Developed | ✅ Complete |
| Jan 2026 | Hardware Prototype Built | ✅ Complete |
| Feb 2026 | Field Experiments Conducted | ✅ Complete |
| Mar 2026 | Web Dashboard Developed | ✅ Complete |
| Apr 2026 | Final Documentation & Analysis | ✅ Complete |
