#!/bin/bash
# setup.sh - Setup del proyecto con uv

set -e

echo "🚀 Configurando proyecto vitalDB HR Dashboard..."
echo ""

# Crear venv si no existe
if [ ! -d ".venv" ]; then
    echo "📦 Creando virtual environment con uv..."
    uv venv .venv
fi

# Activar venv
echo "✓ Virtual environment creado/encontrado"
echo ""

# Instalar dependencias
echo "📥 Instalando dependencias..."
uv pip install -e .
uv pip install flask-cors

echo ""
echo "✅ Setup completado!"
echo ""
echo "📋 Próximos pasos:"
echo "   1. Activar el venv:"
echo "      source .venv/bin/activate"
echo ""
echo "   2. Para desarrollo local:"
echo "      python hr_api_server.py"
echo ""
echo "   3. Para Docker:"
echo "      docker-compose up --build"
echo ""
echo "   4. Acceder al dashboard:"
echo "      http://localhost:5000/dashboard?case=2"
