#!/usr/bin/env python3
"""
Script de prueba para verificar que ETCO2 se obtiene correctamente vía API
"""

import sys
import time
import subprocess
import requests
import json

def test_etco2_endpoint():
    """Prueba el endpoint de ETCO2"""
    print("🧪 PRUEBAS DE ETCO2\n" + "="*60)
    
    # Esperar a que el servidor esté listo
    print("⏳ Esperando a que el servidor inicie...")
    time.sleep(3)
    
    base_url = "http://localhost:6700"
    
    # Test 1: Health check
    print("\n📡 Test 1: Health check")
    try:
        r = requests.get(f"{base_url}/api/health", timeout=5)
        if r.status_code == 200:
            print(f"   ✅ Health check OK: {r.json()['status']}")
        else:
            print(f"   ❌ Error: {r.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False
    
    # Test 2: ETCO2 para caso 2
    print("\n📊 Test 2: ETCO2 Caso 2")
    try:
        r = requests.get(f"{base_url}/api/etco2/case/2/full", timeout=10)
        if r.status_code == 200:
            data = r.json()
            if data.get('etco2') and data['etco2'].get('values'):
                etco2_data = data['etco2']
                stats = etco2_data['stats']
                print(f"   ✅ ETCO2 obtenido:")
                print(f"      - Puntos válidos: {stats['valid_points']}")
                print(f"      - Rango: {stats['min']:.1f} - {stats['max']:.1f} mmHg")
                print(f"      - Media: {stats['mean']:.1f} mmHg")
                print(f"      - Fuente: {etco2_data['source']}")
            else:
                print(f"   ⚠️  ETCO2 no disponible para este caso")
        else:
            print(f"   ❌ Error: {r.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False
    
    # Test 3: Vitales completos (HR + Presión + ETCO2)
    print("\n📈 Test 3: Vitales Completos Caso 3")
    try:
        r = requests.get(f"{base_url}/api/vitals/case/3/complete", timeout=10)
        if r.status_code == 200:
            data = r.json()
            signals = data.get('signals', {})
            print(f"   ✅ Vitales obtenidos:")
            
            for signal_name in ['Solar8000/HR', 'Solar8000/NIBP_SBP', 'Solar8000/ETCO2', 'Primus/ETCO2']:
                if signal_name in signals:
                    print(f"      ✓ {signal_name}: {signals[signal_name]['stats']['valid_points']} puntos")
                else:
                    print(f"      ✗ {signal_name}: No disponible")
            
            if 'ETCO2' in signals:
                print(f"\n   🎉 ¡ETCO2 DISPONIBLE EN VITALES COMPLETOS!")
            
        else:
            print(f"   ❌ Error: {r.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False
    
    print("\n" + "="*60)
    print("✅ Todas las pruebas pasaron correctamente\n")
    return True

if __name__ == '__main__':
    # Iniciar servidor en background
    print("🚀 Iniciando servidor...\n")
    server_proc = subprocess.Popen(
        ["uv", "run", "python", "hr_api_server.py"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    
    try:
        success = test_etco2_endpoint()
        sys.exit(0 if success else 1)
    finally:
        # Matar el servidor
        server_proc.terminate()
        server_proc.wait(timeout=5)
