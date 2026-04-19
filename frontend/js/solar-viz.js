/**
 * Sun Path Visualization Module
 * ==============================
 * Renders an interactive sun path diagram on HTML5 Canvas.
 * Shows the sun's trajectory across the sky, current position,
 * and panel orientation indicator.
 * 
 * Developed: March 2026
 * Authors: Anmol Raturi, Abhay Bhatt
 */

class SunPathVisualizer {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        this.ctx = this.canvas.getContext('2d');
        this.sunPath = [];
        this.currentPosition = null;
        this.animationFrame = null;

        // Colors
        this.colors = {
            background: '#0a0e27',
            grid: 'rgba(255,255,255,0.06)',
            gridText: 'rgba(255,255,255,0.3)',
            horizon: 'rgba(255,107,53,0.4)',
            sunPath: '#00d4ff',
            sunPathGlow: 'rgba(0,212,255,0.2)',
            sun: '#ffd700',
            sunGlow: 'rgba(255,215,0,0.4)',
            trackerLine: '#00e676',
            cardinal: 'rgba(255,255,255,0.5)'
        };

        this._resizeHandler = this._handleResize.bind(this);
        window.addEventListener('resize', this._resizeHandler);
        this._handleResize();
    }

    _handleResize() {
        const rect = this.canvas.parentElement.getBoundingClientRect();
        const dpr = window.devicePixelRatio || 1;
        this.canvas.width = rect.width * dpr;
        this.canvas.height = rect.height * dpr;
        this.canvas.style.width = rect.width + 'px';
        this.canvas.style.height = rect.height + 'px';
        this.ctx.scale(dpr, dpr);
        this.width = rect.width;
        this.height = rect.height;
        this.centerX = this.width / 2;
        this.centerY = this.height * 0.85;
        this.radius = Math.min(this.width, this.height) * 0.7;
        this.render();
    }

    /**
     * Update the sun path data (array of {azimuth, elevation, time} objects)
     */
    setSunPath(pathData) {
        this.sunPath = pathData.filter(p => p.elevation > -5);
        this.render();
    }

    /**
     * Update the current sun position
     */
    setCurrentPosition(position) {
        this.currentPosition = position;
        this.render();
    }

    /**
     * Convert azimuth/elevation to canvas x,y
     * Using stereographic projection for a polar sun path diagram
     */
    _project(azimuth, elevation) {
        // Convert to radians, adjust azimuth so 0° (North) is at top
        const azRad = (azimuth - 180) * Math.PI / 180;
        const zenith = 90 - elevation;
        const r = (zenith / 90) * this.radius * 0.45;

        const x = this.centerX + r * Math.sin(azRad);
        const y = this.centerY - r * Math.cos(azRad);

        return { x, y };
    }

    /**
     * Main render function
     */
    render() {
        const ctx = this.ctx;
        ctx.save();
        
        // Clear
        ctx.clearRect(0, 0, this.width, this.height);

        // Draw components
        this._drawGrid();
        this._drawHorizon();
        this._drawSunPath();
        this._drawCurrentSun();
        this._drawLegend();

        ctx.restore();
    }

    _drawGrid() {
        const ctx = this.ctx;

        // Elevation circles (every 15°)
        for (let elev = 0; elev <= 90; elev += 15) {
            const zenith = 90 - elev;
            const r = (zenith / 90) * this.radius * 0.45;
            
            ctx.beginPath();
            ctx.arc(this.centerX, this.centerY, r, Math.PI, 2 * Math.PI);
            ctx.strokeStyle = this.colors.grid;
            ctx.lineWidth = 1;
            ctx.stroke();

            // Label
            if (elev > 0 && elev < 90) {
                ctx.fillStyle = this.colors.gridText;
                ctx.font = '10px Inter, sans-serif';
                ctx.textAlign = 'center';
                ctx.fillText(`${elev}°`, this.centerX, this.centerY - r - 4);
            }
        }

        // Azimuth lines (every 30°)
        for (let az = 0; az < 360; az += 30) {
            const endPoint = this._project(az, 0);
            
            ctx.beginPath();
            ctx.moveTo(this.centerX, this.centerY);
            ctx.lineTo(endPoint.x, endPoint.y);
            ctx.strokeStyle = this.colors.grid;
            ctx.lineWidth = 0.5;
            ctx.stroke();
        }

        // Cardinal directions
        const cardinals = [
            { az: 0, label: 'N' },
            { az: 90, label: 'E' },
            { az: 180, label: 'S' },
            { az: 270, label: 'W' }
        ];

        ctx.font = 'bold 13px Inter, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';

        for (const c of cardinals) {
            const p = this._project(c.az, -5);
            ctx.fillStyle = this.colors.cardinal;
            ctx.fillText(c.label, p.x, Math.min(p.y, this.centerY + 20));
        }
    }

    _drawHorizon() {
        const ctx = this.ctx;
        const r = this.radius * 0.45;

        // Horizon line (semicircle)
        ctx.beginPath();
        ctx.arc(this.centerX, this.centerY, r, Math.PI, 2 * Math.PI);
        ctx.strokeStyle = this.colors.horizon;
        ctx.lineWidth = 2;
        ctx.stroke();

        // Horizon fill (ground)
        ctx.beginPath();
        ctx.arc(this.centerX, this.centerY, r, 0, Math.PI);
        ctx.fillStyle = 'rgba(255,107,53,0.03)';
        ctx.fill();

        // Straight baseline
        ctx.beginPath();
        ctx.moveTo(this.centerX - r, this.centerY);
        ctx.lineTo(this.centerX + r, this.centerY);
        ctx.strokeStyle = this.colors.horizon;
        ctx.lineWidth = 2;
        ctx.stroke();
    }

    _drawSunPath() {
        const ctx = this.ctx;
        if (!this.sunPath || this.sunPath.length < 2) return;

        // Filter to above-horizon points
        const aboveHorizon = this.sunPath.filter(p => p.elevation > 0);
        if (aboveHorizon.length < 2) return;

        // Glow effect
        ctx.beginPath();
        const firstP = this._project(aboveHorizon[0].azimuth, aboveHorizon[0].elevation);
        ctx.moveTo(firstP.x, firstP.y);

        for (let i = 1; i < aboveHorizon.length; i++) {
            const p = this._project(aboveHorizon[i].azimuth, aboveHorizon[i].elevation);
            ctx.lineTo(p.x, p.y);
        }

        ctx.strokeStyle = this.colors.sunPathGlow;
        ctx.lineWidth = 8;
        ctx.stroke();

        // Main path
        ctx.beginPath();
        ctx.moveTo(firstP.x, firstP.y);

        for (let i = 1; i < aboveHorizon.length; i++) {
            const p = this._project(aboveHorizon[i].azimuth, aboveHorizon[i].elevation);
            ctx.lineTo(p.x, p.y);
        }

        ctx.strokeStyle = this.colors.sunPath;
        ctx.lineWidth = 2.5;
        ctx.setLineDash([]);
        ctx.stroke();

        // Time markers (every hour)
        ctx.fillStyle = 'rgba(0,212,255,0.6)';
        for (const p of aboveHorizon) {
            if (p.time && p.time.endsWith(':00')) {
                const pt = this._project(p.azimuth, p.elevation);
                ctx.beginPath();
                ctx.arc(pt.x, pt.y, 3, 0, 2 * Math.PI);
                ctx.fill();

                // Time label
                ctx.fillStyle = 'rgba(0,212,255,0.7)';
                ctx.font = '9px JetBrains Mono, monospace';
                ctx.textAlign = 'center';
                ctx.fillText(p.time, pt.x, pt.y - 10);
                ctx.fillStyle = 'rgba(0,212,255,0.6)';
            }
        }
    }

    _drawCurrentSun() {
        const ctx = this.ctx;
        if (!this.currentPosition) return;

        const pos = this.currentPosition;
        if (pos.elevation <= 0) return;

        const pt = this._project(pos.azimuth, pos.elevation);

        // Outer glow
        const gradient = ctx.createRadialGradient(pt.x, pt.y, 2, pt.x, pt.y, 25);
        gradient.addColorStop(0, this.colors.sunGlow);
        gradient.addColorStop(1, 'transparent');
        ctx.fillStyle = gradient;
        ctx.fillRect(pt.x - 25, pt.y - 25, 50, 50);

        // Sun circle
        ctx.beginPath();
        ctx.arc(pt.x, pt.y, 8, 0, 2 * Math.PI);
        ctx.fillStyle = this.colors.sun;
        ctx.fill();

        // Inner highlight
        ctx.beginPath();
        ctx.arc(pt.x - 2, pt.y - 2, 3, 0, 2 * Math.PI);
        ctx.fillStyle = 'rgba(255,255,255,0.6)';
        ctx.fill();

        // Tracker line (from sun to horizon)
        ctx.beginPath();
        ctx.setLineDash([4, 4]);
        ctx.moveTo(pt.x, pt.y);
        ctx.lineTo(pt.x, this.centerY);
        ctx.strokeStyle = this.colors.trackerLine;
        ctx.lineWidth = 1;
        ctx.stroke();
        ctx.setLineDash([]);

        // Elevation & azimuth labels
        ctx.fillStyle = '#ffd700';
        ctx.font = 'bold 11px JetBrains Mono, monospace';
        ctx.textAlign = 'left';
        ctx.fillText(`El: ${pos.elevation.toFixed(1)}°`, pt.x + 15, pt.y - 5);
        ctx.fillText(`Az: ${pos.azimuth.toFixed(1)}°`, pt.x + 15, pt.y + 10);
    }

    _drawLegend() {
        const ctx = this.ctx;
        const x = 15;
        let y = 20;

        ctx.font = '10px Inter, sans-serif';
        ctx.textAlign = 'left';

        // Sun path
        ctx.fillStyle = this.colors.sunPath;
        ctx.fillRect(x, y - 4, 16, 3);
        ctx.fillStyle = 'rgba(255,255,255,0.5)';
        ctx.fillText('Sun Path', x + 22, y);
        y += 18;

        // Current sun
        ctx.beginPath();
        ctx.arc(x + 6, y - 2, 5, 0, 2 * Math.PI);
        ctx.fillStyle = this.colors.sun;
        ctx.fill();
        ctx.fillStyle = 'rgba(255,255,255,0.5)';
        ctx.fillText('Current Sun', x + 22, y);
        y += 18;

        // Tracker
        ctx.fillStyle = this.colors.trackerLine;
        ctx.setLineDash([3, 3]);
        ctx.beginPath();
        ctx.moveTo(x, y - 2);
        ctx.lineTo(x + 14, y - 2);
        ctx.strokeStyle = this.colors.trackerLine;
        ctx.lineWidth = 1;
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.fillStyle = 'rgba(255,255,255,0.5)';
        ctx.fillText('Tracker', x + 22, y);
    }

    destroy() {
        window.removeEventListener('resize', this._resizeHandler);
        if (this.animationFrame) {
            cancelAnimationFrame(this.animationFrame);
        }
    }
}

// Export for use in app.js
window.SunPathVisualizer = SunPathVisualizer;
