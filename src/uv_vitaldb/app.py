"""
Fábrica de aplicación Flask
Centraliza la creación y configuración de la aplicación
"""

from flask import Flask
from flask_cors import CORS
import logging
from .config import PORT
from .api_routes import api_bp
from .dashboard import dashboard_bp
from .annotations import annotations_bp

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_app(config=None):
    """
    Factory para crear y configurar la aplicación Flask
    
    Args:
        config: Diccionario opcional con configuración personalizada
    
    Returns:
        Flask app instance
    """
    app = Flask(__name__)
    
    # Aplicar configuración
    if config:
        app.config.update(config)
    
    # Habilitar CORS
    CORS(app)
    
    # Registrar blueprints
    app.register_blueprint(api_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(annotations_bp)
    
    # Handler para errores
    @app.errorhandler(404)
    def not_found(error):
        return {'error': 'No encontrado'}, 404
    
    @app.errorhandler(500)
    def server_error(error):
        logger.error(f"Error del servidor: {error}")
        return {'error': 'Error interno del servidor'}, 500
    
    logger.info(f"Aplicación creada exitosamente")
    
    return app
