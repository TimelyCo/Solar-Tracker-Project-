"""
PID Controller Module
=====================
Implements a configurable PID (Proportional-Integral-Derivative) controller
for solar panel motor actuation with features including anti-windup protection,
derivative filtering, and step response simulation.

Developed: December 2025
Authors: Anmol Raturi, Abhay Bhatt
"""

import time
import math
from typing import Dict, List, Optional, Tuple


class PIDController:
    """
    PID Controller with anti-windup and derivative filtering.
    
    Features:
    - Configurable Kp, Ki, Kd gains
    - Anti-windup with integral clamping
    - Low-pass filtered derivative term
    - Output saturation limits
    - Error history tracking for analysis
    """

    def __init__(self, kp: float = 1.0, ki: float = 0.0, kd: float = 0.0,
                 setpoint: float = 0.0, output_limits: Tuple[float, float] = (-180, 180),
                 integral_limits: Tuple[float, float] = (-100, 100),
                 derivative_filter_coeff: float = 0.1):
        """
        Initialize the PID controller.
        
        Args:
            kp: Proportional gain
            ki: Integral gain
            kd: Derivative gain
            setpoint: Target value
            output_limits: (min, max) tuple for output saturation
            integral_limits: (min, max) tuple for integral anti-windup
            derivative_filter_coeff: Low-pass filter coefficient for derivative (0-1)
        """
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.setpoint = setpoint
        self.output_limits = output_limits
        self.integral_limits = integral_limits
        self.derivative_filter_coeff = derivative_filter_coeff

        # Internal state
        self._integral = 0.0
        self._last_error = 0.0
        self._last_derivative = 0.0
        self._last_time = None
        self._last_output = 0.0

        # History for analysis
        self.error_history: List[Dict] = []
        self._step_count = 0

    def reset(self):
        """Reset the controller state."""
        self._integral = 0.0
        self._last_error = 0.0
        self._last_derivative = 0.0
        self._last_time = None
        self._last_output = 0.0
        self.error_history = []
        self._step_count = 0

    def set_gains(self, kp: float, ki: float, kd: float):
        """
        Update PID gains dynamically.
        
        Allows runtime tuning without resetting the controller state.
        
        Args:
            kp, ki, kd: New gain values
        """
        self.kp = kp
        self.ki = ki
        self.kd = kd

    def set_setpoint(self, setpoint: float):
        """Update the target setpoint."""
        self.setpoint = setpoint

    def compute(self, current_value: float, dt: Optional[float] = None) -> float:
        """
        Compute the PID control output.
        
        Args:
            current_value: Current process variable (measurement)
            dt: Time step in seconds. If None, uses actual elapsed time.
            
        Returns:
            Control output value
        """
        current_time = time.time()

        # Calculate time step
        if dt is None:
            if self._last_time is None:
                dt = 0.1  # Default initial time step
            else:
                dt = current_time - self._last_time
        
        if dt <= 0:
            dt = 0.001  # Prevent division by zero

        # Error calculation
        error = self.setpoint - current_value

        # --- Proportional Term ---
        p_term = self.kp * error

        # --- Integral Term with Anti-Windup ---
        self._integral += error * dt
        
        # Clamp integral to prevent windup
        self._integral = max(self.integral_limits[0], 
                           min(self.integral_limits[1], self._integral))
        
        i_term = self.ki * self._integral

        # --- Derivative Term with Low-Pass Filter ---
        if dt > 0:
            raw_derivative = (error - self._last_error) / dt
        else:
            raw_derivative = 0.0
        
        # Apply low-pass filter to reduce noise
        alpha = self.derivative_filter_coeff
        filtered_derivative = (alpha * raw_derivative + 
                              (1 - alpha) * self._last_derivative)
        
        d_term = self.kd * filtered_derivative

        # --- Total Output ---
        output = p_term + i_term + d_term

        # Apply output saturation
        output = max(self.output_limits[0], 
                    min(self.output_limits[1], output))

        # --- Back-calculation anti-windup ---
        # If output is saturated, prevent further integral accumulation
        if output >= self.output_limits[1] or output <= self.output_limits[0]:
            self._integral -= error * dt  # Undo last integration step

        # Store state
        self._last_error = error
        self._last_derivative = filtered_derivative
        self._last_time = current_time
        self._last_output = output
        self._step_count += 1

        # Record history
        self.error_history.append({
            'step': self._step_count,
            'time': round(self._step_count * dt, 4),
            'setpoint': self.setpoint,
            'current_value': round(current_value, 4),
            'error': round(error, 4),
            'p_term': round(p_term, 4),
            'i_term': round(i_term, 4),
            'd_term': round(d_term, 4),
            'output': round(output, 4),
            'integral': round(self._integral, 4)
        })

        return output

    def get_state(self) -> Dict:
        """Return current controller state as a dictionary."""
        return {
            'kp': self.kp,
            'ki': self.ki,
            'kd': self.kd,
            'setpoint': self.setpoint,
            'last_error': round(self._last_error, 4),
            'integral': round(self._integral, 4),
            'last_output': round(self._last_output, 4),
            'step_count': self._step_count,
            'output_limits': list(self.output_limits),
            'integral_limits': list(self.integral_limits)
        }

    def get_history(self, last_n: Optional[int] = None) -> List[Dict]:
        """
        Get error/output history for analysis.
        
        Args:
            last_n: Number of most recent entries to return. None = all.
            
        Returns:
            List of history dictionaries
        """
        if last_n is not None:
            return self.error_history[-last_n:]
        return self.error_history


class PIDSimulator:
    """
    Simulates a PID-controlled motor system for solar panel tracking.
    
    Models a simplified motor+panel system with inertia, friction,
    and disturbances to demonstrate PID behavior.
    """

    def __init__(self, motor_inertia: float = 0.5, 
                 friction_coeff: float = 0.1,
                 max_motor_speed: float = 30.0):
        """
        Initialize the motor/panel simulation.
        
        Args:
            motor_inertia: Moment of inertia (determines response speed)
            friction_coeff: Viscous friction coefficient
            max_motor_speed: Maximum motor angular velocity (deg/s)
        """
        self.motor_inertia = motor_inertia
        self.friction_coeff = friction_coeff
        self.max_motor_speed = max_motor_speed

        self.position = 0.0  # Current panel angle (degrees)
        self.velocity = 0.0  # Angular velocity (deg/s)

    def reset(self, initial_position: float = 0.0):
        """Reset simulation state."""
        self.position = initial_position
        self.velocity = 0.0

    def step(self, control_signal: float, dt: float = 0.1, 
             disturbance: float = 0.0) -> float:
        """
        Advance the simulation by one time step.
        
        Uses simplified second-order dynamics:
        J * ddθ + b * dθ = τ_motor + τ_disturbance
        
        Args:
            control_signal: Motor drive signal (equivalent to torque)
            dt: Time step in seconds
            disturbance: External disturbance torque (e.g., wind)
            
        Returns:
            New panel position in degrees
        """
        # Net torque
        torque = control_signal + disturbance

        # Angular acceleration
        acceleration = (torque - self.friction_coeff * self.velocity) / self.motor_inertia

        # Update velocity (with speed limit)
        self.velocity += acceleration * dt
        self.velocity = max(-self.max_motor_speed, 
                          min(self.max_motor_speed, self.velocity))

        # Update position
        self.position += self.velocity * dt

        # Mechanical limits (0° to 180° for single-axis tracker)
        self.position = max(0, min(180, self.position))

        return self.position


def simulate_step_response(kp: float, ki: float, kd: float,
                          setpoint: float = 90.0, 
                          initial_position: float = 0.0,
                          duration: float = 10.0,
                          dt: float = 0.05,
                          disturbance_time: Optional[float] = None,
                          disturbance_magnitude: float = 0.0) -> Dict:
    """
    Simulate a complete step response for given PID parameters.
    
    Args:
        kp, ki, kd: PID gains
        setpoint: Target angle in degrees
        initial_position: Starting angle in degrees
        duration: Simulation duration in seconds
        dt: Time step in seconds
        disturbance_time: Time at which to apply a disturbance
        disturbance_magnitude: Magnitude of disturbance torque
        
    Returns:
        Dictionary containing:
        - time: List of time values
        - position: List of position values
        - setpoint: List of setpoint values
        - error: List of error values
        - control_signal: List of control outputs
        - metrics: Performance metrics dict
    """
    pid = PIDController(kp=kp, ki=ki, kd=kd, setpoint=setpoint,
                       output_limits=(-50, 50))
    motor = PIDSimulator()
    motor.reset(initial_position)

    times = []
    positions = []
    setpoints = []
    errors = []
    control_signals = []
    p_terms = []
    i_terms = []
    d_terms = []

    steps = int(duration / dt)
    
    for i in range(steps):
        t = i * dt
        
        # Apply disturbance if specified
        disturbance = 0.0
        if disturbance_time is not None and t >= disturbance_time:
            disturbance = disturbance_magnitude

        # PID computation
        control = pid.compute(motor.position, dt=dt)

        # Motor simulation
        new_pos = motor.step(control, dt, disturbance)

        # Record data
        times.append(round(t, 4))
        positions.append(round(new_pos, 4))
        setpoints.append(setpoint)
        errors.append(round(setpoint - new_pos, 4))
        control_signals.append(round(control, 4))
        
        history = pid.get_history(last_n=1)[0]
        p_terms.append(history['p_term'])
        i_terms.append(history['i_term'])
        d_terms.append(history['d_term'])

    # Calculate performance metrics
    metrics = _calculate_metrics(times, positions, setpoint, dt)

    return {
        'time': times,
        'position': positions,
        'setpoint': setpoints,
        'error': errors,
        'control_signal': control_signals,
        'p_term': p_terms,
        'i_term': i_terms,
        'd_term': d_terms,
        'metrics': metrics
    }


def _calculate_metrics(times: List[float], positions: List[float],
                       setpoint: float, dt: float) -> Dict:
    """
    Calculate standard control system performance metrics.
    
    Returns:
        Dictionary with rise_time, settling_time, overshoot, steady_state_error
    """
    if not positions:
        return {}

    initial = positions[0]
    final_range = positions[-max(1, len(positions)//10):]  # Last 10%
    steady_state = sum(final_range) / len(final_range)

    # Rise time (10% to 90% of setpoint)
    target_10 = initial + 0.1 * (setpoint - initial)
    target_90 = initial + 0.9 * (setpoint - initial)
    
    t_10 = None
    t_90 = None
    for t, p in zip(times, positions):
        if t_10 is None and p >= target_10:
            t_10 = t
        if t_90 is None and p >= target_90:
            t_90 = t

    rise_time = round((t_90 - t_10), 4) if (t_10 is not None and t_90 is not None) else None

    # Overshoot
    max_pos = max(positions)
    overshoot = round(((max_pos - setpoint) / (setpoint - initial)) * 100, 2) if setpoint != initial else 0.0
    overshoot = max(0, overshoot)

    # Settling time (within 2% of setpoint)
    settling_band = abs(setpoint - initial) * 0.02
    settling_time = None
    for i in range(len(positions) - 1, -1, -1):
        if abs(positions[i] - setpoint) > settling_band:
            settling_time = round(times[min(i + 1, len(times) - 1)], 4)
            break

    # Steady-state error
    sse = round(abs(setpoint - steady_state), 4)

    # Integral of Absolute Error (IAE)
    iae = round(sum(abs(setpoint - p) * dt for p in positions), 4)

    return {
        'rise_time': rise_time,
        'settling_time': settling_time,
        'overshoot_percent': overshoot,
        'steady_state_error': sse,
        'iae': iae,
        'max_position': round(max_pos, 4),
        'final_position': round(steady_state, 4)
    }


def auto_tune_pid(setpoint: float = 90.0, 
                  method: str = 'ziegler_nichols') -> Dict[str, float]:
    """
    Auto-tune PID parameters using heuristic methods.
    
    Args:
        setpoint: Target angle
        method: Tuning method ('ziegler_nichols', 'cohen_coon', 'moderate')
        
    Returns:
        Dictionary with recommended kp, ki, kd values
    """
    if method == 'ziegler_nichols':
        # Simplified Ziegler-Nichols ultimate gain method
        # Ku (ultimate gain) and Tu (ultimate period) determined empirically
        ku = 8.0   # Ultimate gain for our motor model
        tu = 1.2   # Ultimate period in seconds

        return {
            'kp': round(0.6 * ku, 3),
            'ki': round(1.2 * ku / tu, 3),
            'kd': round(0.075 * ku * tu, 3),
            'method': 'Ziegler-Nichols'
        }
    elif method == 'cohen_coon':
        return {
            'kp': 4.0,
            'ki': 3.5,
            'kd': 0.8,
            'method': 'Cohen-Coon'
        }
    else:  # moderate
        return {
            'kp': 3.0,
            'ki': 1.5,
            'kd': 0.5,
            'method': 'Moderate (Balanced)'
        }


if __name__ == "__main__":
    # Demonstrate PID step response
    print("=" * 60)
    print("PID Controller Step Response Simulation")
    print("=" * 60)
    
    result = simulate_step_response(
        kp=4.0, ki=2.0, kd=0.8,
        setpoint=90.0, initial_position=0.0,
        duration=8.0, dt=0.05
    )
    
    print(f"\nPerformance Metrics:")
    for key, value in result['metrics'].items():
        print(f"  {key:>25s}: {value}")
    
    print(f"\nAuto-tuned gains (Ziegler-Nichols):")
    gains = auto_tune_pid()
    for key, value in gains.items():
        print(f"  {key:>10s}: {value}")
