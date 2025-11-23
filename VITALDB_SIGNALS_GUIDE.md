# 📋 Guía: Señales Reales en VitalDB

## El Problema

ETCO2 no aparece en el dashboard porque:
1. Configuraste señales que **NO EXISTEN** en los datos de VitalDB
2. La librería `vitaldb` usa datos públicos/descargados, no conecta a servidor

## ✅ Cómo Verificar Qué Señales Tienes

### Método 1: Script de Debug (RECOMENDADO)

```bash
cd /home/aln-ubuntu/Escritorio/vitalDB
uv run python debug_signals.py
```

Esto te mostrará:
- ✅ Todas las señales disponibles en cada caso
- ✅ Si ETCO2 existe o no
- ✅ Qué presiones reales hay
- ✅ Qué otras señales están disponibles

### Método 2: Código Python Directo

```python
import vitaldb as vd

# Obtener señales para caso 2
tracks_df = vd.get_track_names([2])
available_signals = tracks_df.iloc[0]['tnames']

print("Señales disponibles:")
for signal in available_signals:
    print(f"  - {signal}")
```

## 🔧 Solución: Actualizar config.py

**Paso 1:** Ejecuta el script de debug
```bash
uv run python debug_signals.py
```

**Paso 2:** Copia las señales reales que veas

**Paso 3:** Actualiza `config.py` con las señales REALES

### Ejemplo: Si ETCO2 NO existe en tus datos

Opción A: Comentar ETCO2
```python
# ETCO2_CONFIGS = {...}  # Descomenta si tienes datos ETCO2
# ETCO2_SIGNAL_OPTIONS = [...]  # Descomenta si tienes datos ETCO2
```

Opción B: Usar señales que SÍ existen
```python
# Si tienes Primus/ETCO2 pero NO Solar8000/ETCO2
ETCO2_SIGNAL_OPTIONS = [
    {
        'etco2': 'Primus/ETCO2'  # Solo la que existe
    }
]
```

## 📊 Estructura de Datos en VitalDB

VitalDB tiene dos tipos de acceso:

### Tipo 1: **Descarga Local** (SIN credenciales)
```python
import vitaldb as vd

# Funciona sin login
tracks = vd.get_track_names([2])  # ✅ Funciona
data = vd.load_case(2, ['Solar8000/HR'])  # ✅ Funciona
```

**Limitación:** Solo datos públicos disponibles localmente

### Tipo 2: **API en Línea** (requiere credenciales)
```python
# Requiere credenciales para acceso completo
# No necesario para tu caso
```

## 🎯 Lo Que Necesitas Hacer Ahora

### Paso 1: Descubre Qué Tienes
```bash
uv run python debug_signals.py
```

### Paso 2: Copia la salida
Guarda la lista de señales que ves

### Paso 3: Actualiza config.py
Reemplaza las señales con las que realmente existen

### Ejemplo Real (hipotético):

**Si debug_signals.py dice:**
```
❤️  HR
   • Solar8000/HR
   
🩸 Presión Arterial
   • Solar8000/NIBP_SBP
   • Solar8000/NIBP_DBP
   • Solar8000/NIBP_MBP
   
❌ ETCO2 NO ESTÁ DISPONIBLE
```

**Entonces actualiza config.py:**
```python
# Mantener como está (existen)
PRESSURE_CONFIGS = {...}
PRESSURE_SIGNAL_OPTIONS = [...]

# COMENTAR O ELIMINAR (no existen)
# ETCO2_CONFIGS = {...}
# ETCO2_SIGNAL_OPTIONS = [...]
```

## 🔍 Señales Comunes en VitalDB

Típicamente encontrarás:

```
Frecuencia Cardíaca (HR):
  • Solar8000/HR
  • Primus/HR

Presión Arterial No-Invasiva (NIBP):
  • Solar8000/NIBP_SBP
  • Solar8000/NIBP_DBP
  • Solar8000/NIBP_MBP

Presión Arterial Invasiva (ART):
  • Solar8000/ART_SBP
  • Solar8000/ART_DBP
  • Solar8000/ART_MBP

ETCO2 (si tiene capnógrafo):
  • Solar8000/ETCO2
  • Primus/ETCO2

Temperatura:
  • Solar8000/TEMP
  • Primus/TEMP

SpO2:
  • Solar8000/SPO2
  • Primus/SPO2

ECG:
  • Solar8000/ECG
  • Primus/ECG
```

## 💡 Comando Rápido

Si solo quieres ver las señales sin ejecutar script:

```python
import vitaldb as vd
tracks = vd.get_track_names([2])
print(tracks.iloc[0]['tnames'])
```

## ❓ FAQs

**P: ¿Por qué no puedo obtener ETCO2?**
R: Porque probablemente no existe en tus datos VitalDB. Ejecuta debug_signals.py para verificar.

**P: ¿Necesito credenciales?**
R: NO. vitaldb es una librería que descarga datos públicos. Sin credenciales necesarias.

**P: ¿Cómo agrego ETCO2 si no lo tengo?**
R: No puedes. Solo puedes usar datos que existan en VitalDB. Busca casos con capnógrafo.

**P: ¿Dónde consigo más datos?**
R: En https://vitaldb.net - puedes buscar casos con diferentes equipos.

**P: ¿Cómo sé qué equipo tiene qué?**
R: Ejecuta debug_signals.py para cada caso y compara.

---

## ✅ Resumen

1. **Ejecuta:** `uv run python debug_signals.py`
2. **Mira:** Qué señales dice que están disponibles
3. **Copia:** Los nombres exactos de las señales
4. **Actualiza:** `config.py` con las señales reales
5. **Reinicia:** El servidor
6. **¡Listo!** Ahora solo aparecerán los datos que existen

---

**Próxima acción:** Ejecuta `debug_signals.py` y comparte la salida para que pueda ayudarte a configurar correctamente.
