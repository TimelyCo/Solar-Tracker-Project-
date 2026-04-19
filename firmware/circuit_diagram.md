# Circuit Diagram & Hardware Setup

## Components List

| Component | Qty | Specification | Purpose |
|-----------|-----|---------------|---------|
| Arduino Uno/Nano | 1 | ATmega328P | Main controller |
| Servo Motor | 1 | SG90 or MG996R | Panel rotation |
| LDR (Light Dependent Resistor) | 4 | GL5528 (10KΩ at 10 lux) | Light sensing |
| Resistor | 4 | 10KΩ (1/4W) | LDR voltage divider |
| Potentiometer | 1 | 10KΩ linear | Position feedback |
| LM35 Temperature Sensor | 1 | TO-92 package | Temperature monitoring |
| Solar Panel | 1 | 6V/5W mini panel | Energy generation |
| Breadboard | 1 | Full-size | Prototyping |
| Jumper Wires | ~20 | Male-to-male | Connections |
| USB Cable | 1 | Type-A to Type-B | Serial communication |

## Wiring Diagram

```
                    Arduino Uno
                 ┌──────────────────┐
                 │                  │
    LDR1 ──────▶│ A0          D9  │──────▶ Servo Signal (Orange)
    LDR2 ──────▶│ A1          D8  │
    LDR3 ──────▶│ A2          5V  │──┬──▶ Servo VCC (Red)
    LDR4 ──────▶│ A3          GND │──┼──▶ Servo GND (Brown)
    POT  ──────▶│ A4              │  │
    LM35 ──────▶│ A5              │  │
                 │                  │  │
                 │  5V ────────────│──┘
                 │  GND ───────────│──┬──▶ LDR GND (all)
                 │                  │  └──▶ POT/LM35 GND
                 └──────────────────┘
```

## LDR Voltage Divider Circuit (×4)

```
    5V ──── LDR ────┬──── 10KΩ ──── GND
                    │
                    └──── Analog Pin (A0-A3)
```

## LDR Placement on Panel

```
    ┌─────────────────────┐
    │  LDR1(TL)  LDR2(TR) │
    │                      │
    │    SOLAR PANEL        │  ◄── Panel surface
    │                      │
    │  LDR3(BL)  LDR4(BR) │
    └─────────────────────┘
           │
    ┌──────┴──────┐
    │  SERVO AXIS  │  ◄── Rotation axis (horizontal)
    └─────────────┘
```

## Power Supply Notes

- Arduino powered via USB (5V from computer)
- Servo powered from Arduino 5V pin (for SG90 micro servo)
- For MG996R (higher torque), use external 5-6V power supply
- Common GND between all components

## Safety Features

1. **Mechanical Limits**: Software enforces 0°-180° range
2. **Emergency Stop**: Serial command `<STOP>` halts all motor movement
3. **Homing**: `<HOME>` returns panel to 90° (center position)
4. **Current Limiting**: SG90 draws ~250mA max, within Arduino USB limits
