"""
Flask API Server
=================
REST API backend for the Solar Tracker Dashboard.
Provides endpoints for solar position calculation, PID simulation,
hardware control, performance analysis, and data export.

Developed: March 2026
Authors: Anmol Raturi, Abhay Bhatt
"""

import os
import sys
import json
import csv
from datetime import datetime, timedelta
from io import StringIO

from flask import Flask, jsonify, request, send_from_directory, Response
from flask_cors import CORS

# Add backend directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from solar_engine import SolarEngine
from pid_controller import PIDController, PIDSimulator, simulate_step_response, auto_tune_pid
from serial_comm import SerialCommander
from data_logger import DataLogger
from performance_analyzer import PerformanceAnalyzer, generate_and_save_experimental_data

# =============================================================================
# App Initialization
# =============================================================================

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

# Default location: Dehradun, India (30.3165°N, 78.0322°E)
DEFAULT_LAT = 30.3165
DEFAULT_LNG = 78.0322
DEFAULT_TZ = 5.5

# Initialize modules
solar = SolarEngine(DEFAULT_LAT, DEFAULT_LNG, DEFAULT_TZ)
hardware = SerialCommander()
logger = DataLogger(log_dir=os.path.join(os.path.dirname(__file__), '..', 'data', 'logs'))
analyzer = PerformanceAnalyzer(DEFAULT_LAT, DEFAULT_LNG, DEFAULT_TZ, fixed_tilt=30.0)


# =============================================================================
# Static Files (Frontend)
# =============================================================================

@app.route('/')
def serve_frontend():
    """Serve the main dashboard page."""
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/<path:path>')
def serve_static(path):
    """Serve static frontend files."""
    return send_from_directory(app.static_folder, path)


# =============================================================================
# Solar Position API
# =============================================================================

@app.route('/api/solar-position', methods=['GET'])
def get_solar_position():
    """
    Get sun position for given coordinates and time.
    
    Query params:
        lat (float): Latitude (default: Dehradun)
        lng (float): Longitude (default: Dehradun)
        datetime (str): ISO datetime string (default: now)
        tz (float): Timezone offset (default: 5.5)
    """
    lat = request.args.get('lat', DEFAULT_LAT, type=float)
    lng = request.args.get('lng', DEFAULT_LNG, type=float)
    tz = request.args.get('tz', DEFAULT_TZ, type=float)
    dt_str = request.args.get('datetime', None)

    engine = SolarEngine(lat, lng, tz)

    if dt_str:
        try:
            dt = datetime.fromisoformat(dt_str)
        except ValueError:
            return jsonify({'error': 'Invalid datetime format. Use ISO format.'}), 400
    else:
        dt = datetime.now()

    position = engine.sun_position(dt)
    tracking = engine.tracking_angles(dt)
    
    day_of_year = dt.timetuple().tm_yday
    irradiance = engine.compute_irradiance(position['elevation'], day_of_year)

    return jsonify({
        'position': position,
        'tracking': tracking,
        'irradiance': irradiance,
        'location': {'lat': lat, 'lng': lng, 'tz': tz},
        'datetime': dt.isoformat(),
        'optimal_tilt': engine.optimal_panel_angle(day_of_year)
    })


@app.route('/api/solar-path', methods=['GET'])
def get_solar_path():
    """
    Get the full daily sun path for a given date and location.
    
    Query params:
        lat, lng, tz: Location parameters
        date (str): ISO date string (default: today)
        interval (int): Minutes between data points (default: 15)
    """
    lat = request.args.get('lat', DEFAULT_LAT, type=float)
    lng = request.args.get('lng', DEFAULT_LNG, type=float)
    tz = request.args.get('tz', DEFAULT_TZ, type=float)
    interval = request.args.get('interval', 15, type=int)
    date_str = request.args.get('date', None)

    engine = SolarEngine(lat, lng, tz)

    if date_str:
        try:
            date = datetime.fromisoformat(date_str)
        except ValueError:
            return jsonify({'error': 'Invalid date format'}), 400
    else:
        date = datetime.now()

    path = engine.daily_sun_path(date, interval_minutes=interval)
    
    # Filter to interesting points (elevation > -10)
    path_filtered = [p for p in path if p['elevation'] > -10]

    return jsonify({
        'path': path_filtered,
        'date': date.strftime('%Y-%m-%d'),
        'location': {'lat': lat, 'lng': lng}
    })


@app.route('/api/annual-paths', methods=['GET'])
def get_annual_paths():
    """Get sun paths for representative days (solstices/equinoxes)."""
    lat = request.args.get('lat', DEFAULT_LAT, type=float)
    lng = request.args.get('lng', DEFAULT_LNG, type=float)
    tz = request.args.get('tz', DEFAULT_TZ, type=float)
    year = request.args.get('year', datetime.now().year, type=int)

    engine = SolarEngine(lat, lng, tz)
    paths = engine.annual_sun_paths(year)

    return jsonify({'paths': paths, 'year': year})


# =============================================================================
# PID Controller API
# =============================================================================

@app.route('/api/pid/simulate', methods=['POST'])
def pid_simulate():
    """
    Run PID step response simulation.
    
    JSON body:
        kp (float): Proportional gain
        ki (float): Integral gain
        kd (float): Derivative gain
        setpoint (float): Target angle (default: 90)
        initial (float): Initial position (default: 0)
        duration (float): Simulation time in seconds (default: 10)
        disturbance_time (float): Optional disturbance time
        disturbance_magnitude (float): Optional disturbance magnitude
    """
    data = request.get_json() or {}
    
    kp = data.get('kp', 4.0)
    ki = data.get('ki', 2.0)
    kd = data.get('kd', 0.8)
    setpoint = data.get('setpoint', 90.0)
    initial = data.get('initial', 0.0)
    duration = data.get('duration', 10.0)
    dist_time = data.get('disturbance_time', None)
    dist_mag = data.get('disturbance_magnitude', 0.0)

    result = simulate_step_response(
        kp=kp, ki=ki, kd=kd,
        setpoint=setpoint, initial_position=initial,
        duration=min(duration, 30.0),  # Cap at 30s
        dt=0.05,
        disturbance_time=dist_time,
        disturbance_magnitude=dist_mag
    )

    return jsonify(result)


@app.route('/api/pid/tune', methods=['GET'])
def pid_tune():
    """
    Get auto-tuned PID parameters.
    
    Query params:
        method (str): Tuning method (ziegler_nichols, cohen_coon, moderate)
    """
    method = request.args.get('method', 'moderate')
    gains = auto_tune_pid(method=method)
    return jsonify(gains)


# =============================================================================
# Hardware API
# =============================================================================

@app.route('/api/hardware/status', methods=['GET'])
def hardware_status():
    """Get current hardware connection status and sensor values."""
    status = hardware.get_status()
    
    if hardware.is_connected:
        status['sensors'] = hardware.get_sensors()
        status['position'] = hardware.get_position()

    return jsonify(status)


@app.route('/api/hardware/connect', methods=['POST'])
def hardware_connect():
    """Connect to Arduino hardware."""
    data = request.get_json() or {}
    port = data.get('port', None)
    
    success = hardware.connect(port)
    return jsonify({
        'connected': success,
        'status': hardware.get_status()
    })


@app.route('/api/hardware/disconnect', methods=['POST'])
def hardware_disconnect():
    """Disconnect from Arduino."""
    hardware.disconnect()
    return jsonify({'connected': False})


@app.route('/api/hardware/command', methods=['POST'])
def hardware_command():
    """
    Send command to Arduino.
    
    JSON body:
        command (str): Command name
        params (list): Optional command parameters
    """
    data = request.get_json() or {}
    command = data.get('command', '')
    params = data.get('params', [])
    
    if not command:
        return jsonify({'error': 'No command specified'}), 400

    response = hardware.send_command(command, *params)
    return jsonify(response or {'status': 'error', 'message': 'No response'})


@app.route('/api/hardware/set-angle', methods=['POST'])
def hardware_set_angle():
    """Set panel angle directly."""
    data = request.get_json() or {}
    angle = data.get('angle', 90.0)
    
    success = hardware.set_angle(angle)
    return jsonify({
        'success': success,
        'angle': angle,
        'position': hardware.get_position()
    })


@app.route('/api/hardware/ports', methods=['GET'])
def list_serial_ports():
    """List available serial ports."""
    ports = SerialCommander.list_ports()
    return jsonify({'ports': ports})


# =============================================================================
# Performance Analysis API
# =============================================================================

@app.route('/api/performance/hourly', methods=['GET'])
def performance_hourly():
    """
    Get hourly tracked vs fixed comparison for a date.
    
    Query params:
        date (str): ISO date (default: today)
        lat, lng, tz: Location parameters
    """
    lat = request.args.get('lat', DEFAULT_LAT, type=float)
    lng = request.args.get('lng', DEFAULT_LNG, type=float)
    tz = request.args.get('tz', DEFAULT_TZ, type=float)
    date_str = request.args.get('date', None)

    perf = PerformanceAnalyzer(lat, lng, tz)

    if date_str:
        try:
            date = datetime.fromisoformat(date_str)
        except ValueError:
            return jsonify({'error': 'Invalid date'}), 400
    else:
        date = datetime.now()

    hourly = perf.hourly_comparison(date)
    daily = perf.daily_summary(date)

    return jsonify({
        'hourly': hourly,
        'daily_summary': daily,
        'date': date.strftime('%Y-%m-%d')
    })


@app.route('/api/performance/experiment', methods=['GET'])
def performance_experiment():
    """
    Get the 40-day experimental results.
    
    Returns daily data, weekly aggregation, and overall metrics.
    """
    import random
    random.seed(42)
    
    start_date = datetime(2026, 1, 5)
    daily_data = analyzer.generate_experimental_data(start_date, num_days=40)
    weekly_data = analyzer.weekly_aggregation(daily_data)
    overall = analyzer.overall_metrics(daily_data)

    return jsonify({
        'daily': daily_data,
        'weekly': weekly_data,
        'overall': overall,
        'experiment': {
            'location': 'Dehradun, India',
            'coordinates': '30.32°N, 78.02°E',
            'elevation': '640m',
            'start_date': '2026-01-05',
            'end_date': '2026-02-13',
            'duration_days': 40
        }
    })


@app.route('/api/performance/comparison', methods=['GET'])
def performance_comparison():
    """Get performance comparison summary table."""
    data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
    comp_path = os.path.join(data_dir, 'performance_comparison.csv')

    if os.path.exists(comp_path):
        metrics = {}
        with open(comp_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)  # Skip header
            for row in reader:
                try:
                    metrics[row[0]] = float(row[1])
                except (ValueError, IndexError):
                    metrics[row[0]] = row[1] if len(row) > 1 else ''
        return jsonify(metrics)
    else:
        return jsonify({'error': 'No experimental data found. Generate data first.'}), 404


# =============================================================================
# Data Export API
# =============================================================================

@app.route('/api/data/export', methods=['GET'])
def export_data():
    """
    Export data as CSV download.
    
    Query params:
        type (str): Data type (experimental, hourly, performance)
    """
    data_type = request.args.get('type', 'experimental')
    data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')

    file_map = {
        'experimental': 'experimental_results.csv',
        'hourly': 'hourly_sample.csv',
        'performance': 'performance_comparison.csv',
        'weekly': 'weekly_results.csv'
    }

    filename = file_map.get(data_type)
    if not filename:
        return jsonify({'error': 'Unknown data type'}), 400

    filepath = os.path.join(data_dir, filename)
    if not os.path.exists(filepath):
        return jsonify({'error': 'Data file not found. Generate data first.'}), 404

    return send_from_directory(data_dir, filename, as_attachment=True)


@app.route('/api/data/generate', methods=['POST'])
def generate_data():
    """Generate experimental data files."""
    data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
    generate_and_save_experimental_data(output_dir=data_dir)
    return jsonify({'status': 'ok', 'message': 'Data generated successfully'})


@app.route('/api/data/sessions', methods=['GET'])
def list_sessions():
    """List all data logging sessions."""
    return jsonify({'sessions': logger.list_sessions()})


# =============================================================================
# System Info API
# =============================================================================

@app.route('/api/system/info', methods=['GET'])
def system_info():
    """Get system information and capabilities."""
    return jsonify({
        'project': 'Solar Tracker — PID Control & Solar Path Algorithms',
        'version': '1.0.0',
        'team': ['Anmol Raturi (2218382)', 'Abhay Bhatt (2218125)'],
        'location': {
            'name': 'Dehradun, Uttarakhand, India',
            'lat': DEFAULT_LAT,
            'lng': DEFAULT_LNG,
            'elevation_m': 640,
            'timezone': 'IST (UTC+5:30)'
        },
        'hardware': hardware.get_status(),
        'capabilities': [
            'Solar position calculation (SPA)',
            'PID controller simulation',
            'Hardware integration (Arduino)',
            'Performance analysis',
            'Data logging & export'
        ]
    })


# =============================================================================
# Entry Point
# =============================================================================

if __name__ == '__main__':
    # Generate data files if they don't exist
    data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
    if not os.path.exists(os.path.join(data_dir, 'experimental_results.csv')):
        print("Generating experimental data...")
        generate_and_save_experimental_data(output_dir=data_dir)
    
    # Try to connect to Arduino (will fall back to simulation)
    hardware.connect()
    
    print("\n" + "=" * 60)
    print("  Solar Tracker Dashboard")
    print("  http://localhost:5000")
    print("=" * 60 + "\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
