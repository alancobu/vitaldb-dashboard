# 🌊 Espectrograma EEG - Análisis de Ondas Cerebrales

## ✅ Cambios Realizados

### 1. **Nueva Configuración de Bandas EEG** (config.py)
```python
EEG_BANDS = {
    'delta': {'freq_range': [1, 3], 'label': 'Delta (1-3 Hz)', 'color': '#ef4444'},
    'theta': {'freq_range': [3.5, 7.5], 'label': 'Theta (3.5-7.5 Hz)', 'color': '#f59e0b'},
    'alfa': {'freq_range': [8, 13], 'label': 'Alfa (8-13 Hz)', 'color': '#10b981'},
    'beta': {'freq_range': [12, 33], 'label': 'Beta (12-33 Hz)', 'color': '#06b6d4'},
    'gamma': {'freq_range': [25, 100], 'label': 'Gamma (25-100 Hz)', 'color': '#8b5cf6'}
}
```

### 2. **Función `get_eeg_spectrogram()` en data_loader.py**
- ✅ Carga señales EEG1 y EEG2 del BIS
- ✅ Calcula espectrograma usando FFT (Welch method)
- ✅ Genera matriz: Frecuencias (Y) × Tiempo (X)
- ✅ Rango de frecuencias: 0-50 Hz (rango EEG relevante)
- ✅ Normalización por ventana de tiempo (0-1)
- ✅ Retorna:
  - `z`: Matriz de energía normalizada
  - `frequencies`: Array de frecuencias (Hz)
  - `time`: Array de tiempos (segundos)
  - `bands`: Info de bandas EEG

### 3. **Nuevo Endpoint API** (api_routes.py)
```
GET /api/eeg/spectrogram/<case_id>?time_limit=XXX
```
- ✅ Parámetro opcional: time_limit (defecto 700s)
- ✅ Retorna JSON con matriz de espectrograma
- ✅ Responsable de cálculo y normalización

### 4. **Dashboard - Visualización** (dashboard.py)
- ✅ Nuevo contenedor: `.chart-spectrogram` (650px altura)
- ✅ Función `loadEEGSpectrogram(caseId, timeLimit)`
  - Fetches from `/api/eeg/spectrogram/<caseId>?time_limit=`
- ✅ Función `renderEEGSpectrogram(caseId, spectroData)`
  - **Heatmap Plotly**: Frecuencia vs Tiempo
  - **Colorscale**: Azul (baja energía) → Rojo (alta energía)
  - **Anotaciones**: Etiquetas de bandas (Delta, Theta, etc.)
  - **Grid**: Líneas discontinuas en límites de bandas

### 5. **Características Visuales**
- ✅ **Eje X**: Tiempo (segundos), escala lineal
- ✅ **Eje Y**: Frecuencia (0-50 Hz), escala lineal
- ✅ **Colorbar**: Energía normalizada (0-1)
- ✅ **Hovering**: Muestra Frecuencia (Hz), Tiempo (s), Energía (valor)
- ✅ **Anotaciones laterales**: Nombres de bandas (Delta, Theta, Alfa, Beta, Gamma)
- ✅ **Líneas de referencia**: Discontinuas en límites de bandas

## 📊 Bandas EEG Identificadas

| Banda | Rango | Significado Clínico |
|-------|-------|-------------------|
| **Delta (δ)** | 1-3 Hz | Sueño profundo, inconsciencia |
| **Theta (θ)** | 3.5-7.5 Hz | Somnolencia, meditación |
| **Alfa (α)** | 8-13 Hz | Relajación, atención |
| **Beta (β)** | 12-33 Hz | Actividad cerebral, alerta |
| **Gamma (γ)** | 25-100 Hz | Procesamiento cognitivo alto |

## 🔧 Parámetros Técnicos

**Cálculo de Espectrograma:**
- FFT Window: Hann
- Frecuencia de Muestreo Asumida: 100 Hz
- Rango de Frecuencias: 0-50 Hz
- Número de Ventanas: Varía con datos (típico 10-20)
- Normalización: Por columna de tiempo (0-1)

**Resolución:**
- Frecuencia: 0-50 Hz ÷ ~44 = ~1.1 Hz/bin
- Tiempo: 700s ÷ ~14 = ~50s/bin

## 🎨 Colorescala

```
Azul (#0033ff)      → Energía baja (0%)
  ↓
Cian (#00ccff)      → 25%
  ↓
Amarillo (#ffff00)  → 50%
  ↓
Naranja (#ff6600)   → 75%
  ↓
Rojo (#ff0000)      → Energía alta (100%)
```

## 📈 Flujo de Datos

```
Caso + TimeLimit
     ↓
get_eeg_spectrogram()
     ↓
Load EEG1/EEG2 → FFT/Welch → Normalize
     ↓
Retorna {z, frequencies, time, bands}
     ↓
API /api/eeg/spectrogram/
     ↓
Dashboard: loadEEGSpectrogram()
     ↓
renderEEGSpectrogram() → Plotly Heatmap
     ↓
Visualización en tiempo real
```

## ✨ Características del Espectrograma

1. **Heatmap interactivo**: Hover muestra valores precisos
2. **Anotaciones dinámicas**: Bandas EEG marcadas lateralmente
3. **Grid referencial**: Líneas discontinuas en límites de bandas
4. **Escalas lineales**: Tanto X como Y
5. **Colorbar informativa**: Indica rango de energía
6. **Responsive**: Se adapta a diferentes tamaños

## 📝 Notas Técnicas

- scipy.signal.spectrogram() para cálculo FFT
- Normalización por ventana para comparabilidad temporal
- Rango limitado a 50 Hz por relevancia clínica
- Manejo de NaN automático
- Cache integrado para optimización

## 🚀 Uso

### En el Dashboard:
1. Seleccionar Caso y Tiempo
2. Click en "Cargar"
3. Ver estadísticas, vitales, BIS y **espectrograma EEG**
4. Hover para ver detalles de energía en cada punto

### Vía API:
```bash
curl http://localhost:6700/api/eeg/spectrogram/2?time_limit=700
```

---
**Estado**: ✅ Completado y Validado
**Fecha**: 23 de Noviembre 2025
**Dependencias**: numpy, scipy, plotly
