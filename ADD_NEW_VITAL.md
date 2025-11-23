# 🚀 Guía Rápida: Agregar Nuevos Vitales

## Resumen Ejecutivo

Con la arquitectura modular, agregar un nuevo vital (como SpO2, Temperatura, etc.) es simple. Sigue este patrón de 4 pasos.

---

## 📋 Checklist: Agregar Nuevo Vital `{VITAL}`

### Paso 1️⃣: Configuración (`config.py`)

```python
# Agregar configuración del vital
{VITAL}_CONFIGS = {
    '{vital_short}': {'mean': X, 'sd': Y}  # Rango normal: X±Y
}

# Agregar opciones de señal (en orden de preferencia)
{VITAL}_SIGNAL_OPTIONS = [
    {
        'signals': ['Sensor1/{VITAL}'],
        '{vital_short}': 'Sensor1/{VITAL}'
    },
    {
        'signals': ['Sensor2/{VITAL}'],
        '{vital_short}': 'Sensor2/{VITAL}'
    }
]

# Agregar color
COLORS = {
    # ... colores existentes ...
    '{vital_short}': '#XXXXXX',  # Color hex
    '{vital_short}_ref': 'rgba(X, X, X, 0.1)'  # Transparente
}
```

**Ejemplo Real (SpO2):**
```python
SPO2_CONFIGS = {
    'spo2': {'mean': 97, 'sd': 2}  # Normal: 95-100%
}

SPO2_SIGNAL_OPTIONS = [
    {'signals': ['Solar8000/SpO2'], 'spo2': 'Solar8000/SpO2'},
    {'signals': ['Primus/SpO2'], 'spo2': 'Primus/SpO2'}
]

COLORS['spo2'] = '#00ff00'
COLORS['spo2_ref'] = 'rgba(0, 255, 0, 0.1)'
```

---

### Paso 2️⃣: Data Layer (`data_loader.py`)

```python
def get_{vital_short}_cached(case_id: int, time_limit: int = 700) -> Optional[Dict]:
    """
    Obtiene datos de {VITAL} con detección automática de fuente.
    
    Args:
        case_id: ID del caso
        time_limit: Límite de tiempo en segundos
        
    Returns:
        Dict con datos de {VITAL} o None si no está disponible
    """
    from .config import {VITAL}_SIGNAL_OPTIONS
    
    for option in {VITAL}_SIGNAL_OPTIONS:
        {vital_short}_signal = option['{vital_short}']
        try:
            data = get_signal_cached(case_id, [{vital_short}_signal], time_limit)
            signal_data = data['signals'][{vital_short}_signal]
            
            if signal_data['stats']['valid_points'] > 0:
                logger.info(f"✓ {VITAL} encontrado: {{{vital_short}_signal}}")
                return {
                    'source': {vital_short}_signal,
                    'time': signal_data['time'],
                    'values': signal_data['values'],
                    'stats': signal_data['stats']
                }
        except Exception as e:
            logger.debug(f"⚠️  {{{vital_short}_signal}} no disponible: {e}")
            continue
    
    logger.warning(f"❌ {VITAL} no disponible para caso {case_id}")
    return None
```

**Ejemplo Real (SpO2):**
```python
def get_spo2_cached(case_id: int, time_limit: int = 700) -> Optional[Dict]:
    """Obtiene datos de SpO2 con detección automática de fuente."""
    from .config import SPO2_SIGNAL_OPTIONS
    
    for option in SPO2_SIGNAL_OPTIONS:
        spo2_signal = option['spo2']
        try:
            data = get_signal_cached(case_id, [spo2_signal], time_limit)
            signal_data = data['signals'][spo2_signal]
            
            if signal_data['stats']['valid_points'] > 0:
                logger.info(f"✓ SpO2 encontrado: {spo2_signal}")
                return {
                    'source': spo2_signal,
                    'time': signal_data['time'],
                    'values': signal_data['values'],
                    'stats': signal_data['stats']
                }
        except Exception as e:
            logger.debug(f"⚠️  {spo2_signal} no disponible: {e}")
            continue
    
    logger.warning(f"❌ SpO2 no disponible para caso {case_id}")
    return None
```

---

### Paso 3️⃣: API Endpoint (`api_routes.py`)

```python
@api_bp.route('/api/{vital_short}/case/<int:case_id>/full', methods=['GET'])
def get_{vital_short}_full(case_id: int):
    """Obtiene datos completos de {VITAL} para un caso"""
    try:
        from .data_loader import get_{vital_short}_cached
        
        if case_id not in [2, 3, 4, 5]:
            return jsonify({'error': f'Caso {case_id} no disponible'}), 404
        
        {vital_short}_data = get_{vital_short}_cached(case_id, time_limit=TIME_LIMIT)
        
        if {vital_short}_data is None:
            return jsonify({
                'case_id': case_id,
                '{vital_short}': None,
                'message': '{VITAL} no disponible para este caso'
            }), 200
        
        return jsonify({
            'case_id': case_id,
            '{vital_short}': {
                'time': {vital_short}_data['time'],
                'values': {vital_short}_data['values'],
                'stats': {vital_short}_data['stats'],
                'source': {vital_short}_data['source']
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Error en get_{vital_short}_full: {e}")
        return jsonify({'error': str(e)}), 500
```

**Ejemplo Real (SpO2):**
```python
@api_bp.route('/api/spo2/case/<int:case_id>/full', methods=['GET'])
def get_spo2_full(case_id: int):
    """Obtiene datos completos de SpO2 para un caso"""
    try:
        from .data_loader import get_spo2_cached
        
        if case_id not in [2, 3, 4, 5]:
            return jsonify({'error': f'Caso {case_id} no disponible'}), 404
        
        spo2_data = get_spo2_cached(case_id, time_limit=TIME_LIMIT)
        
        if spo2_data is None:
            return jsonify({
                'case_id': case_id,
                'spo2': None,
                'message': 'SpO2 no disponible para este caso'
            }), 200
        
        return jsonify({
            'case_id': case_id,
            'spo2': {
                'time': spo2_data['time'],
                'values': spo2_data['values'],
                'stats': spo2_data['stats'],
                'source': spo2_data['source']
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Error en get_spo2_full: {e}")
        return jsonify({'error': str(e)}), 500
```

---

### Paso 4️⃣: Dashboard Visualization (`dashboard.py`)

En la función `loadCase()`, agregar:

```javascript
// Cargar {VITAL} en paralelo
fetch(`/api/{vital_short}/case/${caseId}/full`)
    .then(r => r.json())
    .then({vital_short}Data => {
        if ({vital_short}Data.{vital_short} && {vital_short}Data.{vital_short}.time) {
            const {vital_short} = {vital_short}Data.{vital_short};
            
            traces.push({
                x: {vital_short}.time,
                y: {vital_short}.values,
                type: 'scatter',
                mode: 'lines+markers',
                name: '{VITAL}',
                line: { color: '#XXXXXX', width: 2 },
                marker: { size: 5, color: '#XXXXXX' },
                yaxis: 'yN',  // yN = nuevo eje
                hovertemplate: '{VITAL}: %{y:.1f}<br>Tiempo: %{x} s<extra></extra>'
            });
            
            has{VITAL} = true;
            const {vital_short}Stats = {vital_short}.stats;
            statsHtml += `<div class="stat-item" style="border-left-color: #XXXXXX;">
                <b>{VITAL} Mín:</b> <span>${formatStat({vital_short}Stats.min)}</span></div>`;
            statsHtml += `<div class="stat-item" style="border-left-color: #XXXXXX;">
                <b>{VITAL} Máx:</b> <span>${formatStat({vital_short}Stats.max)}</span></div>`;
            statsHtml += `<div class="stat-item" style="border-left-color: #XXXXXX;">
                <b>{VITAL} Prom:</b> <span>${formatStat({vital_short}Stats.mean)}</span></div>`;
        }
    });
```

En la función `renderChart()`, agregar el eje Y:

```javascript
// En el layout de Plotly
if (has{VITAL}) {
    layout.yaxisN = {  // yaxisN = n-ésimo eje
        title: '{VITAL} ({UNIDAD})',
        titlefont: { color: '#XXXXXX' },
        overlaying: 'y',
        side: 'far right',
        position: 0.95  // Ajustar posición si hay múltiples ejes
    };
    
    // Banda de referencia
    layout.shapes.push({
        type: 'rect',
        xref: 'paper',
        yref: 'yN',
        x0: 0, x1: 1,
        y0: MIN_NORMAL,
        y1: MAX_NORMAL,
        fillcolor: 'rgba(R, G, B, 0.1)',
        line: { color: 'rgba(R, G, B, 0.3)', width: 1 },
        name: '{VITAL} Normal'
    });
}
```

**Ejemplo Real (SpO2):**
```javascript
// En loadCase()
fetch(`/api/spo2/case/${caseId}/full`)
    .then(r => r.json())
    .then(spo2Data => {
        if (spo2Data.spo2 && spo2Data.spo2.time) {
            const spo2 = spo2Data.spo2;
            
            traces.push({
                x: spo2.time,
                y: spo2.values,
                type: 'scatter',
                mode: 'lines+markers',
                name: 'SpO2 (%)',
                line: { color: '#00ff00', width: 2 },
                marker: { size: 5, color: '#00ff00' },
                yaxis: 'y4',
                hovertemplate: 'SpO2: %{y:.1f}%<br>Tiempo: %{x} s<extra></extra>'
            });
            
            hasSpO2 = true;
            // ... agregar estadísticas
        }
    });

// En renderChart()
if (hasSpO2) {
    layout.yaxis4 = {
        title: 'SpO2 (%)',
        titlefont: { color: '#00ff00' },
        overlaying: 'y',
        side: 'far right'
    };
    
    layout.shapes.push({
        type: 'rect',
        xref: 'paper',
        yref: 'y4',
        y0: 95, y1: 100,
        fillcolor: 'rgba(0, 255, 0, 0.1)',
        line: { color: 'rgba(0, 255, 0, 0.3)' }
    });
}
```

---

## 🧪 Validación

```bash
# 1. Verificar que el servidor inicia sin errores
uv run python validate_modular.py

# 2. Contar rutas (debe haber una nueva)
curl -s http://localhost:6700/api/cases | jq .

# 3. Testear el nuevo endpoint
curl -s http://localhost:6700/api/{vital_short}/case/2/full | jq .

# 4. Verificar dashboard
curl -s http://localhost:6700/dashboard | grep -i "{VITAL}" | head -1
```

---

## 🔧 Tips Útiles

### Template de Valores Normales (Medicina)

```python
# Vitales Comunes
HR: {'mean': 70, 'sd': 15}        # 55-85 bpm
SBP: {'mean': 120, 'sd': 10}      # 110-130 mmHg
DBP: {'mean': 80, 'sd': 8}        # 72-88 mmHg
MBP: {'mean': 93, 'sd': 7}        # 86-100 mmHg
SpO2: {'mean': 97, 'sd': 2}       # 95-100%
ETCO2: {'mean': 40, 'sd': 5}      # 35-45 mmHg
Temp: {'mean': 37, 'sd': 0.5}     # 36.5-37.5°C
RR: {'mean': 16, 'sd': 4}         # 12-20 resp/min
```

### Paleta de Colores Médica

```python
COLORS = {
    'hr': '#667eea',      # Azul cobalto
    'sbp': '#ff6b6b',     # Rojo sangre
    'dbp': '#4169e1',     # Azul marino
    'etco2': '#ffd700',   # Dorado
    'spo2': '#00ff00',    # Verde lima
    'temp': '#ff8c00',    # Naranja oscuro
    'rr': '#ff1493'       # Rosa profundo
}
```

### Detectar Anomalías Clínicas

```python
def check_anomaly({vital_short}, value):
    if value < MIN_CRITICAL:
        return 'CRÍTICO_BAJO'
    elif value < MIN_NORMAL:
        return 'BAJO'
    elif value > MAX_NORMAL:
        return 'ALTO'
    elif value > MAX_CRITICAL:
        return 'CRÍTICO_ALTO'
    else:
        return 'NORMAL'
```

---

## 📚 Referencias

**Código Completo de Ejemplo (ETCO2):**
- `config.py`: Líneas ~50-70
- `data_loader.py`: Líneas ~100-150
- `api_routes.py`: Líneas ~190-230
- `dashboard.py`: Líneas ~350-380

**Archivos de Documentación:**
- `ETCO2_INTEGRATION.md`: Integración completa
- `Arquitectura_ETCO2.md`: Diagramas y flujos
- `DEVELOPER_GUIDE.md`: Guía general

---

## ✅ Checklist Final

```
[ ] Paso 1: Configuración (config.py)
    [ ] {VITAL}_CONFIGS agregado
    [ ] {VITAL}_SIGNAL_OPTIONS agregado
    [ ] COLORS actualizado

[ ] Paso 2: Data Layer (data_loader.py)
    [ ] get_{vital_short}_cached() implementada
    [ ] Importa config correctamente
    [ ] Logging agregado

[ ] Paso 3: API Endpoint (api_routes.py)
    [ ] @api_bp.route() agregada
    [ ] Validación de case_id
    [ ] Manejo de errores
    [ ] Logging

[ ] Paso 4: Dashboard (dashboard.py)
    [ ] Fetch del nuevo endpoint
    [ ] Trace de Plotly agregado
    [ ] Eje Y nuevo configurado
    [ ] Banda de referencia agregada
    [ ] Estadísticas mostradas

[ ] Validación
    [ ] validate_modular.py ✅
    [ ] Endpoint testeable con curl
    [ ] Dashboard carga sin errores
    [ ] Estadísticas calculadas correctamente
```

---

**Tiempo estimado:** 30-45 minutos por vital nuevo  
**Dificultad:** ⭐⭐ (Intermedio)  
**Experiencia requerida:** Python básico + JavaScript básico
