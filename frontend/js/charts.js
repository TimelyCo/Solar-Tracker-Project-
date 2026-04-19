/**
 * Performance Charts Module
 * ==========================
 * Chart.js visualizations for performance analysis including
 * hourly power output comparison, weekly energy production,
 * efficiency gain curves, and experimental results.
 * 
 * Developed: March 2026
 * Authors: Anmol Raturi, Abhay Bhatt
 */

class PerformanceCharts {
    constructor() {
        this.hourlyChart = null;
        this.efficiencyChart = null;
        this.experimentChart = null;
        this.weeklyChart = null;
    }

    /**
     * Render hourly power output comparison (Tracked vs Fixed)
     */
    renderHourlyPower(canvasId, hourlyData) {
        if (this.hourlyChart) this.hourlyChart.destroy();

        const ctx = document.getElementById(canvasId).getContext('2d');
        
        const labels = hourlyData.map(h => h.time);
        const trackedData = hourlyData.map(h => h.power_tracked);
        const fixedData = hourlyData.map(h => h.power_fixed);

        this.hourlyChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Tracked Panel (W)',
                        data: trackedData,
                        borderColor: '#00d4ff',
                        backgroundColor: 'rgba(0, 212, 255, 0.15)',
                        borderWidth: 2.5,
                        pointRadius: 2,
                        pointHoverRadius: 5,
                        fill: true,
                        tension: 0.4
                    },
                    {
                        label: 'Fixed Panel (W)',
                        data: fixedData,
                        borderColor: '#ff6b35',
                        backgroundColor: 'rgba(255, 107, 53, 0.1)',
                        borderWidth: 2,
                        pointRadius: 2,
                        pointHoverRadius: 5,
                        fill: true,
                        tension: 0.4
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: { mode: 'index', intersect: false },
                plugins: {
                    legend: {
                        position: 'top',
                        labels: { usePointStyle: true, padding: 15 }
                    },
                    tooltip: {
                        callbacks: {
                            afterBody: function(context) {
                                const idx = context[0].dataIndex;
                                const tracked = trackedData[idx];
                                const fixed = fixedData[idx];
                                if (fixed > 0) {
                                    const gain = ((tracked - fixed) / fixed * 100).toFixed(1);
                                    return `Gain: +${gain}%`;
                                }
                                return '';
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        title: { display: true, text: 'Time of Day', color: 'rgba(232,234,246,0.5)' },
                        grid: { color: 'rgba(255,255,255,0.04)' },
                        ticks: { maxTicksLimit: 15 }
                    },
                    y: {
                        title: { display: true, text: 'Power Output (W)', color: 'rgba(232,234,246,0.5)' },
                        grid: { color: 'rgba(255,255,255,0.04)' },
                        beginAtZero: true
                    }
                },
                animation: { duration: 1000, easing: 'easeOutQuart' }
            }
        });
    }

    /**
     * Render efficiency gain curve throughout the day
     */
    renderEfficiencyGain(canvasId, hourlyData) {
        if (this.efficiencyChart) this.efficiencyChart.destroy();

        const ctx = document.getElementById(canvasId).getContext('2d');
        
        const validData = hourlyData.filter(h => h.power_fixed > 0);
        const labels = validData.map(h => h.time);
        const gainData = validData.map(h => h.gain_percent);

        this.efficiencyChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Efficiency Gain (%)',
                    data: gainData,
                    backgroundColor: gainData.map(g => 
                        g > 30 ? 'rgba(0, 230, 118, 0.7)' :
                        g > 15 ? 'rgba(0, 212, 255, 0.7)' :
                        'rgba(255, 171, 64, 0.7)'
                    ),
                    borderColor: gainData.map(g =>
                        g > 30 ? '#00e676' :
                        g > 15 ? '#00d4ff' :
                        '#ffab40'
                    ),
                    borderWidth: 1,
                    borderRadius: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            label: (ctx) => `Gain: +${ctx.parsed.y.toFixed(1)}%`
                        }
                    }
                },
                scales: {
                    x: {
                        title: { display: true, text: 'Time', color: 'rgba(232,234,246,0.5)' },
                        grid: { display: false },
                        ticks: { maxTicksLimit: 12 }
                    },
                    y: {
                        title: { display: true, text: 'Gain (%)', color: 'rgba(232,234,246,0.5)' },
                        grid: { color: 'rgba(255,255,255,0.04)' },
                        beginAtZero: true
                    }
                },
                animation: { duration: 800 }
            }
        });
    }

    /**
     * Render experimental results (40-day daily energy comparison)
     */
    renderExperimentResults(canvasId, dailyData) {
        if (this.experimentChart) this.experimentChart.destroy();

        const ctx = document.getElementById(canvasId).getContext('2d');
        
        const labels = dailyData.map(d => {
            const date = new Date(d.date);
            return `${date.getDate()}/${date.getMonth() + 1}`;
        });
        const trackedData = dailyData.map(d => d.energy_tracked_wh);
        const fixedData = dailyData.map(d => d.energy_fixed_wh);
        const gainData = dailyData.map(d => d.gain_percent);

        this.experimentChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Tracked (Wh)',
                        data: trackedData,
                        backgroundColor: 'rgba(0, 212, 255, 0.7)',
                        borderColor: '#00d4ff',
                        borderWidth: 1,
                        borderRadius: 3,
                        order: 1
                    },
                    {
                        label: 'Fixed (Wh)',
                        data: fixedData,
                        backgroundColor: 'rgba(255, 107, 53, 0.5)',
                        borderColor: '#ff6b35',
                        borderWidth: 1,
                        borderRadius: 3,
                        order: 2
                    },
                    {
                        label: 'Gain (%)',
                        data: gainData,
                        type: 'line',
                        borderColor: '#00e676',
                        backgroundColor: 'rgba(0, 230, 118, 0.1)',
                        borderWidth: 2,
                        pointRadius: 2,
                        fill: false,
                        yAxisID: 'yGain',
                        order: 0
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: { mode: 'index', intersect: false },
                plugins: {
                    legend: {
                        position: 'top',
                        labels: { usePointStyle: true, padding: 15 }
                    }
                },
                scales: {
                    x: {
                        title: { display: true, text: 'Date', color: 'rgba(232,234,246,0.5)' },
                        grid: { display: false },
                        ticks: { maxTicksLimit: 20 }
                    },
                    y: {
                        title: { display: true, text: 'Energy (Wh)', color: 'rgba(232,234,246,0.5)' },
                        grid: { color: 'rgba(255,255,255,0.04)' },
                        beginAtZero: true
                    },
                    yGain: {
                        position: 'right',
                        title: { display: true, text: 'Gain (%)', color: 'rgba(0,230,118,0.5)' },
                        grid: { display: false },
                        beginAtZero: true
                    }
                },
                animation: { duration: 1200, easing: 'easeOutQuart' }
            }
        });
    }

    /**
     * Render weekly aggregation chart
     */
    renderWeeklyResults(canvasId, weeklyData) {
        if (this.weeklyChart) this.weeklyChart.destroy();

        const ctx = document.getElementById(canvasId).getContext('2d');
        
        const labels = weeklyData.map(w => `Week ${w.week}`);
        const trackedData = weeklyData.map(w => w.total_tracked_wh);
        const fixedData = weeklyData.map(w => w.total_fixed_wh);

        this.weeklyChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Tracked Total (Wh)',
                        data: trackedData,
                        backgroundColor: 'rgba(0, 212, 255, 0.8)',
                        borderColor: '#00d4ff',
                        borderWidth: 1,
                        borderRadius: 6
                    },
                    {
                        label: 'Fixed Total (Wh)',
                        data: fixedData,
                        backgroundColor: 'rgba(255, 107, 53, 0.6)',
                        borderColor: '#ff6b35',
                        borderWidth: 1,
                        borderRadius: 6
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'top',
                        labels: { usePointStyle: true, padding: 15 }
                    }
                },
                scales: {
                    x: {
                        grid: { display: false }
                    },
                    y: {
                        title: { display: true, text: 'Total Energy (Wh)', color: 'rgba(232,234,246,0.5)' },
                        grid: { color: 'rgba(255,255,255,0.04)' },
                        beginAtZero: true
                    }
                },
                animation: { duration: 1000 }
            }
        });
    }

    destroy() {
        if (this.hourlyChart) this.hourlyChart.destroy();
        if (this.efficiencyChart) this.efficiencyChart.destroy();
        if (this.experimentChart) this.experimentChart.destroy();
        if (this.weeklyChart) this.weeklyChart.destroy();
    }
}

window.PerformanceCharts = PerformanceCharts;
