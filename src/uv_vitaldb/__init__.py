"""
UV VitalDB Package
==================
Paquete modular para el servidor de VitalDB con datos de Frecuencia Cardíaca y Presiones.

Módulos principales:
- config: Configuración centralizada
- data_loader: Carga y caché de datos
- api_routes: Endpoints de la API (Blueprint)
- dashboard: Interfaz HTML y rutas (Blueprint)
- app: Factory para crear la aplicación Flask
- client: Cliente original para VitalDB
"""

__version__ = "1.0.0"

# Importar desde cliente original
from .client import fetch_case

# Importar desde nuevos módulos modulares
try:
    from .app import create_app
    from .data_loader import (
        get_signal_cached,
        get_hr_cached,
        get_cache_info,
        clear_cache,
        get_etco2_cached,
        get_vitals_complete
    )
    from .config import (
        PORT,
        TIME_LIMIT,
        HR_SIGNAL,
        COLORS,
        PRESSURE_CONFIGS,
        PRESSURE_SIGNAL_OPTIONS,
        ETCO2_CONFIGS,
        ETCO2_SIGNAL_OPTIONS
    )
    MODULAR_API_AVAILABLE = True
except ImportError:
    MODULAR_API_AVAILABLE = False

__all__ = [
    "fetch_case",
    "create_app",
    "get_signal_cached",
    "get_hr_cached",
    "get_cache_info",
    "clear_cache",
    "get_etco2_cached",
    "get_vitals_complete",
    "PORT",
    "TIME_LIMIT",
    "HR_SIGNAL",
    "COLORS",
    "PRESSURE_CONFIGS",
    "PRESSURE_SIGNAL_OPTIONS",
    "ETCO2_CONFIGS",
    "ETCO2_SIGNAL_OPTIONS"
]
