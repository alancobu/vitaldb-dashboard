# 🫁 Integración de ETCO2 (CO₂ Exhalado)

## 📋 Resumen de Cambios

Se ha integrado exitosamente la funcionalidad de **ETCO2 (Dióxido de Carbono Exhalado)** a la arquitectura modular.

**Cambios realizados:**
- ✅ **config.py**: Agregado `ETCO2_CONFIGS` y `ETCO2_SIGNAL_OPTIONS`
- ✅ **data_loader.py**: Agregada función `get_etco2_cached()` y `get_vitals_complete()`
- ✅ **api_routes.py**: Agregados 2 nuevos endpoints para ETCO2
- ✅ **dashboard.py**: Agregada visualización de ETCO2 en tiempo real
- ✅ **__init__.py**: Exportadas nuevas funciones

---

## 🔧 Cambios Detallados

### 1. **config.py** - Configuración de ETCO2

```python
# Rango normal de ETCO2
ETCO2_CONFIGS = {
    'etco2': {'mean': 40, 'sd': 5}  # Normal: 35-45 mmHg
}

# Opciones de señal (en orden de preferencia)
ETCO2_SIGNAL_OPTIONS = [
    {'signals': ['Solar8000/ETCO2'], 'etco2': 'Solar8000/ETCO2'},
    {'signals': ['Primus/ETCO2'], 'etco2': 'Primus/ETCO2'}
]

# Color para visualización
COLORS = {
    # ... colores existentes ...
    'etco2': '#ffd700',  # Dorado
    'etco2_ref': 'rgba(255, 215, 0, 0.1)'  # Dorado transparente
}
```

**Valores de Referencia Clínicos:**
- **Rango Normal**: 35-45 mmHg
- **Hipercarbia** (elevado): > 45 mmHg
- **Hipocarbia** (bajo): < 35 mmHg

---

### 2. **data_loader.py** - Carga de ETCO2

#### Función `get_etco2_cached()`

```python
def get_etco2_cached(case_id: int, time_limit: int = 700) -> Optional[Dict]:
    """
    Obtiene datos de ETCO2 con detección automática de fuente.
    
    Intenta:
    1. Solar8000/ETCO2
    2. Primus/ETCO2
    
    Returns: Dict con datos si disponible, None si no
    """
```

**Características:**
- ✅ Intenta múltiples fuentes automáticamente
- ✅ Retorna `None` si ETCO2 no está disponible
- ✅ Mantiene compatibilidad con casos que no tienen ETCO2

#### Función `get_vitals_complete()`

```python
def get_vitals_complete(case_id: int, time_limit: int = 700) -> Dict:
    """
    Obtiene TODOS los vitales disponibles en un caso:
    - HR (Frecuencia Cardíaca)
    - Presiones (con detección inteligente)
    - ETCO2 (si disponible)
    """
```

**Retorna:**
```json
{
    "case_id": 2,
    "time_limit": 700,
    "signals": {
        "Solar8000/HR": {...},
        "Solar8000/NIBP_SBP": {...},
        "Solar8000/NIBP_DBP": {...},
        "Solar8000/NIBP_MBP": {...},
        "ETCO2": {
            "time": [...],
            "values": [...],
            "stats": {...},
            "source": "Solar8000/ETCO2"
        }
    },
    "etco2_source": "Solar8000/ETCO2"
}
```

---

### 3. **api_routes.py** - Nuevos Endpoints

#### Endpoint 1: Obtener Solo ETCO2

```
GET /api/etco2/case/<id>/full
```

**Ejemplo:**
```bash
curl http://localhost:6700/api/etco2/case/2/full
```

**Respuesta:**
```json
{
    "case_id": 2,
    "etco2": {
        "time": [0, 5, 10, ...],
        "values": [40, 41, 39, ...],
        "stats": {
            "min": 35.0,
            "max": 45.0,
            "mean": 40.2,
            "std": 2.5,
            "valid_points": 85,
            "total_points": 700,
            "missing_percentage": 87.9
        },
        "source": "Solar8000/ETCO2"
    }
}
```

#### Endpoint 2: Obtener Todos los Vitales (HR + Presiones + ETCO2)

```
GET /api/vitals/case/<id>/complete
```

**Ejemplo:**
```bash
curl http://localhost:6700/api/vitals/case/2/complete
```

**Respuesta:**
```json
{
    "case_id": 2,
    "data": {
        "case_id": 2,
        "time_limit": 700,
        "signals": {
            "Solar8000/HR": {...},
            "Solar8000/NIBP_SBP": {...},
            "ETCO2": {...}
        },
        "etco2_source": "Solar8000/ETCO2"
    }
}
```

---

### 4. **dashboard.py** - Visualización de ETCO2

#### Nueva Gráfica con 3 Ejes Y

```
┌─────────────────────────────────────────────────────────────┐
│  Caso 2 - Vitales (HR, Presiones, ETCO2)                    │
│                                                              │
│  HR (bpm) ← Y1  │  Gráfica  │  Y2 → Presión (mmHg)          │
│                 │           │  Y3 → ETCO2 (mmHg)            │
│                 │           │                               │
│  Eje 3 muy a la derecha para no sobrecargar                 │
└─────────────────────────────────────────────────────────────┘
```

#### Características del Dashboard

**Trace de ETCO2:**
- ✅ Línea + Marcadores (mode: 'lines+markers')
- ✅ Color: Dorado (#ffd700)
- ✅ Marcadores de 5px para visualizar mediciones
- ✅ Hover info con valores exactos

**Banda de Referencia:**
- ✅ Área 35-45 mmHg (rango normal)
- ✅ Color: Dorado transparente (10% opacity)
- ✅ Línea punteada para distinguir

**Panel de Estadísticas:**
- ✅ ETCO2 Mín
- ✅ ETCO2 Máx
- ✅ ETCO2 Promedio
- ✅ Etiquetas con color dorado para identificación

#### JavaScript Modificado

```javascript
// 1. Fetch paralelo de ETCO2 (si existe)
fetch(`/api/etco2/case/${caseId}/full`)
    .then(r => r.json())
    .then(etco2Data => {
        // Agregar trace de ETCO2
        // Renderizar chart con el tercer eje
    });

// 2. Tercer eje Y para ETCO2
layout.yaxis3 = {
    title: 'ETCO2 (mmHg)',
    titlefont: { color: '#ffd700' },
    overlaying: 'y',
    side: 'far right',
    position: 0.95
};

// 3. Banda de referencia ETCO2
layout.shapes.push({
    type: 'rect',
    yref: 'y3',
    y0: 35, y1: 45,
    fillcolor: 'rgba(255, 215, 0, 0.1)'
});
```

---

## 📊 Flujo de Datos con ETCO2

```
Usuario abre dashboard
  ↓
fetch('/api/vitals/case/2/full')  ← HR + Presiones
  ↓
JavaScript renderiza HR + Presiones
  ↓
fetch('/api/etco2/case/2/full')  ← ETCO2 en paralelo
  ↓
Si ETCO2 disponible:
  ├─ Agregar trace de ETCO2
  ├─ Agregar tercer eje Y (y3)
  ├─ Agregar banda de referencia
  └─ Actualizar estadísticas
  ↓
Plotly renderiza gráfica completa con todos los datos
```

---

## 🔌 Cómo Usar desde Código

### Obtener Solo ETCO2

```python
from src.uv_vitaldb import get_etco2_cached

# Obtener ETCO2
etco2_data = get_etco2_cached(case_id=2)

if etco2_data:
    print(f"Fuente: {etco2_data['source']}")
    print(f"Valores: {etco2_data['values']}")
    print(f"Promedio: {etco2_data['stats']['mean']} mmHg")
else:
    print("ETCO2 no disponible")
```

### Obtener Todos los Vitales

```python
from src.uv_vitaldb import get_vitals_complete

# Obtener vitales completos
vitals = get_vitals_complete(case_id=2)

# Acceder a diferentes señales
hr = vitals['signals']['Solar8000/HR']
sbp = vitals['signals']['Solar8000/NIBP_SBP']
etco2 = vitals['signals'].get('ETCO2')

if etco2:
    print(f"ETCO2 desde: {vitals['etco2_source']}")
```

---

## 🔍 Casos de Uso Clínicos

### 1. **Hipoventilación Detectada**
```
ETCO2 < 35 mmHg → Ventilación inadecuada
- Bajo aporte de CO2
- Requiere aumento de tidal volume
```

### 2. **Hipercarbia Detectada**
```
ETCO2 > 45 mmHg → Sobreventilación o hipometabolismo
- Acceso de vía aérea comprometida
- Requiere ajustes respiratorios
```

### 3. **Monitoreo de Anestesia**
```
ETCO2 durante intervención quirúrgica
- Confirmación de intubación correcta
- Monitoreo de perfusión
- Detección de embolia
```

---

## 🔧 Agregar Nuevas Fuentes de ETCO2

Para agregar una nueva fuente de ETCO2, solo edita `config.py`:

```python
ETCO2_SIGNAL_OPTIONS = [
    {'signals': ['Solar8000/ETCO2'], 'etco2': 'Solar8000/ETCO2'},
    {'signals': ['Primus/ETCO2'], 'etco2': 'Primus/ETCO2'},
    {'signals': ['NuevoEquipo/ETCO2'], 'etco2': 'NuevoEquipo/ETCO2'},  # ← Nueva línea
]
```

¡La detección automática funcionará sin cambiar otro código!

---

## ✅ Testing

### Validar Nuevos Endpoints

```bash
# Ejecutar validador
cd /home/aln-ubuntu/Escritorio/vitalDB
uv run python validate_modular.py

# Resultado esperado:
# ✅ 11 rutas registradas (ahora son 11 en lugar de 7)
# ✅ /api/etco2/case/<int:case_id>/full
# ✅ /api/vitals/case/<int:case_id>/complete
```

### Testing Manual

```bash
# Test 1: Obtener ETCO2
curl -s http://localhost:6700/api/etco2/case/2/full | jq .

# Test 2: Obtener vitales completos
curl -s http://localhost:6700/api/vitals/case/2/complete | jq .

# Test 3: Acceder al dashboard
curl -s http://localhost:6700/dashboard | grep -c "ETCO2"
```

---

## 📈 Próximas Mejoras

1. **Análisis de Capnografía**
   - Forma de onda de CO2
   - Detección de malposición de tubo

2. **Alarmas Clínicas**
   - Alerta si ETCO2 < 35 o > 45
   - Sonido de alarma

3. **Histórico de ETCO2**
   - Gráfica de tendencias
   - Exportación a CSV

4. **Integración con PR (Presión Parcial de CO2)**
   - Comparación arterial vs exhalado
   - Cálculo de A-a gradient

---

## 📝 Referencias

- **Capnografía**: https://en.wikipedia.org/wiki/Capnography
- **Rango Normal ETCO2**: 35-45 mmHg (en adultos ventilados)
- **Valores Críticos**: < 20 mmHg (peligro) | > 60 mmHg (peligro)

---

**Estado:** ✅ Implementado y testeado  
**Fecha:** 2025-11-23  
**Versión:** 1.1.0 (con ETCO2)
