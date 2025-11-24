#!/usr/bin/env python3
"""
HR Dashboard API Server
=======================
Servidor Flask optimizado para servir datos de Frecuencia Cardíaca con caché.

Módulos utilizados:
- config.py: Configuración centralizada
- data_loader.py: Carga y caché de datos
- api_routes.py: Endpoints de la API
- dashboard.py: Interfaz HTML

Uso:
    python hr_api_server.py           # Desarrollo local
    docker-compose up --build         # Con Docker
    
Endpoints:
    GET  /api/health                           - Health check
    GET  /api/cases                            - Lista de casos
    GET  /api/hr/cases/summary                 - Resumen de todos los casos
    GET  /api/hr/case/<id>/summary             - Resumen de un caso
    GET  /api/hr/case/<id>/full                - Datos completos
    GET  /api/hr/case/<id>/chunked?chunk_size  - Datos reducidos
    GET  /api/vitals/case/<id>/full            - HR + Presiones
    GET  /dashboard                            - Dashboard HTML
"""

import logging
import sys
import os

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.uv_vitaldb.app import create_app
from src.uv_vitaldb.config import PORT

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Crear aplicación usando la factory
app = create_app()


if __name__ == '__main__':
    logger.info(f"🚀 Iniciando servidor en puerto {PORT}")
    logger.info(f"   📊 Dashboard: http://localhost:{PORT}/dashboard")
    logger.info(f"   📡 API Health: http://localhost:{PORT}/api/health")

    # Ejecutar en modo producción
    app.run(
        host='0.0.0.0',
        port=PORT,
        debug=False,  # Desactivar modo debug
        use_reloader=False  # Desactivar recargador automático
    )
