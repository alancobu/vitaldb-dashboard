#!/bin/bash
# Script de inicio para producción

echo "🚀 Iniciando VitalDB Dashboard en modo producción..."

# Verificar que las dependencias estén instaladas
if [ ! -d ".venv" ]; then
    echo "📦 Creando entorno virtual..."
    python3 -m venv .venv
fi

# Activar entorno virtual
source .venv/bin/activate

# Instalar/actualizar dependencias
echo "📦 Instalando dependencias..."
pip install -r requirements.txt

# Crear directorios necesarios
mkdir -p data logs

# Iniciar servidor con Gunicorn
echo "✅ Iniciando servidor..."
gunicorn -c gunicorn_config.py hr_api_server:app
