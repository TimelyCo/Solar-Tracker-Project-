# PID Tuning Guide

## Understanding PID Control

The PID controller in our solar tracker minimizes the **tracking error** (difference between desired and actual panel angle) by computing a motor drive signal using three terms:

```
Output = Kp × e(t) + Ki × ∫e(t)dt + Kd × de(t)/dt
```

### Proportional (Kp)
- **What it does**: Reacts proportionally to the current error
- **Too low**: Sluggish response, large steady-state error
- **Too high**: Overshoot, oscillations
- **Recommended range**: 2.0 – 8.0

### Integral (Ki)  
- **What it does**: Accumulates past errors to eliminate steady-state offset
- **Too low**: Persistent steady-state error
- **Too high**: Integral windup, instability, oscillations
- **Recommended range**: 0.5 – 5.0

### Derivative (Kd)
- **What it does**: Predicts future error to dampen oscillations
- **Too low**: Little damping effect
- **Too high**: Sensitivity to noise, jerky movement
- **Recommended range**: 0.1 – 2.0

## Tuning Methods

### Method 1: Manual Tuning
1. Set Ki = 0, Kd = 0
2. Increase Kp until the system oscillates
3. Reduce Kp by ~30%
4. Gradually increase Ki to eliminate steady-state error
5. Add Kd to reduce overshoot

### Method 2: Ziegler-Nichols (Built-in)
Click "Ziegler-Nichols" in the dashboard:
- Automatically calculates Ku (ultimate gain) and Tu (ultimate period)
- Applies: Kp = 0.6×Ku, Ki = 1.2×Ku/Tu, Kd = 0.075×Ku×Tu
- Good starting point, may need fine-tuning

### Method 3: Moderate (Recommended)
Click "Moderate" in the dashboard:
- Balanced response: Kp=3.0, Ki=1.5, Kd=0.5
- Good for general-purpose tracking
- Minimal overshoot with acceptable rise time

## Performance Metrics

| Metric | Description | Target |
|--------|-------------|--------|
| Rise Time | Time to reach 90% of setpoint | < 2.0 s |
| Settling Time | Time to stay within ±2% | < 4.0 s |
| Overshoot | Max % beyond setpoint | < 10% |
| Steady-State Error | Final position offset | < 0.5° |
| IAE | Integral of Absolute Error | Minimize |

## Tips for Solar Tracker

1. **Start with Moderate preset** — works well for most conditions
2. **Avoid high Ki** — can cause windup when the panel hits mechanical limits
3. **Use Kd carefully** — too much makes the motor noisy and jerky
4. **Test with different setpoints** — verify behavior at extremes (0°, 90°, 180°)
5. **Consider wind disturbance** — add small Kd to compensate for wind-induced vibration
