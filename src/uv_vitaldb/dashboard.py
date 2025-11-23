"""
Generador del HTML del dashboard
"""

from flask import Blueprint, request, Response
import logging

logger = logging.getLogger(__name__)

dashboard_bp = Blueprint('dashboard', __name__)

# Importar configuración
from .config import COLORS, PRESSURE_CONFIGS


def get_dashboard_html():
    """Genera el HTML del dashboard"""
    
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>VitalDB Dashboard</title>
        <script src="https://cdn.plot.ly/plotly-2.26.0.min.js"></script>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            .container { 
                max-width: 1400px;
                margin: 0 auto;
                background: white;
                border-radius: 10px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.2);
                overflow: hidden;
            }
            .header { 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 30px;
                text-align: center;
            }
            .header h1 { font-size: 28px; margin-bottom: 10px; }
            .header p { opacity: 0.9; }
            .content { padding: 30px; }
            .selector { 
                margin-bottom: 30px;
                display: flex;
                align-items: center;
                gap: 15px;
            }
            .selector label { font-weight: 600; }
            .selector input {
                padding: 10px 15px;
                font-size: 16px;
                border: 2px solid #667eea;
                border-radius: 5px;
                width: 150px;
            }
            .selector select {
                padding: 10px 15px;
                font-size: 16px;
                border: 2px solid #667eea;
                border-radius: 5px;
                background: white;
                cursor: pointer;
                font-weight: 500;
            }
            .selector button {
                padding: 10px 20px;
                font-size: 16px;
                background: #667eea;
                color: white;
                border: none;
                border-radius: 5px;
                cursor: pointer;
                font-weight: 600;
            }
            .selector button:hover {
                background: #764ba2;
            }
            .spinner {
                display: none;
                width: 40px;
                height: 40px;
                border: 4px solid rgba(102, 126, 234, 0.1);
                border-top: 4px solid #667eea;
                border-radius: 50%;
                animation: spin 1s linear infinite;
            }
            .spinner.active {
                display: inline-block;
            }
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
            .main-container {
                display: flex;
                gap: 20px;
                margin-bottom: 20px;
                align-items: flex-start;
                flex-wrap: wrap;
            }
            .chart-container {
                flex: 1;
                min-width: 100%;
                background: white;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                padding: 20px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                margin-bottom: 20px;
            }
            .stats-container {
                width: 100%;
                background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                padding: 20px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.15);
                margin-bottom: 20px;
            }
            .chart-container h3 { 
                margin-bottom: 15px;
                color: #333;
                font-size: 18px;
                font-weight: 600;
            }
            .stats-container h3 {
                margin-bottom: 15px;
                color: #333;
                font-size: 18px;
                font-weight: 600;
            }
            .chart { 
                width: 100%;
                height: 500px;
            }
            .stats {
                padding: 0;
                display: flex;
                gap: 15px;
                flex-wrap: wrap;
            }
            .stat-item { 
                margin: 0;
                padding: 12px 16px;
                background: rgba(255, 255, 255, 0.9);
                border-left: 4px solid #667eea;
                border-radius: 6px;
                font-size: 13px;
                flex: 0 1 auto;
                box-shadow: 0 2px 6px rgba(0,0,0,0.08);
                transition: transform 0.2s ease;
            }
            .stat-item:hover {
                transform: translateY(-2px);
                box-shadow: 0 4px 10px rgba(0,0,0,0.12);
            }
            .stat-item b { color: #667eea; display: block; font-size: 11px; text-transform: uppercase; letter-spacing: 0.5px; }
            .stat-item span { font-weight: 600; display: block; margin-top: 4px; color: #333; }
            .chart-bis {
                width: 100%;
                height: 600px;
            }
            .chart-spectrogram {
                width: 100%;
                height: 650px;
            }
            .loading { text-align: center; color: #999; padding: 20px; }
            .error { 
                background: #ffebee;
                color: #c62828;
                padding: 15px;
                border-radius: 5px;
                margin-bottom: 20px;
                display: none;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>Monitor de Vitales: HR, Presión y ETCO2</h1>
            </div>
            
            <div class="content">
                <div class="error" id="error-msg"></div>
                
                <div class="selector">
                    <label>Caso:</label>
                    <input type="number" id="customCaseInput" min="1" placeholder="Ingresa número de caso" value="2">
                    <label>Tiempo (seg):</label>
                    <select id="timeLimitSelect">
                        <option value="300">300s</option>
                        <option value="500">500s</option>
                        <option value="700" selected>700s (Defecto)</option>
                        <option value="1000">1000s</option>
                        <option value="2000">2000s</option>
                    </select>
                    <button onclick="loadCustomCase()">Cargar</button>
                    <div class="spinner" id="loadingSpinner"></div>
                </div>
                
                <div class="stats-container">
                    <h3>📊 Estadísticas</h3>
                    <div class="stats" id="stats">
                        <div class="loading">Cargando...</div>
                    </div>
                </div>
                
                <div class="chart-container">
                    <h3>� Vitales Monitoreados</h3>
                    <div class="chart" id="chart-full">
                        <div class="loading">Cargando...</div>
                    </div>
                </div>
                
                <div class="chart-container">
                    <h3>🧠 Señales BIS (Monitoreo de Consciencia)</h3>
                    <div class="chart-bis" id="chart-bis">
                        <div class="loading">Cargando señales BIS...</div>
                    </div>
                </div>
                
                <div class="chart-container">
                    <h3>🌊 Análisis Espectral EEG (Ondas Cerebrales)</h3>
                    <div class="chart-spectrogram" id="chart-spectrogram">
                        <div class="loading">Calculando espectrograma...</div>
                    </div>
                </div>
            </div>
        </div>
        
        <script>
            // Configuración de presión
            const PRESSURE_CONFIG = """ + str(PRESSURE_CONFIGS) + """;
            
            function showError(msg) {
                const el = document.getElementById('error-msg');
                el.textContent = msg;
                el.style.display = 'block';
                setTimeout(() => { el.style.display = 'none'; }, 5000);
            }
            
            function loadCase(caseId, timeLimit = 700) {
                // Mostrar spinner
                document.getElementById('loadingSpinner').classList.add('active');
                
                // Cargar vitales completos (HR + Presiones) con el timeLimit especificado
                fetch(`/api/vitals/case/${caseId}/full?time_limit=${timeLimit}`)
                    .then(r => r.json())
                    .then(vitalData => {
                        const signals = vitalData.data.signals;
                        
                        // Preparar datos para gráfica
                        const traces = [];
                        let statsHtml = '';
                        let hasPresure = false;
                        let hasETCO2 = false;
                        
                        // Función auxiliar para formatear valores null
                        const formatStat = (val) => val === null ? 'N/A' : val.toFixed(1);
                        
                        // Trace de HR
                        if (signals['Solar8000/HR'] && signals['Solar8000/HR'].stats.valid_points > 0) {
                            const hr = signals['Solar8000/HR'];
                            traces.push({
                                x: hr.time,
                                y: hr.values,
                                type: 'scatter',
                                mode: 'lines',
                                name: 'HR (bpm)',
                                line: { color: '#667eea', width: 2 },
                                yaxis: 'y1'
                            });
                            
                            const hrStats = hr.stats;
                            statsHtml += `<div class="stat-item"><b>HR Mín:</b> <span>${formatStat(hrStats.min)} bpm</span></div>`;
                            statsHtml += `<div class="stat-item"><b>HR Máx:</b> <span>${formatStat(hrStats.max)} bpm</span></div>`;
                            statsHtml += `<div class="stat-item"><b>HR Prom:</b> <span>${formatStat(hrStats.mean)} bpm</span></div>`;
                        }
                        
                        // Buscar presiones disponibles (cualquier fuente)
                        let sbpSignal = null;
                        let dbpSignal = null;
                        let mbpSignal = null;
                        
                        // Opciones de presión en orden de preferencia
                        const pressureOptions = [
                            { sbp: 'Solar8000/NIBP_SBP', dbp: 'Solar8000/NIBP_DBP', mbp: 'Solar8000/NIBP_MBP' },
                            { sbp: 'Solar8000/ART_SBP', dbp: 'Solar8000/ART_DBP', mbp: 'Solar8000/ART_MBP' },
                            { sbp: 'SNUADC/ART', dbp: 'Solar8000/ART_DBP', mbp: 'Solar8000/ART_MBP' },
                            { sbp: 'EV1000/ART_MBP', dbp: null, mbp: 'EV1000/ART_MBP' }
                        ];
                        
                        for (const option of pressureOptions) {
                            if (signals[option.sbp] && signals[option.sbp].stats.valid_points > 0) {
                                sbpSignal = option.sbp;
                                dbpSignal = option.dbp;
                                mbpSignal = option.mbp;
                                break;
                            }
                        }
                        
                        // Trace de presión (si existe)
                        if (sbpSignal && signals[sbpSignal] && signals[sbpSignal].stats.valid_points > 0) {
                            const sbp = signals[sbpSignal];
                            const dbp = dbpSignal && signals[dbpSignal] ? signals[dbpSignal] : null;
                            
                            // Crear líneas verticales separadas para cada medición NUEVA (filtrar duplicados)
                            if (!dbp || (dbp && dbp.stats.valid_points > 0)) {
                                let xLines = [];
                                let yLines = [];
                                let mbpX = [];
                                let mbpY = [];
                                
                                // Variables para detectar cambios
                                let lastSBP = null;
                                let lastDBP = null;
                                const hOffset = 3;  // Offset horizontal para los extremos
                                
                                for (let i = 0; i < sbp.time.length; i++) {
                                    const t = sbp.time[i];
                                    const s = sbp.values[i];
                                    
                                    // Obtener DBP si existe
                                    let d = null;
                                    if (dbp) {
                                        const dbpIdx = dbp.time.indexOf(t);
                                        if (dbpIdx >= 0) {
                                            d = dbp.values[dbpIdx];
                                        }
                                    }
                                    
                                    // Solo graficar si la medición cambió
                                    if (lastSBP === null || s !== lastSBP || d !== lastDBP) {
                                        if (d !== null) {
                                            // Línea horizontal superior (SBP)
                                            xLines.push(t - hOffset);
                                            yLines.push(s);
                                            xLines.push(t + hOffset);
                                            yLines.push(s);
                                            
                                            // Línea vertical central
                                            xLines.push(t);
                                            yLines.push(s);
                                            xLines.push(t);
                                            yLines.push(d);
                                            
                                            // Línea horizontal inferior (DBP)
                                            xLines.push(t - hOffset);
                                            yLines.push(d);
                                            xLines.push(t + hOffset);
                                            yLines.push(d);
                                            
                                            // Punto medio para el marcador
                                            const mid = (s + d) / 2;
                                            mbpX.push(t);
                                            mbpY.push(mid);
                                        } else {
                                            // Solo SBP (sin DBP)
                                            xLines.push(t - hOffset);
                                            yLines.push(s);
                                            xLines.push(t + hOffset);
                                            yLines.push(s);
                                            
                                            mbpX.push(t);
                                            mbpY.push(s);
                                        }
                                        
                                        xLines.push(null);  // Romper línea para siguiente medición
                                        yLines.push(null);
                                        
                                        // Actualizar últimos valores
                                        lastSBP = s;
                                        lastDBP = d;
                                    }
                                }
                                
                                // Trace de líneas verticales de presión con horizontales
                                if (xLines.length > 0) {
                                    traces.push({
                                        x: xLines,
                                        y: yLines,
                                        type: 'scatter',
                                        mode: 'lines',
                                        name: 'Presión',
                                        line: { color: '#ff6b6b', width: 2 },
                                        yaxis: 'y2',
                                        hoverinfo: 'skip',
                                        showlegend: true
                                    });
                                    
                                    // Trace de puntos medios (MBP)
                                    if (mbpX.length > 0) {
                                        traces.push({
                                            x: mbpX,
                                            y: mbpY,
                                            type: 'scatter',
                                            mode: 'markers',
                                            name: 'MBP (Media)',
                                            marker: { 
                                                color: '#ff6b6b',
                                                size: 6,
                                                symbol: 'circle'
                                            },
                                            yaxis: 'y2',
                                            hovertemplate: 'MBP: %{y:.1f} mmHg<br>Tiempo: %{x} s<extra></extra>'
                                        });
                                    }
                                }
                                
                                hasPresure = true;
                                const sbpStats = sbp.stats;
                                const dbpStats = dbp ? dbp.stats : {};
                                statsHtml += `<div class="stat-item"><b>SBP Mín:</b> <span>${formatStat(sbpStats.min)} mmHg</span></div>`;
                                statsHtml += `<div class="stat-item"><b>SBP Máx:</b> <span>${formatStat(sbpStats.max)} mmHg</span></div>`;
                                if (dbpStats.min !== undefined) {
                                    statsHtml += `<div class="stat-item"><b>DBP Mín:</b> <span>${formatStat(dbpStats.min)} mmHg</span></div>`;
                                    statsHtml += `<div class="stat-item"><b>DBP Máx:</b> <span>${formatStat(dbpStats.max)} mmHg</span></div>`;
                                }
                            }
                        }
                        
                        // Cargar ETCO2 (en paralelo, si existe)
                        fetch(`/api/etco2/case/${caseId}/full?time_limit=${timeLimit}`)
                            .then(r => r.json())
                            .then(etco2Data => {
                                if (etco2Data.etco2 && etco2Data.etco2.time && etco2Data.etco2.time.length > 0) {
                                    const etco2 = etco2Data.etco2;
                                    
                                    traces.push({
                                        x: etco2.time,
                                        y: etco2.values,
                                        type: 'scatter',
                                        mode: 'lines+markers',
                                        name: 'ETCO2 (mmHg)',
                                        line: { color: '#ffd700', width: 2 },
                                        marker: { size: 5, color: '#ffd700' },
                                        yaxis: 'y3',
                                        hovertemplate: 'ETCO2: %{y:.1f} mmHg<br>Tiempo: %{x} s<extra></extra>'
                                    });
                                    
                                    hasETCO2 = true;
                                    const etco2Stats = etco2.stats;
                                    statsHtml += `<div class="stat-item" style="border-left-color: #ffd700;"><b>ETCO2 Mín:</b> <span>${formatStat(etco2Stats.min)} mmHg</span></div>`;
                                    statsHtml += `<div class="stat-item" style="border-left-color: #ffd700;"><b>ETCO2 Máx:</b> <span>${formatStat(etco2Stats.max)} mmHg</span></div>`;
                                    statsHtml += `<div class="stat-item" style="border-left-color: #ffd700;"><b>ETCO2 Prom:</b> <span>${formatStat(etco2Stats.mean)} mmHg</span></div>`;
                                    
                                    renderChart(caseId, traces, hasPresure, hasETCO2, statsHtml);
                                } else {
                                    renderChart(caseId, traces, hasPresure, hasETCO2, statsHtml);
                                }
                            })
                            .catch(err => {
                                console.log("ETCO2 no disponible, renderizando sin ETCO2");
                                renderChart(caseId, traces, hasPresure, hasETCO2, statsHtml);
                            });
                        
                        // Cargar BIS en paralelo
                        loadBISChart(caseId, timeLimit);
                        
                        // Cargar Espectrograma EEG en paralelo
                        loadEEGSpectrogram(caseId, timeLimit);
                    })
                    .catch(e => {
                        console.error('Error:', e);
                        showError('Error cargando vitales');
                    });
            }
            
            function loadBISChart(caseId, timeLimit = 700) {
                fetch(`/api/bis/case/${caseId}/full?time_limit=${timeLimit}`)
                    .then(r => r.json())
                    .then(bisData => {
                        if (bisData.bis && bisData.bis.signals && Object.keys(bisData.bis.signals).length > 0) {
                            renderBISChart(caseId, bisData.bis);
                        } else {
                            document.getElementById('chart-bis').innerHTML = '<p style="text-align: center; color: #999; padding: 40px;">BIS no disponible para este caso</p>';
                        }
                    })
                    .catch(err => {
                        console.log("BIS no disponible");
                        document.getElementById('chart-bis').innerHTML = '<p style="text-align: center; color: #999; padding: 40px;">BIS no disponible para este caso</p>';
                    });
            }
            
            function renderBISChart(caseId, bisData) {
                const traces = [];
                const colors = {
                    'BIS/BIS': '#00d084',
                    'BIS/EEG1_WAV': '#8b5cf6',
                    'BIS/EEG2_WAV': '#ec4899',
                    'BIS/EMG': '#f59e0b',
                    'BIS/SEF': '#06b6d4',
                    'BIS/SQI': '#10b981',
                    'BIS/SR': '#ef4444'
                };
                
                // Crear traces para cada señal BIS
                Object.entries(bisData.signals).forEach(([signalName, signalData]) => {
                    const color = colors[signalName] || '#667eea';
                    traces.push({
                        x: signalData.time,
                        y: signalData.values,
                        type: 'scatter',
                        mode: 'lines',
                        name: signalName.replace('BIS/', ''),
                        line: { color: color, width: 1.5 },
                        hovertemplate: `${signalName}: %{y:.2f}<br>Tiempo: %{x} s<extra></extra>`
                    });
                });
                
                const layout = {
                    title: `Caso ${caseId} - Señales BIS`,
                    xaxis: { title: 'Tiempo (segundos)' },
                    yaxis: { title: 'Amplitud' },
                    margin: { l: 60, r: 60, t: 40, b: 50 },
                    responsive: true,
                    hovermode: 'x unified',
                    height: 600
                };
                
                Plotly.newPlot('chart-bis', traces, layout);
            }
            function renderChart(caseId, traces, hasPresure, hasETCO2, statsHtml) {
                        // Ocultar spinner cuando se renderiza
                        document.getElementById('loadingSpinner').classList.remove('active');
                        
                        // Layout con múltiples ejes Y
                        const layout = {
                            title: `Caso ${caseId} - Vitales${hasPresure ? ' (HR, Presiones' : ' (HR'}${hasETCO2 ? ', ETCO2' : ''}${hasPresure || hasETCO2 ? ')' : ''}`,
                            xaxis: { title: 'Tiempo (segundos)' },
                            yaxis: { 
                                title: 'HR (bpm)',
                                titlefont: { color: '#667eea' },
                                tickfont: { color: '#667eea' }
                            },
                            margin: { l: 60, r: 120, t: 40, b: 50 },
                            responsive: true,
                            hovermode: 'x unified',
                            shapes: []
                        };
                        
                        // Añadir segundo eje Y para presiones
                        if (hasPresure) {
                            layout.yaxis2 = {
                                title: 'Presión (mmHg)',
                                titlefont: { color: '#ff6b6b' },
                                tickfont: { color: '#ff6b6b' },
                                overlaying: 'y',
                                side: 'right'
                            };
                            
                            // Obtener rango de tiempo para las bandas
                            let minTime = Infinity, maxTime = -Infinity;
                            for (let trace of traces) {
                                if (trace.x && trace.x.length > 0) {
                                    minTime = Math.min(minTime, ...trace.x.filter(x => x !== null));
                                    maxTime = Math.max(maxTime, ...trace.x.filter(x => x !== null));
                                }
                            }
                            
                            if (minTime !== Infinity) {
                                // Banda para SBP (verde claro - normal)
                                layout.shapes.push({
                                    type: 'rect',
                                    xref: 'paper',
                                    yref: 'y2',
                                    x0: 0,
                                    y0: PRESSURE_CONFIG.sbp.mean - PRESSURE_CONFIG.sbp.sd,
                                    x1: 1,
                                    y1: PRESSURE_CONFIG.sbp.mean + PRESSURE_CONFIG.sbp.sd,
                                    fillcolor: 'rgba(34, 139, 34, 0.1)',
                                    line: { color: 'rgba(34, 139, 34, 0.3)', width: 1, dash: 'dash' },
                                    name: 'SBP Normal'
                                });
                                
                                // Banda para DBP (azul claro - normal)
                                layout.shapes.push({
                                    type: 'rect',
                                    xref: 'paper',
                                    yref: 'y2',
                                    x0: 0,
                                    y0: PRESSURE_CONFIG.dbp.mean - PRESSURE_CONFIG.dbp.sd,
                                    x1: 1,
                                    y1: PRESSURE_CONFIG.dbp.mean + PRESSURE_CONFIG.dbp.sd,
                                    fillcolor: 'rgba(65, 105, 225, 0.1)',
                                    line: { color: 'rgba(65, 105, 225, 0.3)', width: 1, dash: 'dot' },
                                    name: 'DBP Normal'
                                });
                                
                                // Banda para MBP (naranja claro - normal)
                                layout.shapes.push({
                                    type: 'rect',
                                    xref: 'paper',
                                    yref: 'y2',
                                    x0: 0,
                                    y0: PRESSURE_CONFIG.mbp.mean - PRESSURE_CONFIG.mbp.sd,
                                    x1: 1,
                                    y1: PRESSURE_CONFIG.mbp.mean + PRESSURE_CONFIG.mbp.sd,
                                    fillcolor: 'rgba(255, 140, 0, 0.1)',
                                    line: { color: 'rgba(255, 140, 0, 0.3)', width: 1, dash: 'dashdot' },
                                    name: 'MBP Normal'
                                });
                            }
                        }
                        
                        // Añadir tercer eje Y para ETCO2
                        if (hasETCO2) {
                            layout.yaxis3 = {
                                title: 'ETCO2 (mmHg)',
                                titlefont: { color: '#ffd700' },
                                tickfont: { color: '#ffd700' },
                                overlaying: 'y',
                                side: 'far right',
                                position: 0.95
                            };
                            
                            // Banda de referencia para ETCO2 (35-45 mmHg)
                            layout.shapes.push({
                                type: 'rect',
                                xref: 'paper',
                                yref: 'y3',
                                x0: 0,
                                y0: 35,
                                x1: 1,
                                y1: 45,
                                fillcolor: 'rgba(255, 215, 0, 0.1)',
                                line: { color: 'rgba(255, 215, 0, 0.3)', width: 1, dash: 'solid' },
                                name: 'ETCO2 Normal'
                            });
                        }
                        
                        Plotly.newPlot('chart-full', traces, layout);
                        document.getElementById('stats').innerHTML = statsHtml;
            }
            
            function loadEEGSpectrogram(caseId, timeLimit = 700) {
                fetch(`/api/eeg/spectrogram/${caseId}?time_limit=${timeLimit}`)
                    .then(r => r.json())
                    .then(data => {
                        if (data.spectrogram && data.spectrogram.bands) {
                            renderEEGSpectrogram(caseId, data.spectrogram);
                        } else {
                            document.getElementById('chart-spectrogram').innerHTML = '<p style="text-align: center; color: #999; padding: 40px;">Espectrograma EEG no disponible para este caso</p>';
                        }
                    })
                    .catch(err => {
                        console.log("Espectrograma no disponible");
                        document.getElementById('chart-spectrogram').innerHTML = '<p style="text-align: center; color: #999; padding: 40px;">Espectrograma EEG no disponible</p>';
                    });
            }
            
            function renderEEGSpectrogram(caseId, spectroData) {
                const zValues = spectroData.z;  // Matriz de energía normalizada
                const frequencies = spectroData.frequencies;  // Eje Y (Hz)
                const times = spectroData.time;  // Eje X (segundos)
                const bands = spectroData.bands;  // Información de bandas
                
                // Crear líneas verticales para marcar bandas de frecuencia
                const shapes = [];
                const annotations = [];
                
                for (const [bandName, bandInfo] of Object.entries(bands)) {
                    const [freqMin, freqMax] = bandInfo.range;
                    const freqMid = (freqMin + freqMax) / 2;
                    
                    // Línea en frecuencia mínima
                    shapes.push({
                        type: 'line',
                        xref: 'paper',
                        yref: 'y',
                        x0: 0,
                        x1: 1,
                        y0: freqMin,
                        y1: freqMin,
                        line: { color: 'rgba(100, 100, 100, 0.3)', width: 1, dash: 'dot' }
                    });
                    
                    // Etiqueta de banda
                    annotations.push({
                        x: 0.02,
                        y: freqMid,
                        xref: 'paper',
                        yref: 'y',
                        text: bandInfo.label.split(' (')[0],  // Solo el nombre, sin Hz
                        showarrow: false,
                        font: { size: 10, color: '#666' },
                        align: 'left'
                    });
                }
                
                // Convertir tiempos a MINUTOS (como en el notebook de referencia)
                const timesMinutes = times.map(t => t / 60.0);
                
                // Crear trace de heatmap real por frecuencia
                const trace = {
                    z: zValues,
                    x: timesMinutes,  // Tiempo en MINUTOS
                    y: frequencies,
                    type: 'heatmap',
                    colorscale: 'Jet',  // Colormap 'jet' como en código de referencia
                    zmin: 0,  // Normalizado 0-1 (corresponde a -25 a 15 dB)
                    zmax: 1,
                    colorbar: {
                        title: 'Potencia<br>(dB)',
                        thickness: 20,
                        len: 0.8,
                        tickmode: 'array',
                        tickvals: [0, 0.25, 0.5, 0.75, 1],
                        ticktext: ['-25', '-15', '-5', '5', '15']  // Rango -25 a 15 dB
                    },
                    hovertemplate: '<b>Frecuencia:</b> %{y:.1f} Hz<br><b>Tiempo:</b> %{x:.2f} min<br><b>Potencia:</b> %{z:.3f}<extra></extra>'
                };
                
                const layout = {
                    title: `Caso ${caseId} - Espectrograma EEG en Tiempo-Frecuencia (Análisis de Ondas Cerebrales)`,
                    xaxis: { 
                        title: 'Tiempo (minutos)',  // CAMBIO: minutos en lugar de segundos
                        showgrid: true,
                        gridcolor: 'rgba(200, 200, 200, 0.2)'
                    },
                    yaxis: { 
                        title: 'Frecuencia (Hz)',
                        showgrid: true,
                        gridcolor: 'rgba(200, 200, 200, 0.2)',
                        zeroline: false
                    },
                    margin: { l: 80, r: 100, t: 70, b: 60 },
                    height: 600,
                    responsive: true,
                    hovermode: 'closest',
                    shapes: shapes,
                    annotations: annotations
                };
                
                Plotly.newPlot('chart-spectrogram', [trace], layout);
            }
            
            // Cargar lista de casos disponibles (opcional, para info)
            function loadAvailableCases() {
                fetch('/api/cases')
                    .then(r => r.json())
                    .then(data => {
                        console.log('Casos disponibles en VitalDB:', data.available_cases);
                    })
                    .catch(err => console.log('No se pudo cargar lista de casos'));
            }
            
            // Cargar caso personalizado
            function loadCustomCase() {
                const caseId = document.getElementById('customCaseInput').value;
                const timeLimit = document.getElementById('timeLimitSelect').value;
                if (caseId) {
                    loadCase(caseId, parseInt(timeLimit));
                }
            }
            
            // Permitir Enter en input
            document.getElementById('customCaseInput').addEventListener('keypress', (e) => {
                if (e.key === 'Enter') loadCustomCase();
            });
            
            // Cargar caso inicial (2) al abrir la página
            window.addEventListener('load', () => {
                loadAvailableCases();
                loadCase(2, 700);  // 700 segundos por defecto
            });
        </script>
    </body>
    </html>
    """
    return html


@dashboard_bp.route('/dashboard', methods=['GET'])
def dashboard():
    """Servir el dashboard HTML"""
    case_id = request.args.get('case', 2, type=int)
    html = get_dashboard_html()
    return Response(html, mimetype='text/html')


@dashboard_bp.route('/', methods=['GET'])
def index():
    """Redirige al dashboard"""
    return '<meta http-equiv="refresh" content="0;url=/dashboard" />'
