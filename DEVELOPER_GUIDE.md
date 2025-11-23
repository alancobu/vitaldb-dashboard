# 📚 Guía para Desarrolladores - VitalDB Dashboard

## 🎯 Visión General

El VitalDB Dashboard es una aplicación Flask modular que proporciona:
- 🫀 Visualización de Frecuencia Cardíaca
- 🩸 Integración de Presiones Arteriales
- 📊 API REST para acceso a datos
- 🌐 Dashboard interactivo con Plotly

## 🏗️ Arquitectura

### Estructura Modular

```
src/uv_vitaldb/
├── config.py          # Constantes y configuración
├── data_loader.py     # Capa de datos y caché
├── api_routes.py      # Endpoints (Flask Blueprint)
├── dashboard.py       # UI y dashboard (Flask Blueprint)
├── app.py             # Factory de aplicación
└── client.py          # Cliente VitalDB original
```

### Patrones de Diseño

1. **Factory Pattern** (`app.py`)
   - Crea instancias independientes de la aplicación
   - Facilita testing y escalabilidad

2. **Blueprint Pattern** (`api_routes.py`, `dashboard.py`)
   - Modularización de rutas
   - Fácil de registrar/desregistrar
   - Reutilizable en múltiples aplicaciones

3. **Data Layer Pattern** (`data_loader.py`)
   - Abstracción de la lógica de datos
   - Caching centralizado
   - Independiente de la lógica de negocio

4. **Configuration Management** (`config.py`)
   - Todas las constantes en un lugar
   - Fácil de modificar
   - Sin dependencias circulares

## 🚀 Cómo Empezar

### Instalación

```bash
# Clonar/navegar al proyecto
cd /home/aln-ubuntu/Escritorio/vitalDB

# Usar UV para instalar dependencias
uv sync
```

### Ejecutar la Aplicación

```bash
# Opción 1: Directamente con uv
uv run python hr_api_server.py

# Opción 2: Dentro del entorno virtual UV
uv run bash
python hr_api_server.py

# Opción 3: Con Docker
docker-compose up --build
```

### Validar la Instalación

```bash
# Ejecutar script de validación
uv run python validate_modular.py

# Esperar a ver "🎉 ¡Todas las pruebas pasaron!"
```

## 📚 Módulos Principales

### `config.py`

**Responsabilidad:** Almacenar todas las constantes

```python
# Acceder a constantes
from src.uv_vitaldb.config import PORT, TIME_LIMIT, PRESSURE_CONFIGS

# Modificar constantes (antes de crear la app)
# Simplemente edita config.py
PORT = 8080
TIME_LIMIT = 1000
```

**Constantes disponibles:**
- `PORT`: Puerto del servidor (6700)
- `TIME_LIMIT`: Segundos de datos (700)
- `HR_SIGNAL`: Señal de HR ('Solar8000/HR')
- `COLORS`: Diccionario de colores
- `PRESSURE_CONFIGS`: Rango normal de presiones
- `PRESSURE_SIGNAL_OPTIONS`: Opciones de señal (en orden de preferencia)

---

### `data_loader.py`

**Responsabilidad:** Cargar datos y mantener caché

```python
from src.uv_vitaldb.data_loader import (
    get_signal_cached,      # Cargar cualquier señal
    get_hr_cached,          # Cargar solo HR (deprecated)
    get_cache_info,         # Info del caché
    clear_cache             # Limpiar caché
)

# Cargar datos (usa caché automáticamente)
data = get_signal_cached(
    case_id=2,
    signal_names=['Solar8000/HR', 'Solar8000/NIBP_SBP'],
    time_limit=700
)

# Retorna:
# {
#     'Solar8000/HR': {
#         'time': [0, 1.5, 2.1, ...],
#         'values': [72, 73, 72, ...],
#         'stats': {'min': 60, 'max': 95, 'mean': 72.5, ...}
#     },
#     'Solar8000/NIBP_SBP': {
#         'time': [...],
#         'values': [...],
#         'stats': {...}
#     }
# }

# Obtener info del caché
info = get_cache_info()
print(f"Casos en caché: {info['cached_cases']}")
print(f"Claves: {info['keys']}")

# Limpiar caché (libera memoria)
clear_cache()
```

**Características especiales:**
- ✅ Convierte automáticamente NaN → None (JSON safe)
- ✅ Calcula estadísticas (min, max, mean, std)
- ✅ Cuenta puntos válidos y % de datos faltantes
- ✅ Caché global persistente
- ✅ Thread-safe

---

### `api_routes.py`

**Responsabilidad:** Endpoints REST para acceso a datos

```python
# El Blueprint se registra automáticamente en app.py
# Endpoints disponibles (sin editar):

GET /api/health                              # Health check
GET /api/cases                               # Lista de casos [2, 3, 4, 5]
GET /api/hr/cases/summary                    # Resumen de todos los casos
GET /api/hr/case/<id>/summary                # Resumen de caso específico
GET /api/hr/case/<id>/full                   # Datos HR completos
GET /api/hr/case/<id>/chunked?chunk_size=50  # Datos reducidos
GET /api/vitals/case/<id>/full               # HR + Presiones (auto-detección)
```

**Ejemplo de uso:**

```bash
# Obtener health check
curl http://localhost:6700/api/health

# Obtener vitales completos del caso 2
curl http://localhost:6700/api/vitals/case/2/full

# Obtener datos reducidos con chunk size
curl http://localhost:6700/api/hr/case/2/chunked?chunk_size=20
```

**Características especiales:**
- ✅ Auto-detección de presión (fallback inteligente)
- ✅ Manejo de errores consistente
- ✅ Logging estructurado
- ✅ Respuestas JSON limpias

---

### `dashboard.py`

**Responsabilidad:** Interfaz web interactiva

```python
# El Blueprint se registra automáticamente en app.py
# Rutas disponibles:

GET /dashboard              # Dashboard principal
GET /                      # Redirige a /dashboard
```

**Características:**
- ✅ Selector de casos
- ✅ Gráficas interactivas Plotly
- ✅ Visualización médica de presiones
- ✅ Bandas de referencia (±1 SD)
- ✅ Estadísticas en panel lateral
- ✅ Auto-detección de presiones disponibles
- ✅ Responsive design

**Personalizar el dashboard:**

1. Editar `PRESSURE_CONFIGS` en `config.py` para cambiar rangos normales
2. Editar `COLORS` en `config.py` para cambiar paleta de colores
3. Editar la función `get_dashboard_html()` en `dashboard.py` para cambiar HTML/CSS/JS

---

### `app.py`

**Responsabilidad:** Factory de aplicación Flask

```python
from src.uv_vitaldb.app import create_app

# Crear aplicación por defecto
app = create_app()

# O con configuración personalizada
config = {
    'DEBUG': False,
    'JSON_SORT_KEYS': False,
}
app = create_app(config)

# Los blueprints se registran automáticamente
```

**Lo que hace automáticamente:**
- ✅ Crea instancia Flask
- ✅ Configura CORS
- ✅ Registra blueprints (api_bp, dashboard_bp)
- ✅ Configura handlers de errores
- ✅ Configura logging

---

## 🔧 Cómo Agregar Nuevas Funcionalidades

### Agregar un Nuevo Endpoint

1. **Editar `api_routes.py`:**

```python
@api_bp.route('/api/custom/<int:case_id>', methods=['GET'])
def get_custom_data(case_id):
    """Descripción del endpoint"""
    try:
        data = get_signal_cached(
            case_id=case_id,
            signal_names=['Solar8000/HR'],
            time_limit=TIME_LIMIT
        )
        
        return jsonify({
            'status': 'success',
            'data': data
        })
    except Exception as e:
        logger.error(f"Error: {e}")
        return jsonify({'error': str(e)}), 500
```

2. **Testear:**

```bash
curl http://localhost:6700/api/custom/2
```

### Agregar una Nueva Señal

1. **Editar `config.py`:**

```python
# Agregar a PRESSURE_SIGNAL_OPTIONS
PRESSURE_SIGNAL_OPTIONS = [
    # ... opciones existentes ...
    {
        'sbp': 'NuevoSensor/SBP',
        'dbp': 'NuevoSensor/DBP',
        'mbp': 'NuevoSensor/MBP'
    }
]
```

2. **Agregar a PRESSURE_CONFIGS:**

```python
PRESSURE_CONFIGS = {
    # ... existentes ...
    'custom': {'mean': 100, 'sd': 10},  # Nueva presión
}
```

3. **Los endpoints usan auto-detección**, ¡así que funcionará automáticamente!

### Modificar la Apariencia del Dashboard

1. **Editar `dashboard.py`** en la función `get_dashboard_html()`
2. **Cambiar CSS:** Dentro de `<style>...</style>`
3. **Cambiar JavaScript:** Dentro de `<script>...</script>`
4. **Recargar http://localhost:6700/dashboard**

## 🧪 Testing

### Validación de Arquitectura

```bash
uv run python validate_modular.py
```

### Testing Manual

```bash
# Test 1: Health check
curl http://localhost:6700/api/health | jq

# Test 2: Lista de casos
curl http://localhost:6700/api/cases | jq

# Test 3: Vitales completos
curl http://localhost:6700/api/vitals/case/2/full | jq

# Test 4: Dashboard HTML
curl http://localhost:6700/dashboard | head -20
```

### Testing con Pytest (futuro)

```bash
# (Una vez que se agruen tests)
uv run pytest tests/
uv run pytest tests/ --cov
```

## 🐛 Debugging

### Verificar Imports

```bash
uv run python -c "from src.uv_vitaldb import create_app; print('OK')"
```

### Ver Rutas Registradas

```python
from src.uv_vitaldb import create_app
app = create_app()

for rule in app.url_map.iter_rules():
    print(f"{rule.rule} -> {rule.endpoint}")
```

### Habilitar Logs Detallados

En `hr_api_server.py`:

```python
logging.basicConfig(
    level=logging.DEBUG,  # Cambiar a DEBUG
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

## 📦 Dependencias

```
flask>=3.1.0           # Framework web
flask-cors>=4.0.0      # CORS support
plotly>=6.5.0          # Gráficas interactivas
pandas>=2.0.0          # Análisis de datos
numpy>=1.24.0          # Cálculos numéricos
vitaldb>=0.1.0         # API VitalDB
```

## 🚢 Deployment

### Docker

```bash
# Construir imagen
docker build -t vitaldb-dashboard .

# Ejecutar contenedor
docker run -p 6700:6700 vitaldb-dashboard

# O con docker-compose
docker-compose up --build
```

### Producción

1. Cambiar `debug=False` en `hr_api_server.py`
2. Usar WSGI server (Gunicorn, uWSGI)
3. Agregar reverse proxy (Nginx)
4. Configurar HTTPS
5. Monitoreo y logging centralizado

```bash
gunicorn -w 4 -b 0.0.0.0:6700 hr_api_server:app
```

## 📞 Soporte

### Problemas Comunes

**Puerto 6700 en uso:**
```bash
lsof -i :6700  # Ver qué está usando el puerto
kill -9 <PID>   # Matar el proceso
```

**Caché lleno:**
```python
from src.uv_vitaldb.data_loader import clear_cache
clear_cache()
```

**Módulo no encontrado:**
```bash
# Asegúrate de estar en el directorio correcto
cd /home/aln-ubuntu/Escritorio/vitalDB
uv run python ...
```

## 📖 Referencias

- [Flask Documentation](https://flask.palletsprojects.com/)
- [VitalDB](https://vitaldb.net/)
- [Plotly Python](https://plotly.com/python/)
- [UV Package Manager](https://docs.astral.sh/uv/)

---

**Última actualización:** 2025-11-23  
**Versión:** 1.0.0
