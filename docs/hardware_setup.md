# Hardware Setup Guide

## Components Required

| # | Component | Specification | Approx. Cost (INR) |
|---|-----------|---------------|---------------------|
| 1 | Arduino Uno | ATmega328P, USB-B | ₹450 |
| 2 | Servo Motor | SG90 (micro) or MG996R (torque) | ₹80-350 |
| 3 | LDR × 4 | GL5528, 10KΩ at 10 lux | ₹40 |
| 4 | Resistors × 4 | 10KΩ, 1/4W | ₹20 |
| 5 | Potentiometer | 10KΩ, linear | ₹25 |
| 6 | LM35 | Temperature sensor, TO-92 | ₹50 |
| 7 | Solar Panel | 6V/5W mini panel | ₹300 |
| 8 | Breadboard | Full-size, 830 points | ₹100 |
| 9 | Jumper Wires | Male-to-male ~20pcs | ₹80 |
| 10 | USB Cable | Type-A to Type-B | ₹50 |
| **Total** | | | **~₹1,200 – ₹1,500** |

## Assembly Steps

### Step 1: Connect Servo Motor
- Orange wire (Signal) → Arduino Pin D9
- Red wire (VCC) → Arduino 5V
- Brown wire (GND) → Arduino GND

### Step 2: Connect LDR Sensors
For each LDR (repeat 4 times):
1. Connect one leg of LDR to 5V
2. Connect other leg to 10KΩ resistor (to GND)
3. Connect junction (LDR–Resistor) to analog pin
   - LDR1 (Top-Left) → A0
   - LDR2 (Top-Right) → A1
   - LDR3 (Bottom-Left) → A2
   - LDR4 (Bottom-Right) → A3

### Step 3: Connect Potentiometer
- Left terminal → 5V
- Right terminal → GND
- Wiper (middle) → A4
- Mount on the servo axis to track actual rotation angle

### Step 4: Connect Temperature Sensor
- VCC pin → 5V
- GND pin → GND
- Output pin → A5

### Step 5: Upload Firmware
1. Open Arduino IDE
2. Open `firmware/solar_tracker/solar_tracker.ino`
3. Select Board: `Arduino Uno`
4. Select Port: Your COM port
5. Click Upload

### Step 6: Verify Connection
1. Open Serial Monitor (9600 baud)
2. You should see: `{"status":"ok","message":"Solar Tracker v1.0 Ready"}`
3. Type `<PING>` and press Enter → should respond with pong

## Mounting the Panel

1. Secure the servo motor to a stable base
2. Attach a servo horn to the motor shaft
3. Mount the solar panel frame on the horn
4. Place LDR sensors at four corners of the panel
5. Attach potentiometer to the rotation axis for feedback
6. Ensure free rotation through full 0°-180° range

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Servo jitters | Add 100µF capacitor across servo power |
| No serial response | Check baud rate (9600) and COM port |
| LDR readings constant | Verify voltage divider wiring |
| Motor doesn't move | Check power supply (USB may be insufficient for MG996R) |
