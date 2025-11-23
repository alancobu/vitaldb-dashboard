#!/bin/bash

# QUICKSTART - Inicio Rápido del Dashboard HR
# =============================================

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║   🏥 VitalDB HR Dashboard - QUICKSTART                    ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Verificar si uv está instalado
if ! command -v uv &> /dev/null; then
    echo -e "${RED}❌ uv no está instalado${NC}"
    echo "Instala uv con: curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi

echo -e "${GREEN}✓ uv detectado${NC}"
uv --version
echo ""

# Opción de instalación
echo -e "${BLUE}Selecciona cómo quieres ejecutar:${NC}"
echo ""
echo "1) Desarrollo Local (sin Docker) - RECOMENDADO"
echo "2) Docker (docker-compose)"
echo "3) Docker (build manual)"
echo ""
read -p "Selecciona (1-3): " option

case $option in
    1)
        echo ""
        echo -e "${BLUE}🚀 Iniciando Setup Local...${NC}"
        
        # Crear venv si no existe
        if [ ! -d ".venv" ]; then
            echo "📦 Creando virtual environment..."
            uv venv .venv
        fi
        
        # Instalar dependencias
        echo "📥 Instalando dependencias..."
        uv pip install -e .
        uv pip install flask-cors
        
        echo ""
        echo -e "${GREEN}✓ Setup completado!${NC}"
        echo ""
        echo "Próximos pasos:"
        echo "  1. Activar venv:"
        echo -e "     ${YELLOW}source .venv/bin/activate${NC}"
        echo ""
        echo "  2. Ejecutar servidor:"
        echo -e "     ${YELLOW}python hr_api_server.py${NC}"
        echo ""
        echo "  3. Abrir en navegador:"
        echo -e "     ${YELLOW}http://localhost:5000/dashboard${NC}"
        echo ""
        ;;
        
    2)
        echo ""
        echo -e "${BLUE}🐳 Iniciando con Docker Compose...${NC}"
        
        if ! command -v docker &> /dev/null; then
            echo -e "${RED}❌ Docker no está instalado${NC}"
            exit 1
        fi
        
        echo "Construyendo imagen..."
        docker-compose up --build
        
        echo ""
        echo -e "${GREEN}✓ Dashboard disponible en:${NC}"
        echo -e "   ${YELLOW}http://localhost:5000/dashboard${NC}"
        echo ""
        ;;
        
    3)
        echo ""
        echo -e "${BLUE}🐳 Construyendo Docker manualmente...${NC}"
        
        if ! command -v docker &> /dev/null; then
            echo -e "${RED}❌ Docker no está instalado${NC}"
            exit 1
        fi
        
        echo "Construyendo imagen..."
        docker build -t vitaldb-hr-dashboard .
        
        echo ""
        echo -e "${GREEN}✓ Imagen construida!${NC}"
        echo ""
        echo "Para ejecutar:"
        echo -e "  ${YELLOW}docker run -p 5000:5000 vitaldb-hr-dashboard${NC}"
        echo ""
        ;;
        
    *)
        echo -e "${RED}❌ Opción inválida${NC}"
        exit 1
        ;;
esac

echo ""
echo "📚 Documentación: ${YELLOW}README_DASHBOARD.md${NC}"
echo "📊 API Docs: ${YELLOW}curl http://localhost:5000/api/health${NC}"
echo ""
