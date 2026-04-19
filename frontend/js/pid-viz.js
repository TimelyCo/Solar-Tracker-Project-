/**
 * PID Visualization Module
 * =========================
 * Chart.js-based visualizations for PID controller simulation
 * including step response, control signal breakdown, and error plots.
 * 
 * Developed: March 2026
 * Authors: Anmol Raturi, Abhay Bhatt
 */

class PIDVisualizer {
    constructor() {
        this.responseChart = null;
        this.controlChart = null;
        
        // Chart.js global defaults
        Chart.defaults.color = 'rgba(232, 234, 246, 0.6)';
        Chart.defaults.borderColor = 'rgba(255, 255, 255, 0.06)';
        Chart.defaults.font.family = "'Inter', sans-serif";
        Chart.defaults.font.size = 11;
        Chart.defaults.plugins.tooltip.backgroundColor = 'rgba(15, 19, 56, 0.95)';
        Chart.defaults.plugins.tooltip.borderColor = 'rgba(0, 212, 255, 0.3)';
        Chart.defaults.plugins.tooltip.borderWidth = 1;
        Chart.defaults.plugins.tooltip.cornerRadius = 8;
        Chart.defaults.plugins.tooltip.padding = 10;
    }

    /**
     * Render the PID step response chart
     */
    renderStepResponse(canvasId, data) {
        if (this.responseChart) {
            this.responseChart.destroy();
        }

        const ctx = document.getElementById(canvasId).getContext('2d');

        // Downsample for performance
        const step = Math.max(1, Math.floor(data.time.length / 200));
        const labels = data.time.filter((_, i) => i % step === 0);
        const posData = data.position.filter((_, i) => i % step === 0);
        const spData = data.setpoint.filter((_, i) => i % step === 0);
        const errData = data.error.filter((_, i) => i % step === 0);

        this.responseChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Setpoint',
                        data: spData,
                        borderColor: 'rgba(255, 215, 0, 0.8)',
                        backgroundColor: 'rgba(255, 215, 0, 0.05)',
                        borderWidth: 2,
                        borderDash: [6, 4],
                        pointRadius: 0,
                        fill: false,
                        order: 2
                    },
                    {
                        label: 'Panel Position',
                        data: posData,
                        borderColor: '#00d4ff',
                        backgroundColor: 'rgba(0, 212, 255, 0.1)',
                        borderWidth: 2.5,
                        pointRadius: 0,
                        fill: true,
                        order: 1
                    },
                    {
                        label: 'Error',
                        data: errData,
                        borderColor: 'rgba(255, 82, 82, 0.6)',
                        backgroundColor: 'rgba(255, 82, 82, 0.05)',
                        borderWidth: 1.5,
                        pointRadius: 0,
                        fill: true,
                        order: 3,
                        yAxisID: 'yError'
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: {
                    mode: 'index',
                    intersect: false
                },
                plugins: {
                    legend: {
                        position: 'top',
                        labels: {
                            usePointStyle: true,
                            padding: 15,
                            font: { size: 11 }
                        }
                    },
                    title: {
                        display: false
                    }
                },
                scales: {
                    x: {
                        title: {
                            display: true,
                            text: 'Time (seconds)',
                            color: 'rgba(232,234,246,0.5)'
                        },
                        grid: { color: 'rgba(255,255,255,0.04)' },
                        ticks: {
                            maxTicksLimit: 10,
                            callback: (val, idx) => labels[idx] !== undefined ? parseFloat(labels[idx]).toFixed(1) + 's' : ''
                        }
                    },
                    y: {
                        title: {
                            display: true,
                            text: 'Angle (degrees)',
                            color: 'rgba(232,234,246,0.5)'
                        },
                        grid: { color: 'rgba(255,255,255,0.04)' }
                    },
                    yError: {
                        position: 'right',
                        title: {
                            display: true,
                            text: 'Error (°)',
                            color: 'rgba(255,82,82,0.5)'
                        },
                        grid: { display: false }
                    }
                },
                animation: {
                    duration: 800,
                    easing: 'easeOutQuart'
                }
            }
        });
    }

    /**
     * Render the control signal breakdown chart
     */
    renderControlSignal(canvasId, data) {
        if (this.controlChart) {
            this.controlChart.destroy();
        }

        const ctx = document.getElementById(canvasId).getContext('2d');

        const step = Math.max(1, Math.floor(data.time.length / 200));
        const labels = data.time.filter((_, i) => i % step === 0);
        const pData = data.p_term.filter((_, i) => i % step === 0);
        const iData = data.i_term.filter((_, i) => i % step === 0);
        const dData = data.d_term.filter((_, i) => i % step === 0);
        const totalData = data.control_signal.filter((_, i) => i % step === 0);

        this.controlChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Total Output',
                        data: totalData,
                        borderColor: '#00d4ff',
                        borderWidth: 2.5,
                        pointRadius: 0,
                        fill: false,
                        order: 0
                    },
                    {
                        label: 'P-term (Kp × e)',
                        data: pData,
                        borderColor: '#ff6b35',
                        backgroundColor: 'rgba(255,107,53,0.1)',
                        borderWidth: 1.5,
                        pointRadius: 0,
                        fill: true,
                        order: 1
                    },
                    {
                        label: 'I-term (Ki × ∫e)',
                        data: iData,
                        borderColor: '#00e676',
                        backgroundColor: 'rgba(0,230,118,0.1)',
                        borderWidth: 1.5,
                        pointRadius: 0,
                        fill: true,
                        order: 2
                    },
                    {
                        label: 'D-term (Kd × de/dt)',
                        data: dData,
                        borderColor: '#ffd700',
                        backgroundColor: 'rgba(255,215,0,0.1)',
                        borderWidth: 1.5,
                        pointRadius: 0,
                        fill: true,
                        order: 3
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: {
                    mode: 'index',
                    intersect: false
                },
                plugins: {
                    legend: {
                        position: 'top',
                        labels: {
                            usePointStyle: true,
                            padding: 15,
                            font: { size: 11 }
                        }
                    }
                },
                scales: {
                    x: {
                        title: {
                            display: true,
                            text: 'Time (seconds)',
                            color: 'rgba(232,234,246,0.5)'
                        },
                        grid: { color: 'rgba(255,255,255,0.04)' },
                        ticks: {
                            maxTicksLimit: 10,
                            callback: (val, idx) => labels[idx] !== undefined ? parseFloat(labels[idx]).toFixed(1) + 's' : ''
                        }
                    },
                    y: {
                        title: {
                            display: true,
                            text: 'Control Signal',
                            color: 'rgba(232,234,246,0.5)'
                        },
                        grid: { color: 'rgba(255,255,255,0.04)' }
                    }
                },
                animation: {
                    duration: 800,
                    easing: 'easeOutQuart'
                }
            }
        });
    }

    destroy() {
        if (this.responseChart) this.responseChart.destroy();
        if (this.controlChart) this.controlChart.destroy();
    }
}

window.PIDVisualizer = PIDVisualizer;
