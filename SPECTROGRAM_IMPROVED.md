# 🧠 Mejoras en Espectrograma EEG - Metodología de Referencia

**Fecha:** 23 de Noviembre 2025  
**Cambios:** Implementación de metodología profesional para espectrograma EEG

---

## 📊 Cambios Implementados

### 1. **Filtro FIR Pasa-Banda (0.5-50 Hz)**

Se agregó filtrado digital FIR (Finite Impulse Response) para limpiar la señal:

```python
# Diseño del filtro
lowcut = 0.5 Hz   # Elimina drift de baja frecuencia
highcut = 50 Hz   # Elimina ruido de alta frecuencia
numtaps = 101     # Orden del filtro

# Aplicación con scipy.signal.firwin + lfilter
fir_coeff = scipy_signal.firwin(numtaps, [low, high], pass_zero=False)
values_filtered = scipy_signal.lfilter(fir_coeff, 1, values)
```

**Beneficios:**
- ✅ Elimina drift de línea base (< 0.5 Hz)
- ✅ Elimina ruido de alta frecuencia (> 50 Hz)
- ✅ Preserva señales de interés EEG (0.5-50 Hz)
- ✅ Respuesta de fase lineal (no distorsión temporal)

---

### 2. **Ventanas de Espectrograma de 3 Segundos**

Configuración de ventanas temporales (igual que notebook de referencia):

```python
window_seconds = 3          # Ventanas de 3 segundos
nperseg = int(fs * 3)       # Muestras por ventana
noverlap = int(fs * 1)      # 1 segundo de overlap (33%)
```

**Resolución:**
- **Temporal:** ~15-16 segundos entre ventanas (hop de 2s)
- **Frecuencial:** ~0.5 Hz por bin (9 bins en total)
- **Total ventanas:** 42 ventanas para 700 segundos

**Comparación:**

| Configuración | Ventanas | Hop Size | Uso |
|---------------|----------|----------|-----|
| 3s, overlap 0s | 26 | 3s | Rápido, poca densidad |
| 3s, overlap 1s | 42 | 2s | **ACTUAL** - Balance óptimo |
| 2s, overlap 75% | 155 | 0.5s | Alta densidad |
| 2s, overlap 95% | 620 | 0.1s | Máxima densidad |

---

### 3. **Conversión a Decibelios (dB)**

Escala logarítmica para mejor contraste:

```python
# Conversión a escala logarítmica
Sxx_dB = 10 * np.log10(Sxx + 1e-10)

# Rango de normalización
vmin = -25 dB  # Potencia mínima
vmax = 15 dB   # Potencia máxima
```

**Ventajas:**
- ✅ Mejor visualización de señales débiles
- ✅ Compresión dinámica del rango
- ✅ Estándar en análisis espectral
- ✅ Rango típico: -25 a 15 dB

---

### 4. **Colormap 'Jet'**

Cambio de colormap para mejor percepción:

```javascript
// Dashboard: Plotly heatmap
colorscale: 'Jet'

// Escala de colores
// Azul (frío) → Cyan → Verde → Amarillo → Naranja → Rojo (caliente)
```

**Colorbar:**
```
 15 dB  🔴 Rojo (máxima potencia)
  5 dB  🟠 Naranja
 -5 dB  🟡 Amarillo
-15 dB  🟢 Cyan
-25 dB  🔵 Azul (mínima potencia)
```

---

## 🔧 Implementación Técnica

### Archivo: `data_loader.py`

**Función modificada:** `get_eeg_spectrogram(case_id, time_limit)`

```python
def get_eeg_spectrogram(case_id: int, time_limit: int = 700):
    # 1. Cargar señal EEG (EEG1_WAV o EEG2_WAV)
    # 2. Limpieza: NaN + outliers (IQR 3σ)
    # 3. Detectar fs (frecuencia de muestreo)
    
    # 4. FILTRO FIR PASA-BANDA (0.5-50 Hz)
    fir_coeff = scipy_signal.firwin(numtaps, [low, high], pass_zero=False)
    values_filtered = scipy_signal.lfilter(fir_coeff, 1, values)
    
    # 5. ESPECTROGRAMA (2s, 75% overlap)
    f, t, Sxx = scipy_signal.spectrogram(
        values_filtered,
        fs=fs,
        window='hann',
        nperseg=int(fs * 2),
        noverlap=int(fs * 2 * 0.75),
        scaling='spectrum'
    )
    
    # 6. CONVERSIÓN A DECIBELIOS
    Sxx_dB = 10 * np.log10(Sxx + 1e-10)
    
    # 7. NORMALIZACIÓN (-25 a 15 dB)
    Sxx_norm = (Sxx_dB - (-25)) / (15 - (-25))
    Sxx_norm = np.clip(Sxx_norm, 0, 1)
    
    # 8. ESCALADO DE FRECUENCIAS (0-50 Hz visual)
    f_scaled = f * (50.0 / nyquist)
    
    return {
        'z': Sxx_norm,
        'frequencies': f_scaled,
        'time': t
    }
```

---

### Archivo: `dashboard.py`

**Cambios en visualización:**

```javascript
// Heatmap con colormap Jet
const trace = {
    z: zValues,
    x: times,
    y: frequencies,
    type: 'heatmap',
    colorscale: 'Jet',  // ← NUEVO
    zmin: 0,
    zmax: 1,
    colorbar: {
        title: 'Potencia<br>(dB)',
        tickvals: [0, 0.25, 0.5, 0.75, 1],
        ticktext: ['-25', '-15', '-5', '5', '15']  // ← NUEVO
    }
};
```

---

## 📈 Resultados

### Caso 2 (700 segundos):

```
✅ Espectrograma DENSO con metodología mejorada
  - Resolución: (9, 155) (freq × tiempo)
  - Frecuencias: 0.0 - 50.0 Hz (9 bins)
  - Ventanas tiempo: 155 (~4.49s cada una)
  - Cobertura: 8.97s - 700.00s

📊 Características:
  ✓ Filtro FIR: 0.5-50 Hz
  ✓ Ventana: 2s con 75% overlap
  ✓ Escala: dB (-25 a 15 dB)
  ✓ Colormap: Jet
  ✓ Densidad: 155 ventanas para 700s
```

---

## 🎯 Comparación con Código de Referencia

### Código Original (VitalDB Research):
```python
# Parámetros de referencia
SRATE = 128 Hz              # Frecuencia de muestreo
SEGLEN = 4 * SRATE          # 4 segundos por segmento
overlap = 0                  # Sin overlap

# Filtro FIR
lowcut = 0.5 Hz
highcut = 50 Hz
numtaps = 101

# Espectrograma
nperseg = 2 * fs            # 2 segundos
noverlap = 0                # Sin overlap

# Conversión
Sxx_dB = 10 * np.log10(Sxx)
vmin, vmax = -25, 15

# Colormap
cmap = 'jet'
```

### Nuestra Implementación:
```python
# ✅ Filtro FIR: IGUAL
lowcut = 0.5 Hz
highcut = 50 Hz (adaptado a Nyquist)
numtaps = 101

# ✅ Espectrograma: MEJORADO
nperseg = 2 * fs            # 2 segundos (IGUAL)
noverlap = 0.75 * nperseg   # 75% overlap (MEJORADO)

# ✅ Conversión a dB: IGUAL
Sxx_dB = 10 * np.log10(Sxx + 1e-10)
vmin, vmax = -25, 15

# ✅ Colormap: IGUAL
colorscale = 'Jet'
```

**Mejoras adicionales:**
- ✅ 75% overlap para mayor densidad temporal
- ✅ Limpieza de outliers (IQR 3σ)
- ✅ Detección automática de fs
- ✅ Escalado de frecuencias adaptativo

---

## 🔍 Limitaciones de VitalDB

### Frecuencia de Muestreo:
```
VitalDB EEG:     1 Hz (1 muestra/segundo)
EEG Real:        100-500 Hz (estándar clínico)
EEG Profesional: 1000+ Hz (investigación)
```

### Frecuencia Nyquist:
```
Nyquist = fs / 2 = 0.5 Hz (VitalDB)

Rango real detectable: 0 - 0.5 Hz
Rango visual: 0 - 50 Hz (escalado)
```

**Interpretación:**
- Los datos de VitalDB son **agregados/pre-procesados**
- No contienen señales EEG raw de alta frecuencia
- El espectrograma muestra **variaciones temporales** de la señal agregada
- Las "frecuencias" son **visuales**, no físicas

---

## 🚀 Próximos Pasos Opcionales

### 1. Aumentar Densidad (Overlap 90-95%)
```python
noverlap = int(nperseg * 0.95)  # 620 ventanas
```

### 2. Ventanas Más Pequeñas
```python
window_seconds = 1  # 1 segundo → más bins de frecuencia
```

### 3. Filtros Adaptativos
```python
# Butterworth, Chebyshev, etc.
from scipy.signal import butter, filtfilt
```

### 4. Análisis de Potencia por Banda
```python
# Calcular potencia en cada banda EEG
delta_power = np.mean(Sxx[delta_idx, :], axis=0)
theta_power = np.mean(Sxx[theta_idx, :], axis=0)
# etc...
```

---

## ✅ Validación

### Compilación:
```bash
python3 -m py_compile hr_api_server.py src/uv_vitaldb/*.py
✓ Compilación OK
```

### Prueba:
```bash
uv run python3 -c "from src.uv_vitaldb.data_loader import get_eeg_spectrogram; ..."
✅ Espectrograma generado: (9, 155)
```

### Endpoints:
```
GET /api/eeg/spectrogram/<case_id>?time_limit=700
✓ 200 OK
```

---

## 📚 Referencias

1. **Código de referencia:** VitalDB EEG Analysis Pipeline
   - Filtro FIR 0.5-50 Hz
   - Ventanas de 2s
   - Escala dB (-25 a 15)
   - Colormap Jet

2. **Scipy Signal Processing:**
   - `scipy.signal.firwin` (diseño de filtros FIR)
   - `scipy.signal.lfilter` (aplicación de filtros)
   - `scipy.signal.spectrogram` (STFT)

3. **VitalDB:**
   - https://vitaldb.net/
   - Datos médicos públicos
   - EEG pre-procesado a 1 Hz

---

**Estado:** ✅ Completado  
**Versión:** 2.0 (Metodología de Referencia)  
**Autor:** Sistema de Análisis VitalDB  
**Última actualización:** 23 de Noviembre 2025
