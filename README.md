# VitalDB Dashboard

Sistema de monitoreo y análisis de datos vitales para procedimientos anestésicos.

## Características

- 📊 Dashboard interactivo con gráficos de Plotly
- 💓 Monitoreo de vitales: HR, presiones arteriales (NIBP, ART, SNUADC, EV1000)
- 🧠 Análisis BIS (Índice Biespectral)
- 🌊 Espectrograma EEG
- 💉 Seguimiento Orchestra/TCI (concentraciones de anestésicos)
- 🏷️ Sistema de anotaciones para marcar eventos importantes
- 📈 Estadísticas en tiempo real
- 💾 Caché optimizado para mejor rendimiento

## Requisitos

- Python 3.8+
- Dependencias listadas en `requirements.txt`

## Instalación

### Opción 1: Instalación con pip

```bash
pip install -r requirements.txt
```

### Opción 2: Instalación con uv (recomendado)

```bash
# Instalar uv si no lo tienes
curl -LsSf https://astral.sh/uv/install.sh | sh

# Instalar dependencias
uv sync
```

## Ejecución

### Desarrollo
```bash
python hr_api_server.py
```

### Producción con Gunicorn
```bash
gunicorn -c gunicorn_config.py hr_api_server:app
```

El servidor se iniciará en `http://localhost:8000`

## Endpoints Principales

- `GET /dashboard` - Dashboard principal
- `GET /annotations` - Gestor de anotaciones
- `GET /api/health` - Health check
- `GET /api/cases` - Lista de casos disponibles
- `GET /api/vitals/case/<id>/full` - Datos vitales completos
- `GET /api/bis/case/<id>` - Datos BIS
- `GET /api/eeg/spectrogram/<id>` - Espectrograma EEG
- `GET /api/orchestra/case/<id>` - Datos Orchestra/TCI

## Configuración

Edita `src/uv_vitaldb/config.py` para ajustar:
- Puerto del servidor
- Colores de gráficos
- Configuración de presiones
- Caché

## Despliegue en VPS

1. Copia el proyecto al servidor
2. Instala dependencias con `uv sync` o `pip install -r requirements.txt`
3. Ejecuta con Gunicorn: `gunicorn -c gunicorn_config.py hr_api_server:app`
4. Configura Nginx como proxy reverso (opcional)
5. Usa systemd para mantener el servicio corriendo

## Sistema de Anotaciones

El sistema permite etiquetar zonas de tiempo en los gráficos:
- Activa el modo de etiquetado en el dashboard
- Arrastra para seleccionar un rango
- Agrega título y descripción
- Gestiona todas las anotaciones en `/annotations`

Las anotaciones se guardan en localStorage del navegador.

## Licencia

Proyecto de uso educativo/investigación.
