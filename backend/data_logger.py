"""
Data Logger Module
==================
Handles CSV data logging, storage, and retrieval for the solar tracker system.
Records solar position, PID output, motor angles, sensor readings, and 
performance metrics with timestamps.

Developed: February 2026
Authors: Anmol Raturi, Abhay Bhatt
"""

import csv
import os
import json
from datetime import datetime
from typing import Dict, List, Optional


class DataLogger:
    """
    CSV-based data logging system for the solar tracker.
    
    Logs include:
    - Timestamps
    - Solar position (azimuth, elevation)
    - PID controller state (error, output, gains)
    - Motor position (actual vs. target)
    - Sensor readings (LDR values)
    - Power/irradiance measurements
    """

    FIELDNAMES = [
        'timestamp', 'date', 'time',
        'sun_azimuth', 'sun_elevation', 'sun_zenith',
        'target_angle', 'actual_angle', 'tracking_error',
        'pid_output', 'pid_p_term', 'pid_i_term', 'pid_d_term',
        'kp', 'ki', 'kd',
        'ldr_1', 'ldr_2', 'ldr_3', 'ldr_4',
        'irradiance_tracked', 'irradiance_fixed',
        'power_tracked_w', 'power_fixed_w',
        'temperature_c', 'mode'
    ]

    def __init__(self, log_dir: str = "data/logs", 
                 filename_prefix: str = "tracker_log"):
        """
        Initialize the data logger.
        
        Args:
            log_dir: Directory for storing log files
            filename_prefix: Prefix for log file names
        """
        self.log_dir = log_dir
        self.filename_prefix = filename_prefix
        self._current_file = None
        self._writer = None
        self._file_handle = None
        self._entry_count = 0

        os.makedirs(log_dir, exist_ok=True)

    def start_session(self, session_name: Optional[str] = None) -> str:
        """
        Start a new logging session.
        
        Args:
            session_name: Optional descriptive name for the session
            
        Returns:
            Path to the new log file
        """
        self.close()

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        name = f"_{session_name}" if session_name else ""
        filename = f"{self.filename_prefix}{name}_{timestamp}.csv"
        filepath = os.path.join(self.log_dir, filename)

        self._file_handle = open(filepath, 'w', newline='', encoding='utf-8')
        self._writer = csv.DictWriter(self._file_handle, fieldnames=self.FIELDNAMES)
        self._writer.writeheader()
        self._current_file = filepath
        self._entry_count = 0

        return filepath

    def log_entry(self, data: Dict) -> bool:
        """
        Log a single data entry.
        
        Args:
            data: Dictionary with field values (missing fields default to '')
            
        Returns:
            True if successfully logged
        """
        if self._writer is None:
            self.start_session()

        now = datetime.now()
        row = {field: '' for field in self.FIELDNAMES}
        row['timestamp'] = now.isoformat()
        row['date'] = now.strftime('%Y-%m-%d')
        row['time'] = now.strftime('%H:%M:%S')

        # Update with provided data
        for key, value in data.items():
            if key in self.FIELDNAMES:
                row[key] = value

        try:
            self._writer.writerow(row)
            self._file_handle.flush()
            self._entry_count += 1
            return True
        except Exception as e:
            print(f"Logging error: {e}")
            return False

    def close(self):
        """Close the current log file."""
        if self._file_handle:
            self._file_handle.close()
            self._file_handle = None
            self._writer = None

    def get_session_info(self) -> Dict:
        """Get info about the current logging session."""
        return {
            'file': self._current_file,
            'entries': self._entry_count,
            'active': self._writer is not None
        }

    @staticmethod
    def read_log(filepath: str) -> List[Dict]:
        """
        Read a log file and return as a list of dictionaries.
        
        Args:
            filepath: Path to the CSV log file
            
        Returns:
            List of row dictionaries
        """
        data = []
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Convert numeric fields
                    for key, value in row.items():
                        if value and key != 'timestamp' and key != 'date' and key != 'time' and key != 'mode':
                            try:
                                row[key] = float(value)
                            except ValueError:
                                pass
                    data.append(row)
        except Exception as e:
            print(f"Error reading log: {e}")
        return data

    def list_sessions(self) -> List[Dict]:
        """
        List all available log sessions.
        
        Returns:
            List of session info dictionaries
        """
        sessions = []
        if os.path.exists(self.log_dir):
            for filename in sorted(os.listdir(self.log_dir)):
                if filename.endswith('.csv'):
                    filepath = os.path.join(self.log_dir, filename)
                    stat = os.stat(filepath)
                    sessions.append({
                        'filename': filename,
                        'filepath': filepath,
                        'size_bytes': stat.st_size,
                        'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                        'rows': sum(1 for _ in open(filepath, encoding='utf-8')) - 1
                    })
        return sessions

    def export_to_json(self, filepath: str, output_path: Optional[str] = None) -> str:
        """
        Export a CSV log to JSON format.
        
        Args:
            filepath: Source CSV file
            output_path: Output JSON path (default: same name with .json extension)
            
        Returns:
            Path to the JSON file
        """
        if output_path is None:
            output_path = filepath.replace('.csv', '.json')

        data = self.read_log(filepath)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)

        return output_path

    def __enter__(self):
        self.start_session()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False


if __name__ == "__main__":
    # Demo logging session
    logger = DataLogger(log_dir="data/logs")
    filepath = logger.start_session("demo")
    
    print(f"Logging to: {filepath}")
    
    logger.log_entry({
        'sun_azimuth': 120.5,
        'sun_elevation': 45.3,
        'target_angle': 44.7,
        'actual_angle': 44.2,
        'tracking_error': 0.5,
        'pid_output': 2.1,
        'power_tracked_w': 185.3,
        'power_fixed_w': 142.1,
        'mode': 'auto'
    })
    
    print(f"Session info: {logger.get_session_info()}")
    logger.close()
