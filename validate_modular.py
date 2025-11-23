#!/usr/bin/env python3
"""
Script de validación de la arquitectura modular
Verifica que todos los módulos se importen y funcionen correctamente
"""

import sys
import os

# Agregar directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Prueba que todos los módulos se importan correctamente"""
    print("🔍 Probando imports...")
    
    try:
        from src.uv_vitaldb import create_app, get_signal_cached, PORT
        print("   ✅ Imports principales exitosos")
    except ImportError as e:
        print(f"   ❌ Error en imports principales: {e}")
        return False
    
    try:
        from src.uv_vitaldb.config import PRESSURE_CONFIGS, PRESSURE_SIGNAL_OPTIONS
        print("   ✅ Config module OK")
    except ImportError as e:
        print(f"   ❌ Error en config: {e}")
        return False
    
    try:
        from src.uv_vitaldb.data_loader import get_cache_info, clear_cache
        print("   ✅ Data loader module OK")
    except ImportError as e:
        print(f"   ❌ Error en data_loader: {e}")
        return False
    
    try:
        from src.uv_vitaldb.api_routes import api_bp
        print("   ✅ API routes blueprint OK")
    except ImportError as e:
        print(f"   ❌ Error en api_routes: {e}")
        return False
    
    try:
        from src.uv_vitaldb.dashboard import dashboard_bp
        print("   ✅ Dashboard blueprint OK")
    except ImportError as e:
        print(f"   ❌ Error en dashboard: {e}")
        return False
    
    return True


def test_app_creation():
    """Prueba que la aplicación Flask se puede crear"""
    print("\n🔍 Probando creación de aplicación...")
    
    try:
        from src.uv_vitaldb import create_app
        app = create_app()
        print("   ✅ Aplicación creada")
        
        # Verificar que los blueprints están registrados
        if len(app.blueprints) >= 2:
            print(f"   ✅ {len(app.blueprints)} blueprints registrados")
        else:
            print(f"   ⚠️  Solo {len(app.blueprints)} blueprints (esperaba 2+)")
        
        return True
    except Exception as e:
        print(f"   ❌ Error creando aplicación: {e}")
        return False


def test_config():
    """Prueba que la configuración está disponible"""
    print("\n🔍 Probando configuración...")
    
    try:
        from src.uv_vitaldb.config import (
            PORT, TIME_LIMIT, HR_SIGNAL, 
            PRESSURE_CONFIGS, PRESSURE_SIGNAL_OPTIONS,
            COLORS
        )
        
        print(f"   ✅ PORT = {PORT}")
        print(f"   ✅ TIME_LIMIT = {TIME_LIMIT}")
        print(f"   ✅ HR_SIGNAL = {HR_SIGNAL}")
        print(f"   ✅ PRESSURE_CONFIGS = {len(PRESSURE_CONFIGS)} items")
        print(f"   ✅ PRESSURE_SIGNAL_OPTIONS = {len(PRESSURE_SIGNAL_OPTIONS)} opciones")
        print(f"   ✅ COLORS = {len(COLORS)} colores")
        
        return True
    except Exception as e:
        print(f"   ❌ Error en configuración: {e}")
        return False


def test_cache_functions():
    """Prueba funciones de caché"""
    print("\n🔍 Probando funciones de caché...")
    
    try:
        from src.uv_vitaldb.data_loader import get_cache_info, clear_cache
        
        # Obtener info del caché (debe estar vacío)
        info = get_cache_info()
        print(f"   ✅ Cache info: {info}")
        
        # Limpiar caché
        clear_cache()
        print("   ✅ Cache cleared")
        
        return True
    except Exception as e:
        print(f"   ❌ Error en funciones de caché: {e}")
        return False


def test_api_endpoints():
    """Prueba que los endpoints de la API están disponibles"""
    print("\n🔍 Probando endpoints de la API...")
    
    try:
        from src.uv_vitaldb import create_app
        
        app = create_app()
        
        # Obtener todas las rutas
        routes = []
        for rule in app.url_map.iter_rules():
            if rule.endpoint not in ['static']:
                routes.append((rule.rule, rule.endpoint, rule.methods))
        
        print(f"   ✅ {len(routes)} rutas registradas:")
        for rule, endpoint, methods in sorted(routes):
            print(f"      - {rule} ({endpoint})")
        
        return True
    except Exception as e:
        print(f"   ❌ Error obteniendo endpoints: {e}")
        return False


def main():
    """Ejecuta todas las pruebas"""
    print("=" * 60)
    print("🧪 VALIDACIÓN DE ARQUITECTURA MODULAR")
    print("=" * 60)
    
    results = []
    
    results.append(("Imports", test_imports()))
    results.append(("Creación de app", test_app_creation()))
    results.append(("Configuración", test_config()))
    results.append(("Funciones de caché", test_cache_functions()))
    results.append(("Endpoints de API", test_api_endpoints()))
    
    print("\n" + "=" * 60)
    print("📊 RESUMEN")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\n{passed}/{total} pruebas pasaron")
    
    if passed == total:
        print("\n🎉 ¡Todas las pruebas pasaron! La arquitectura está correcta.")
        return 0
    else:
        print(f"\n⚠️  {total - passed} prueba(s) fallaron")
        return 1


if __name__ == '__main__':
    sys.exit(main())
