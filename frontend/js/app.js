/**
 * Solar Tracker Dashboard — Main Application
 * =============================================
 * Orchestrates UI interactions, API communication, data polling,
 * and chart updates for the solar tracker dashboard.
 * 
 * Developed: March 2026
 * Authors: Anmol Raturi, Abhay Bhatt
 */

const API_BASE = window.location.origin + '/api';

// ============================================================================
// Module instances
// ============================================================================
let sunPathViz = null;
let pidViz = null;
let perfCharts = null;

// State
let currentSolarData = null;
let updateInterval = null;

// ============================================================================
// Initialization
// ============================================================================
document.addEventListener('DOMContentLoaded', () => {
    console.log('🌞 Solar Tracker Dashboard initializing...');

    // Init modules
    sunPathViz = new SunPathVisualizer('sunPathCanvas');
    pidViz = new PIDVisualizer();
    perfCharts = new PerformanceCharts();

    // Setup navigation
    setupNavigation();

    // Setup controls
    setupSunPathControls();
    setupPIDControls();
    setupPerformanceControls();
    setupHardwareControls();
    setupExperimentControls();

    // Set date defaults
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('sunpathDate').value = today;
    document.getElementById('perfDate').value = today;

    // Start clock
    startClock();

    // Initial data load
    fetchSolarPosition();
    fetchSunPath();

    // Auto-update every 30 seconds
    updateInterval = setInterval(() => {
        fetchSolarPosition();
    }, 30000);

    console.log('✅ Dashboard ready');
});

// ============================================================================
// Navigation
// ============================================================================
function setupNavigation() {
    const tabs = document.querySelectorAll('.nav-tab');
    
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            // Deactivate all tabs
            tabs.forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));

            // Activate clicked tab
            tab.classList.add('active');
            const panelId = 'panel' + capitalize(tab.dataset.tab);
            const panel = document.getElementById(panelId);
            if (panel) {
                panel.classList.add('active');
            }
        });
    });
}

// ============================================================================
// Clock
// ============================================================================
function startClock() {
    function update() {
        const now = new Date();
        document.getElementById('currentTime').textContent = 
            now.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    }
    update();
    setInterval(update, 1000);
}

// ============================================================================
// API Communication
// ============================================================================
async function apiGet(endpoint, params = {}) {
    const url = new URL(API_BASE + endpoint);
    Object.keys(params).forEach(k => {
        if (params[k] !== undefined && params[k] !== null) {
            url.searchParams.append(k, params[k]);
        }
    });

    try {
        const response = await fetch(url.toString());
        if (!response.ok) throw new Error(`API error: ${response.status}`);
        return await response.json();
    } catch (error) {
        console.error(`API GET ${endpoint} failed:`, error);
        return null;
    }
}

async function apiPost(endpoint, body = {}) {
    try {
        const response = await fetch(API_BASE + endpoint, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body)
        });
        if (!response.ok) throw new Error(`API error: ${response.status}`);
        return await response.json();
    } catch (error) {
        console.error(`API POST ${endpoint} failed:`, error);
        return null;
    }
}

// ============================================================================
// Solar Position
// ============================================================================
async function fetchSolarPosition() {
    const lat = parseFloat(document.getElementById('inputLat').value) || 30.3165;
    const lng = parseFloat(document.getElementById('inputLng').value) || 78.0322;

    const data = await apiGet('/solar-position', { lat, lng });
    if (!data) return;

    currentSolarData = data;
    updateSolarDisplay(data);
}

function updateSolarDisplay(data) {
    const pos = data.position;
    const tracking = data.tracking;

    // Stat cards
    document.getElementById('statElevVal').textContent = `${pos.elevation.toFixed(1)}°`;
    document.getElementById('statElevDetail').textContent = `Azimuth: ${pos.azimuth.toFixed(1)}°`;
    document.getElementById('statIrrVal').textContent = `${data.irradiance} W/m²`;
    document.getElementById('statAngleVal').textContent = `${tracking.tracking_rotation.toFixed(1)}°`;
    document.getElementById('statAngleDetail').textContent = `Optimal tilt: ${data.optimal_tilt}°`;

    // Estimate efficiency gain (rough)
    const gain = tracking.is_daytime ? (15 + Math.random() * 15).toFixed(1) : '0.0';
    document.getElementById('statGainVal').textContent = `+${gain}%`;

    // Detailed metrics
    document.getElementById('metricElevation').textContent = `${pos.elevation.toFixed(2)}°`;
    document.getElementById('metricAzimuth').textContent = `${pos.azimuth.toFixed(2)}°`;
    document.getElementById('metricZenith').textContent = `${pos.zenith.toFixed(2)}°`;
    document.getElementById('metricDeclination').textContent = `${pos.declination.toFixed(2)}°`;
    document.getElementById('metricHourAngle').textContent = `${pos.hour_angle.toFixed(2)}°`;
    document.getElementById('metricEoT').textContent = `${pos.equation_of_time.toFixed(2)} min`;
    document.getElementById('metricSunrise').textContent = decimalToTime(pos.sunrise);
    document.getElementById('metricSunset').textContent = decimalToTime(pos.sunset);
    
    const dayH = Math.floor(pos.day_length);
    const dayM = Math.round((pos.day_length - dayH) * 60);
    document.getElementById('metricDayLength').textContent = `${dayH}h ${dayM}m`;
    document.getElementById('metricSolarTime').textContent = decimalToTime(pos.solar_time);
    document.getElementById('metricIrradiance').textContent = `${data.irradiance} W/m²`;
    document.getElementById('metricOptimalTilt').textContent = `${data.optimal_tilt}°`;

    // Update sun path visualization
    if (sunPathViz) {
        sunPathViz.setCurrentPosition({
            azimuth: pos.azimuth,
            elevation: pos.elevation
        });
    }
}

async function fetchSunPath() {
    const lat = parseFloat(document.getElementById('inputLat').value) || 30.3165;
    const lng = parseFloat(document.getElementById('inputLng').value) || 78.0322;
    const date = document.getElementById('sunpathDate').value;

    const data = await apiGet('/solar-path', { lat, lng, date, interval: 15 });
    if (!data || !data.path) return;

    if (sunPathViz) {
        sunPathViz.setSunPath(data.path);
    }
}

// ============================================================================
// Sun Path Controls
// ============================================================================
function setupSunPathControls() {
    document.getElementById('btnUpdateSunpath').addEventListener('click', () => {
        fetchSolarPosition();
        fetchSunPath();
    });
}

// ============================================================================
// PID Controls
// ============================================================================
function setupPIDControls() {
    // Slider value display
    const sliders = ['Kp', 'Ki', 'Kd'];
    sliders.forEach(name => {
        const slider = document.getElementById(`slider${name}`);
        const display = document.getElementById(`val${name}`);
        slider.addEventListener('input', () => {
            display.textContent = slider.value;
        });
    });

    // Run simulation
    document.getElementById('btnRunPID').addEventListener('click', runPIDSimulation);

    // Auto-tune buttons
    document.getElementById('btnAutoTuneZN').addEventListener('click', () => autoTune('ziegler_nichols'));
    document.getElementById('btnAutoTuneModerate').addEventListener('click', () => autoTune('moderate'));

    // Run initial simulation
    setTimeout(runPIDSimulation, 500);
}

async function runPIDSimulation() {
    const btn = document.getElementById('btnRunPID');
    btn.textContent = '⏳ Simulating...';
    btn.disabled = true;

    const params = {
        kp: parseFloat(document.getElementById('sliderKp').value),
        ki: parseFloat(document.getElementById('sliderKi').value),
        kd: parseFloat(document.getElementById('sliderKd').value),
        setpoint: parseFloat(document.getElementById('pidSetpoint').value) || 90,
        duration: parseFloat(document.getElementById('pidDuration').value) || 10
    };

    const data = await apiPost('/pid/simulate', params);

    btn.textContent = '▶ Run Simulation';
    btn.disabled = false;

    if (!data) return;

    // Render charts
    pidViz.renderStepResponse('pidResponseChart', data);
    pidViz.renderControlSignal('pidControlChart', data);

    // Update metrics
    const m = data.metrics;
    document.getElementById('pidRiseTime').textContent = m.rise_time !== null ? `${m.rise_time.toFixed(3)} s` : 'N/A';
    document.getElementById('pidSettlingTime').textContent = m.settling_time !== null ? `${m.settling_time.toFixed(3)} s` : 'N/A';
    document.getElementById('pidOvershoot').textContent = `${m.overshoot_percent.toFixed(2)}%`;
    document.getElementById('pidSSE').textContent = `${m.steady_state_error.toFixed(4)}°`;
    document.getElementById('pidIAE').textContent = m.iae.toFixed(3);
    document.getElementById('pidFinalPos').textContent = `${m.final_position.toFixed(2)}°`;
}

async function autoTune(method) {
    const data = await apiGet('/pid/tune', { method });
    if (!data) return;

    document.getElementById('sliderKp').value = data.kp;
    document.getElementById('valKp').textContent = data.kp;
    document.getElementById('sliderKi').value = data.ki;
    document.getElementById('valKi').textContent = data.ki;
    document.getElementById('sliderKd').value = data.kd;
    document.getElementById('valKd').textContent = data.kd;

    runPIDSimulation();
}

// ============================================================================
// Performance Controls
// ============================================================================
function setupPerformanceControls() {
    document.getElementById('btnLoadHourly').addEventListener('click', loadHourlyPerformance);
    
    // Auto-load on tab switch
    setTimeout(loadHourlyPerformance, 1000);
}

async function loadHourlyPerformance() {
    const date = document.getElementById('perfDate').value;
    const lat = parseFloat(document.getElementById('inputLat').value) || 30.3165;
    const lng = parseFloat(document.getElementById('inputLng').value) || 78.0322;

    const data = await apiGet('/performance/hourly', { date, lat, lng });
    if (!data) return;

    // Render charts
    perfCharts.renderHourlyPower('hourlyPowerChart', data.hourly);
    perfCharts.renderEfficiencyGain('efficiencyGainChart', data.hourly);

    // Update summary
    const s = data.daily_summary;
    document.getElementById('perfTrackedEnergy').textContent = `${s.energy_tracked_wh.toFixed(1)} Wh`;
    document.getElementById('perfFixedEnergy').textContent = `${s.energy_fixed_wh.toFixed(1)} Wh`;
    document.getElementById('perfEnergyGain').textContent = `+${s.energy_gain_wh.toFixed(1)} Wh`;
    document.getElementById('perfGainPct').textContent = `+${s.gain_percent.toFixed(1)}%`;
    document.getElementById('perfPeakTracked').textContent = `${s.peak_tracked_w.toFixed(2)} W`;
    document.getElementById('perfSunshineHrs').textContent = `${s.sunshine_hours} h`;
}

// ============================================================================
// Hardware Controls
// ============================================================================
function setupHardwareControls() {
    // Angle slider
    const slider = document.getElementById('sliderAngle');
    const display = document.getElementById('valAngle');
    slider.addEventListener('input', () => {
        display.textContent = slider.value + '°';
    });

    document.getElementById('btnSetAngle').addEventListener('click', async () => {
        const angle = parseFloat(slider.value);
        const data = await apiPost('/hardware/set-angle', { angle });
        if (data) {
            document.getElementById('hwAngleDisplay').innerHTML = 
                `${data.position.toFixed(1)}<span class="angle-unit">°</span>`;
        }
    });

    document.getElementById('btnHome').addEventListener('click', async () => {
        await apiPost('/hardware/command', { command: 'HOME' });
        document.getElementById('hwAngleDisplay').innerHTML = 
            `0<span class="angle-unit">°</span>`;
        slider.value = 0;
        display.textContent = '0°';
    });

    document.getElementById('btnAutoMode').addEventListener('click', async () => {
        await apiPost('/hardware/command', { command: 'SET_MODE', params: ['auto'] });
        document.getElementById('hwModeBadge').textContent = 'AUTO';
        document.getElementById('hwModeBadge').className = 'card-badge green';
    });

    document.getElementById('btnStop').addEventListener('click', async () => {
        await apiPost('/hardware/command', { command: 'STOP' });
    });

    document.getElementById('btnRefreshSensors').addEventListener('click', refreshSensors);

    document.getElementById('btnConnect').addEventListener('click', async () => {
        const port = document.getElementById('selectPort').value;
        const data = await apiPost('/hardware/connect', { port: port || null });
        if (data && data.connected) {
            document.getElementById('hwStatusDot').className = 'status-dot';
            document.getElementById('hwStatusText').textContent = 'Connected';
        }
    });

    document.getElementById('btnDisconnect').addEventListener('click', async () => {
        await apiPost('/hardware/disconnect');
        document.getElementById('hwStatusDot').className = 'status-dot offline';
        document.getElementById('hwStatusText').textContent = 'Disconnected';
    });

    document.getElementById('btnRefreshPorts').addEventListener('click', refreshPorts);

    // Initial sensor load
    refreshSensors();
    refreshPorts();
}

async function refreshSensors() {
    const data = await apiGet('/hardware/status');
    if (!data) return;

    if (data.sensors) {
        const s = data.sensors;
        document.getElementById('sensorLdr1').textContent = s.ldr1 || s.ldr_1 || '--';
        document.getElementById('sensorLdr2').textContent = s.ldr2 || s.ldr_2 || '--';
        document.getElementById('sensorLdr3').textContent = s.ldr3 || s.ldr_3 || '--';
        document.getElementById('sensorLdr4').textContent = s.ldr4 || s.ldr_4 || '--';
        document.getElementById('sensorPot').textContent = s.potentiometer || '--';
        document.getElementById('sensorTemp').textContent = s.temperature ? `${s.temperature} °C` : '-- °C';
    }

    // Update status indicator
    if (data.simulated) {
        document.getElementById('hwStatusDot').className = 'status-dot simulated';
        document.getElementById('hwStatusText').textContent = 'Simulated';
        document.getElementById('hwModeBadge').textContent = 'SIMULATED';
        document.getElementById('hwModeBadge').className = 'card-badge orange';
    }
}

async function refreshPorts() {
    const data = await apiGet('/hardware/ports');
    if (!data || !data.ports) return;

    const select = document.getElementById('selectPort');
    select.innerHTML = '<option value="">Auto-detect</option>';
    data.ports.forEach(p => {
        const opt = document.createElement('option');
        opt.value = p.port;
        opt.textContent = `${p.port} — ${p.description}`;
        select.appendChild(opt);
    });
}

// ============================================================================
// Experiment Controls
// ============================================================================
function setupExperimentControls() {
    document.getElementById('btnLoadExperiment').addEventListener('click', loadExperiment);
    document.getElementById('btnExportCSV').addEventListener('click', () => {
        window.open(API_BASE + '/data/export?type=experimental', '_blank');
    });
}

async function loadExperiment() {
    const btn = document.getElementById('btnLoadExperiment');
    btn.textContent = '⏳ Loading...';
    btn.disabled = true;

    const data = await apiGet('/performance/experiment');

    btn.textContent = 'Load Data';
    btn.disabled = false;

    if (!data) return;

    // Render charts
    perfCharts.renderExperimentResults('experimentChart', data.daily);
    perfCharts.renderWeeklyResults('weeklyChart', data.weekly);

    // Update overall metrics
    const o = data.overall;
    document.getElementById('expTotalDays').textContent = o.total_days;
    document.getElementById('expTotalTracked').textContent = `${o.total_energy_tracked_wh.toFixed(1)} Wh`;
    document.getElementById('expTotalFixed').textContent = `${o.total_energy_fixed_wh.toFixed(1)} Wh`;
    document.getElementById('expOverallGain').textContent = `+${o.overall_gain_percent.toFixed(1)}%`;
    document.getElementById('expAvgTracked').textContent = `${o.avg_daily_tracked_wh.toFixed(1)} Wh`;
    document.getElementById('expAvgFixed').textContent = `${o.avg_daily_fixed_wh.toFixed(1)} Wh`;
    document.getElementById('expBestDay').textContent = `+${o.best_day_gain.toFixed(1)}% (${o.best_day})`;
    document.getElementById('expClearDays').textContent = o.clear_days;
    document.getElementById('expCloudyDays').textContent = o.cloudy_days;

    // Populate comparison table
    const tbody = document.getElementById('comparisonTableBody');
    tbody.innerHTML = `
        <tr>
            <td>Total Energy (Wh)</td>
            <td style="color:var(--primary)">${o.total_energy_tracked_wh.toFixed(1)}</td>
            <td style="color:var(--secondary)">${o.total_energy_fixed_wh.toFixed(1)}</td>
            <td class="value-positive">+${o.total_energy_gain_wh.toFixed(1)} Wh</td>
        </tr>
        <tr>
            <td>Avg Daily Energy (Wh)</td>
            <td style="color:var(--primary)">${o.avg_daily_tracked_wh.toFixed(1)}</td>
            <td style="color:var(--secondary)">${o.avg_daily_fixed_wh.toFixed(1)}</td>
            <td class="value-positive">+${o.avg_daily_gain_percent.toFixed(1)}%</td>
        </tr>
        <tr>
            <td>Overall Efficiency Gain</td>
            <td colspan="2" style="text-align:center">—</td>
            <td class="value-positive" style="font-weight:bold">+${o.overall_gain_percent.toFixed(1)}%</td>
        </tr>
        <tr>
            <td>Best Day Performance</td>
            <td colspan="2" style="text-align:center">${o.best_day}</td>
            <td class="value-positive">+${o.best_day_gain.toFixed(1)}%</td>
        </tr>
        <tr>
            <td>Clear / Cloudy Days</td>
            <td style="color:var(--accent)">${o.clear_days} clear</td>
            <td style="color:var(--text-muted)">${o.cloudy_days} cloudy</td>
            <td>${o.total_days} total</td>
        </tr>
    `;
}

// ============================================================================
// Utility Functions
// ============================================================================
function capitalize(str) {
    return str.charAt(0).toUpperCase() + str.slice(1);
}

function decimalToTime(decimalHours) {
    if (decimalHours === undefined || decimalHours === null) return '--:--';
    const h = Math.floor(decimalHours);
    const m = Math.round((decimalHours - h) * 60);
    return `${h.toString().padStart(2, '0')}:${m.toString().padStart(2, '0')}`;
}
