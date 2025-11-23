
from flask import Flask, jsonify, render_template_string
from flask_cors import CORS
import json
import numpy as np
import vitaldb as vd
from datetime import datetime
import os

app = Flask(__name__)
CORS(app)  # Permitir acceso desde frontend

# Caché en memoria para optimizar
hr_cache = {}

def get_hr_cached(case_id, signal_name='Solar8000/HR', time_limit=700):
    """Obtiene datos con caché para evitar cargar múltiples veces"""
    cache_key = f"{case_id}_{signal_name}_{time_limit}"

    if cache_key not in hr_cache:
        hr_data = vd.load_case(case_id, [signal_name], 1)
        hr_raw = hr_data[:time_limit, 0]

        time = np.arange(len(hr_raw))
        valid_mask = ~np.isnan(hr_raw)
        time_valid = time[valid_mask]
        hr_valid = hr_raw[valid_mask]

        hr_cache[cache_key] = {
            'time': time_valid.tolist(),
            'hr': hr_valid.tolist(),
            'stats': {
                'min': float(np.nanmin(hr_raw)),
                'max': float(np.nanmax(hr_raw)),
                'mean': float(np.nanmean(hr_raw)),
                'std': float(np.nanstd(hr_raw)),
                'valid_points': int(np.sum(valid_mask)),
                'total_points': len(hr_raw)
            }
        }

    return hr_cache[cache_key]

# ============ ENDPOINTS OPTIMIZADOS ============

@app.route('/api/health', methods=['GET'])
def health():
    """Health check del servidor"""
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.now().isoformat(),
        'cached_cases': list(hr_cache.keys())
    })

@app.route('/api/cases', methods=['GET'])
def get_cases():
    """Retorna lista de casos disponibles (desde metadata)"""
    return jsonify({
        'cases': [2, 3, 4, 5],  # Ajusta según tus casos
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/hr/case/<int:case_id>/summary', methods=['GET'])
def get_case_summary(case_id):
    """Solo estadísticas (más rápido para listar casos)"""
    try:
        data = get_hr_cached(case_id)
        return jsonify({
            'case_id': case_id,
            'statistics': data['stats'],
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 404

@app.route('/api/hr/case/<int:case_id>/full', methods=['GET'])
def get_case_full(case_id):
    """Datos completos (para gráficas detalladas)"""
    try:
        data = get_hr_cached(case_id)
        return jsonify({
            'case_id': case_id,
            'metadata': {
                'signal': 'Solar8000/HR',
                'time_limit': 700,
                'timestamp': datetime.now().isoformat()
            },
            'statistics': data['stats'],
            'data': {
                'time': data['time'],
                'heart_rate': data['hr']
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 404

@app.route('/api/hr/case/<int:case_id>/chunked', methods=['GET'])
def get_case_chunked(case_id):
    """Datos divididos en chunks para optimizar transferencia (para gráficas con zoom)"""
    try:
        from flask import request

        chunk_size = int(request.args.get('chunk_size', 100))
        data = get_hr_cached(case_id)

        time_data = data['time']
        hr_data = data['hr']

        # Reducir datos cada N puntos
        indices = np.arange(0, len(time_data), chunk_size)
        chunked_time = [time_data[i] for i in indices if i < len(time_data)]
        chunked_hr = [hr_data[i] for i in indices if i < len(time_data)]

        return jsonify({
            'case_id': case_id,
            'original_points': len(time_data),
            'chunked_points': len(chunked_time),
            'chunk_size': chunk_size,
            'data': {
                'time': chunked_time,
                'heart_rate': chunked_hr
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 404

@app.route('/api/hr/cases/summary', methods=['GET'])
def get_all_summary():
    """Resumen de todos los casos (para dashboard principal)"""
    try:
        cases = [2, 3, 4, 5]  # Ajusta
        summaries = {}

        for case_id in cases:
            try:
                data = get_hr_cached(case_id)
                summaries[case_id] = data['stats']
            except:
                summaries[case_id] = {'error': 'No disponible'}

        return jsonify({
            'cases': summaries,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============ DASHBOARD HTML EMBEDDING ============

@app.route('/dashboard', methods=['GET'])
def dashboard():
    """Página del dashboard con gráficas integradas"""
    from flask import request
    case_id = request.args.get('case', 2, type=int)

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>HR Dashboard - Caso {case_id}</title>
        <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
            .container {{ max-width: 1400px; margin: 0 auto; }}
            .header {{ background: #1f77b4; color: white; padding: 20px; border-radius: 5px; }}
            .grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 20px; }}
            .card {{ background: white; padding: 15px; border-radius: 5px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }}
            .chart {{ width: 100%; height: 400px; }}
            .stats {{ padding: 15px; }}
            .stat-item {{ margin: 10px 0; padding: 10px; background: #f9f9f9; border-left: 3px solid #1f77b4; }}
            .selector {{ margin: 20px 0; }}
            select {{ padding: 10px; font-size: 16px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🏥 HR Monitor Dashboard</h1>
                <p>Visualización en Tiempo Real de Frecuencia Cardíaca</p>
            </div>

            <div class="selector">
                <label>Seleccionar Caso:</label>
                <select id="caseSelect" onchange="loadCase(this.value)">
                    <option value="2">Caso 2</option>
                    <option value="3">Caso 3</option>
                    <option value="4">Caso 4</option>
                    <option value="5">Caso 5</option>
                </select>
            </div>

            <div class="grid">
                <div class="card">
                    <h3>Gráfica Completa</h3>
                    <div class="chart" id="chart-full"></div>
                </div>
                <div class="card">
                    <h3>Estadísticas</h3>
                    <div class="stats" id="stats"></div>
                </div>
            </div>

            <div class="card" style="margin-top: 20px;">
                <h3>Gráfica con Zoom (datos reducidos para mejor performance)</h3>
                <div class="chart" id="chart-chunked"></div>
            </div>
        </div>

        <script>
            function loadCase(caseId) {{
                // Cargar estadísticas
                fetch(`/api/hr/case/${{caseId}}/summary`)
                    .then(r => r.json())
                    .then(data => {{
                        let html = '';
                        const stats = data.statistics;
                        html += `<div class="stat-item"><b>HR Min:</b> ${{stats.min.toFixed(2)}} bpm</div>`;
                        html += `<div class="stat-item"><b>HR Max:</b> ${{stats.max.toFixed(2)}} bpm</div>`;
                        html += `<div class="stat-item"><b>HR Promedio:</b> ${{stats.mean.toFixed(2)}} bpm</div>`;
                        html += `<div class="stat-item"><b>Std Dev:</b> ${{stats.std.toFixed(2)}}</div>`;
                        html += `<div class="stat-item"><b>Puntos válidos:</b> ${{stats.valid_points}}/${{stats.total_points}}</div>`;
                        document.getElementById('stats').innerHTML = html;
                    }});

                // Cargar gráfica completa
                fetch(`/api/hr/case/${{caseId}}/full`)
                    .then(r => r.json())
                    .then(data => {{
                        Plotly.newPlot('chart-full', [{{
                            x: data.data.time,
                            y: data.data.heart_rate,
                            type: 'scatter',
                            mode: 'lines',
                            name: 'HR'
                        }}], {{
                            title: `Caso ${{caseId}} - Datos Completos`,
                            xaxis: {{ title: 'Tiempo (s)' }},
                            yaxis: {{ title: 'HR (bpm)' }}
                        }});
                    }});

                // Cargar gráfica chunked
                fetch(`/api/hr/case/${{caseId}}/chunked?chunk_size=50`)
                    .then(r => r.json())
                    .then(data => {{
                        Plotly.newPlot('chart-chunked', [{{
                            x: data.data.time,
                            y: data.data.heart_rate,
                            type: 'scatter',
                            mode: 'lines+markers',
                            name: 'HR (reducido)'
                        }}], {{
                            title: `Caso ${{caseId}} - Datos Optimizados (${{data.chunked_points}} puntos)`,
                            xaxis: {{ title: 'Tiempo (s)' }},
                            yaxis: {{ title: 'HR (bpm)' }}
                        }});
                    }});
            }}

            // Cargar caso inicial
            loadCase(document.getElementById('caseSelect').value);
        </script>
    </body>
    </html>
    """
    return render_template_string(html)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
