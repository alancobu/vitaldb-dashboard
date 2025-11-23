#!/usr/bin/env python3
"""
Script de debug para verificar qué señales están disponibles en VitalDB
Usa la librería vitaldb directamente sin credenciales
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def check_available_signals():
    """Verifica qué señales hay disponibles en cada caso"""
    try:
        import vitaldb as vd
        import pandas as pd
        
        print("=" * 70)
        print("🔍 VERIFICANDO SEÑALES DISPONIBLES EN VITALDB")
        print("=" * 70)
        
        cases = [2, 3, 4, 5]
        
        for case_id in cases:
            print(f"\n{'='*70}")
            print(f"📋 CASO {case_id}")
            print(f"{'='*70}")
            
            try:
                # Obtener lista de señales disponibles usando vitaldb
                tracks_df = vd.get_track_names([case_id])
                
                if tracks_df.empty:
                    print(f"   ❌ No hay datos para caso {case_id}")
                    continue
                
                available_tracks = tracks_df.iloc[0]['tnames']
                print(f"\n   ✅ Total de señales disponibles: {len(available_tracks)}\n")
                
                # Categorizar señales
                categories = {
                    '❤️  HR': ['HR'],
                    '🩸 Presión Arterial': ['SBP', 'DBP', 'ART', 'NIBP', 'MBP', 'MAP'],
                    '🫁 ETCO2 (CO2 Exhalado)': ['ETCO2', 'EtCO2'],
                    '🌡️  Temperatura': ['TEMP', 'Temp'],
                    '📊 SpO2 (Saturación)': ['SPO2', 'O2SAT', 'SaO2'],
                    '💨 Respiración': ['RR', 'RESP'],
                    '🔊 Sonidos': ['SOUND'],
                    '⚡ ECG': ['ECG', 'EKG']
                }
                
                found_categories = {}
                
                for sig in available_tracks:
                    for category, keywords in categories.items():
                        for keyword in keywords:
                            if keyword.upper() in sig.upper():
                                if category not in found_categories:
                                    found_categories[category] = []
                                found_categories[category].append(sig)
                                break
                
                # Mostrar señales por categoría
                for category, signals in sorted(found_categories.items()):
                    print(f"   {category}")
                    for sig in sorted(set(signals)):
                        print(f"      • {sig}")
                
                # Mostrar TODAS las señales
                print(f"\n   📋 LISTA COMPLETA DE TODAS LAS SEÑALES:")
                print(f"   {'-'*66}")
                for i, sig in enumerate(sorted(available_tracks), 1):
                    print(f"      {i:2d}. {sig}")
                
                # IMPORTANTE: Detectar si ETCO2 está disponible
                etco2_found = any('ETCO2' in sig.upper() or 'ETCO2' in sig for sig in available_tracks)
                if etco2_found:
                    print(f"\n   ✅✅✅ ETCO2 ESTÁ DISPONIBLE EN ESTE CASO ✅✅✅")
                else:
                    print(f"\n   ❌ ETCO2 NO ESTÁ DISPONIBLE EN ESTE CASO")
                
            except Exception as e:
                print(f"   ❌ Error: {e}")
                import traceback
                traceback.print_exc()
        
        print("\n" + "=" * 70)
        print("✅ Verificación completada")
        print("=" * 70)
        
    except ImportError as e:
        print(f"❌ Error: No se puede importar vitaldb: {e}")
        print("\n💡 Instala vitaldb con: pip install vitaldb")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    check_available_signals()
