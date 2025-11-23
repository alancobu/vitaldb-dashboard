# 🏥 VitalDB HR Dashboard

Dashboard interactivo para visualizar datos de Frecuencia Cardíaca (HR) de VitalDB con API REST optimizada.

## 🎯 Características

- ✅ API REST con caché en memoria
- ✅ Dashboard HTML interactivo con Plotly
- ✅ Soporte para múltiples casos
- ✅ Datos reducidos (chunked) para gráficas optimizadas
- ✅ Docker-ready con uv venv
- ✅ CORS habilitado para frontend externo
- ✅ Health checks y logging

## 📋 Requisitos

- Python 3.8+
- uv (gestor de paquetes moderno)
- Docker y Docker Compose (opcional)

## 🚀 Instalación

### Opción 1: Desarrollo Local con uv

```bash
# Clonar o navegar al directorio
cd vitalDB

# Ejecutar setup
chmod +x setup.sh
./setup.sh

# Activar venv
source .venv/bin/activate

# Ejecutar servidor
python hr_api_server.py

# Acceder a http://localhost:6700/dashboard
```

### Opción 2: Docker

```bash
# Construir y ejecutar con Docker Compose
docker-compose up --build

# O construir manualmente
docker build -t vitaldb-hr-dashboard .
docker run -p 6700:5000 vitaldb-hr-dashboard
```

## 📊 Uso

### Dashboard Web

Abrir en el navegador:
```
http://localhost:6700/dashboard?case=2
```

Parámetros disponibles:
- `case`: ID del caso (2, 3, 4, 5, etc.)

### API REST

#### Health Check
```bash
curl http://localhost:6700/api/health
```

#### Listar Casos Disponibles
```bash
curl http://localhost:6700/api/cases
```

#### Resumen de Todos los Casos
```bash
curl http://localhost:6700/api/hr/cases/summary
```

#### Estadísticas de un Caso
```bash
curl http://localhost:6700/api/hr/case/2/summary
```

Respuesta:
```json
{
  "case_id": 2,
  "statistics": {
    "min": 54.0,
    "max": 90.0,
    "mean": 70.62,
    "std": 8.71,
    "valid_points": 348,
    "total_points": 700,
    "missing_percentage": 50.29
  }
}
```

#### Datos Completos
```bash
curl http://localhost:6700/api/hr/case/2/full
```

#### Datos Reducidos (Optimizado)
```bash
curl "http://localhost:6700/api/hr/case/2/chunked?chunk_size=50"
```

## 📁 Estructura del Proyecto

```
vitalDB/
├── hr_api_server.py          # Servidor Flask
├── pyproject.toml            # Configuración de uv
├── Dockerfile                # Para Docker
├── docker-compose.yml        # Docker Compose
├── setup.sh                  # Script de setup
├── .dockerignore             # Archivos ignorados en Docker
├── notebooks/
│   └── api.ipynb            # Jupyter notebook
├── src/
│   └── uv_vitaldb/
│       └── client.py        # Cliente VitalDB
└── tests/
    └── test_client.py       # Tests
```

## 🔧 Configuración

### Variables de Entorno

```bash
FLASK_ENV=development|production  # Modo de Flask
FLASK_DEBUG=0|1                   # Activar debug
PORT=5000                         # Puerto del servidor
```

### Casos Disponibles

Editar en `hr_api_server.py`:
```python
available_cases = [2, 3, 4, 5]  # Ajustar según tus casos
```

## 📊 Endpoints API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/cases` | Lista de casos |
| GET | `/api/hr/cases/summary` | Resumen de todos los casos |
| GET | `/api/hr/case/<id>/summary` | Estadísticas de un caso |
| GET | `/api/hr/case/<id>/full` | Datos completos |
| GET | `/api/hr/case/<id>/chunked` | Datos reducidos |
| GET | `/dashboard` | Dashboard HTML |

## 🎨 Dashboard Features

- **Gráfica Completa**: Todos los datos del caso
- **Estadísticas**: Min, Max, Media, Desv. Estándar
- **Gráfica Optimizada**: Datos reducidos para mejor performance
- **Selector de Casos**: Cambiar entre casos en tiempo real
- **Responsive**: Funciona en desktop y mobile

## 🐳 Docker

### Build Manual
```bash
docker build -t vitaldb-hr-dashboard .
```

### Run Manual
```bash
docker run -p 5000:5000 vitaldb-hr-dashboard
```

### Con Docker Compose
```bash
docker-compose up --build
docker-compose down
```

## 📈 Optimizaciones

1. **Caché en Memoria**: Los datos se cargan una sola vez
2. **Chunked Data**: Endpoint `/chunked` reduce puntos de datos
3. **CORS Habilitado**: Facilita integración con frontend
4. **Health Checks**: Monitoreo automático en Docker

## 🧪 Testing

```bash
# Con pytest
pytest tests/

# Con cobertura
pytest --cov=. tests/
```

## 📝 Ejemplo de Integración Frontend

```javascript
// Cargar datos desde JavaScript
fetch('/api/hr/case/2/full')
  .then(r => r.json())
  .then(data => {
    console.log(data.data.time);
    console.log(data.data.heart_rate);
  });
```

## 🚨 Troubleshooting

### Puerto 5000 en uso
```bash
lsof -i :5000
kill -9 <PID>
```

### Error de dependencias
```bash
uv pip install -e .
uv pip install flask-cors
```

### Docker no funciona
```bash
docker-compose down -v
docker system prune -a
docker-compose up --build
```

## 📚 Documentación

- [VitalDB](https://github.com/vitaldb/python)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Plotly Documentation](https://plotly.com/python/)
- [uv Package Manager](https://github.com/astral-sh/uv)

## 📄 Licencia

MIT License

## 👨‍💻 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📞 Soporte

Para reportar bugs o solicitar features, abre un issue en el repositorio.
