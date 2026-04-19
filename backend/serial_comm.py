"""
Serial Communication Module
============================
Handles communication between the Python backend and the Arduino
microcontroller via serial port (USB). Implements a command/response
protocol for controlling the solar tracker hardware.

Developed: February 2026
Authors: Anmol Raturi, Abhay Bhatt
"""

import time
import json
import threading
from typing import Dict, Optional, Callable, List

try:
    import serial
    import serial.tools.list_ports
    SERIAL_AVAILABLE = True
except ImportError:
    SERIAL_AVAILABLE = False
    print("Warning: pyserial not installed. Hardware features will be simulated.")


class SerialCommander:
    """
    Serial communication handler for Arduino-based solar tracker.
    
    Protocol Format:
    - Commands:  <CMD:PARAM1:PARAM2>  (e.g., <SET_ANGLE:45.5>)
    - Responses: {JSON data}
    - Telemetry: [TELEM:field1=val1,field2=val2,...]
    
    Supported Commands:
    - SET_ANGLE:<degrees>    — Move panel to specified angle
    - GET_POSITION           — Query current panel position
    - GET_SENSORS            — Read all sensor values
    - SET_MODE:<auto|manual> — Switch tracking mode
    - HOME                   — Move panel to home position (0°)
    - PING                   — Connection test
    - SET_PID:<kp>:<ki>:<kd> — Update PID gains on Arduino
    - STOP                   — Emergency stop
    """

    BAUD_RATE = 9600
    TIMEOUT = 2.0
    RECONNECT_DELAY = 5.0

    def __init__(self, port: Optional[str] = None, 
                 baud_rate: int = 9600,
                 on_telemetry: Optional[Callable] = None):
        """
        Initialize the serial commander.
        
        Args:
            port: COM port (auto-detected if None)
            baud_rate: Communication speed
            on_telemetry: Callback function for incoming telemetry data
        """
        self.port = port
        self.baud_rate = baud_rate
        self.on_telemetry = on_telemetry
        self._serial: Optional[serial.Serial] = None if SERIAL_AVAILABLE else None
        self._connected = False
        self._listener_thread: Optional[threading.Thread] = None
        self._running = False
        self._telemetry_buffer: List[Dict] = []
        self._last_position = 0.0
        self._last_sensors = {'ldr1': 0, 'ldr2': 0, 'ldr3': 0, 'ldr4': 0}
        self._mode = 'manual'
        self._simulated = not SERIAL_AVAILABLE

    @staticmethod
    def list_ports() -> List[Dict]:
        """
        List all available serial ports.
        
        Returns:
            List of port info dictionaries
        """
        if not SERIAL_AVAILABLE:
            return [{'port': 'SIMULATED', 'description': 'Simulated Arduino (No pyserial)', 'hwid': 'SIM'}]

        ports = []
        for port in serial.tools.list_ports.comports():
            ports.append({
                'port': port.device,
                'description': port.description,
                'hwid': port.hwid,
                'manufacturer': port.manufacturer or 'Unknown'
            })
        return ports

    @staticmethod
    def auto_detect_arduino() -> Optional[str]:
        """
        Auto-detect an Arduino by scanning COM ports.
        
        Returns:
            COM port string or None if not found
        """
        if not SERIAL_AVAILABLE:
            return None

        for port in serial.tools.list_ports.comports():
            desc_lower = port.description.lower()
            if ('arduino' in desc_lower or 
                'ch340' in desc_lower or 
                'usb-serial' in desc_lower or
                'ftdi' in desc_lower):
                return port.device
        return None

    def connect(self, port: Optional[str] = None) -> bool:
        """
        Connect to the Arduino.
        
        Args:
            port: COM port. Uses auto-detection if None.
            
        Returns:
            True if successfully connected
        """
        if self._simulated:
            self._connected = True
            self._running = True
            print("Running in SIMULATED mode (no hardware)")
            return True

        if port:
            self.port = port
        elif self.port is None:
            self.port = self.auto_detect_arduino()

        if self.port is None:
            print("No Arduino detected on any COM port")
            return False

        try:
            self._serial = serial.Serial(
                port=self.port,
                baudrate=self.baud_rate,
                timeout=self.TIMEOUT
            )
            time.sleep(2)  # Wait for Arduino reset

            # Test connection
            response = self.send_command("PING")
            if response and response.get('status') == 'ok':
                self._connected = True
                self._running = True
                self._start_listener()
                print(f"Connected to Arduino on {self.port}")
                return True
            else:
                print(f"Arduino on {self.port} did not respond to PING")
                self._serial.close()
                return False

        except Exception as e:
            print(f"Connection error: {e}")
            return False

    def disconnect(self):
        """Disconnect from the Arduino."""
        self._running = False
        self._connected = False
        
        if self._listener_thread:
            self._listener_thread.join(timeout=3)

        if self._serial and self._serial.is_open:
            self._serial.close()
        
        print("Disconnected from Arduino")

    def send_command(self, command: str, *params) -> Optional[Dict]:
        """
        Send a command and wait for response.
        
        Args:
            command: Command name
            *params: Command parameters
            
        Returns:
            Parsed response dictionary or None on error
        """
        if self._simulated:
            return self._simulate_command(command, *params)

        if not self._serial or not self._serial.is_open:
            return {'status': 'error', 'message': 'Not connected'}

        # Format command
        param_str = ':'.join(str(p) for p in params)
        cmd_string = f"<{command}:{param_str}>" if params else f"<{command}>"

        try:
            self._serial.write(cmd_string.encode('utf-8'))
            self._serial.flush()

            # Read response (with timeout)
            response_line = self._serial.readline().decode('utf-8').strip()
            
            if response_line.startswith('{'):
                return json.loads(response_line)
            else:
                return {'status': 'ok', 'raw': response_line}

        except Exception as e:
            return {'status': 'error', 'message': str(e)}

    def _simulate_command(self, command: str, *params) -> Dict:
        """Simulate hardware responses for development without Arduino."""
        import random

        if command == 'PING':
            return {'status': 'ok', 'message': 'pong', 'firmware': 'SolarTracker v1.0 (SIM)'}
        
        elif command == 'SET_ANGLE':
            angle = float(params[0]) if params else 90.0
            self._last_position = max(0, min(180, angle))
            return {'status': 'ok', 'target': self._last_position, 'reached': True}
        
        elif command == 'GET_POSITION':
            return {'status': 'ok', 'position': round(self._last_position + random.uniform(-0.5, 0.5), 2)}
        
        elif command == 'GET_SENSORS':
            base = 500 + int(self._last_position * 2)
            self._last_sensors = {
                'ldr1': base + random.randint(-50, 50),
                'ldr2': base + random.randint(-30, 30),
                'ldr3': base - random.randint(0, 100),
                'ldr4': base - random.randint(0, 100),
                'potentiometer': int(self._last_position * 5.68),  # 0-1023 mapped to 0-180°
                'temperature': round(random.uniform(20, 35), 1)
            }
            return {'status': 'ok', 'sensors': self._last_sensors}
        
        elif command == 'SET_MODE':
            self._mode = params[0] if params else 'manual'
            return {'status': 'ok', 'mode': self._mode}
        
        elif command == 'HOME':
            self._last_position = 0.0
            return {'status': 'ok', 'position': 0.0}
        
        elif command == 'SET_PID':
            kp, ki, kd = float(params[0]), float(params[1]), float(params[2])
            return {'status': 'ok', 'pid': {'kp': kp, 'ki': ki, 'kd': kd}}
        
        elif command == 'STOP':
            return {'status': 'ok', 'message': 'Emergency stop activated'}
        
        else:
            return {'status': 'error', 'message': f'Unknown command: {command}'}

    def _start_listener(self):
        """Start background thread to listen for telemetry."""
        self._listener_thread = threading.Thread(
            target=self._listen_loop, daemon=True)
        self._listener_thread.start()

    def _listen_loop(self):
        """Background loop to read incoming telemetry data."""
        while self._running and self._serial and self._serial.is_open:
            try:
                if self._serial.in_waiting > 0:
                    line = self._serial.readline().decode('utf-8').strip()
                    
                    if line.startswith('[TELEM:'):
                        telemetry = self._parse_telemetry(line)
                        self._telemetry_buffer.append(telemetry)
                        
                        if self.on_telemetry:
                            self.on_telemetry(telemetry)
                else:
                    time.sleep(0.05)

            except Exception:
                time.sleep(0.1)

    @staticmethod
    def _parse_telemetry(line: str) -> Dict:
        """Parse a telemetry line into a dictionary."""
        # Format: [TELEM:angle=45.5,ldr1=512,ldr2=498,...]
        data = {'timestamp': time.time()}
        try:
            content = line.replace('[TELEM:', '').replace(']', '')
            pairs = content.split(',')
            for pair in pairs:
                key, value = pair.split('=')
                try:
                    data[key.strip()] = float(value.strip())
                except ValueError:
                    data[key.strip()] = value.strip()
        except Exception:
            data['raw'] = line
        return data

    # --- High-Level API ---

    def set_angle(self, degrees: float) -> bool:
        """Move panel to specified angle."""
        resp = self.send_command('SET_ANGLE', round(degrees, 1))
        return resp and resp.get('status') == 'ok'

    def get_position(self) -> float:
        """Get current panel position in degrees."""
        resp = self.send_command('GET_POSITION')
        if resp and 'position' in resp:
            return resp['position']
        return self._last_position

    def get_sensors(self) -> Dict:
        """Read all sensor values."""
        resp = self.send_command('GET_SENSORS')
        if resp and 'sensors' in resp:
            return resp['sensors']
        return self._last_sensors

    def set_mode(self, mode: str) -> bool:
        """Set tracking mode ('auto' or 'manual')."""
        resp = self.send_command('SET_MODE', mode)
        return resp and resp.get('status') == 'ok'

    def home(self) -> bool:
        """Move panel to home position (0°)."""
        resp = self.send_command('HOME')
        return resp and resp.get('status') == 'ok'

    def emergency_stop(self) -> bool:
        """Emergency stop all motors."""
        resp = self.send_command('STOP')
        return resp and resp.get('status') == 'ok'

    def get_status(self) -> Dict:
        """Get comprehensive hardware status."""
        return {
            'connected': self._connected,
            'port': self.port or 'None',
            'simulated': self._simulated,
            'mode': self._mode,
            'position': self._last_position,
            'sensors': self._last_sensors,
            'telemetry_count': len(self._telemetry_buffer)
        }

    @property
    def is_connected(self) -> bool:
        return self._connected


if __name__ == "__main__":
    print("Available Serial Ports:")
    for p in SerialCommander.list_ports():
        print(f"  {p['port']}: {p['description']}")

    comm = SerialCommander()
    if comm.connect():
        print(f"\nStatus: {comm.get_status()}")
        print(f"Position: {comm.get_position()}°")
        print(f"Sensors: {comm.get_sensors()}")
        
        comm.set_angle(45.0)
        print(f"After setting 45°: Position = {comm.get_position()}°")
        
        comm.disconnect()
