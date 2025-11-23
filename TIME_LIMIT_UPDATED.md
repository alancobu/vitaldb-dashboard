# ✅ Time Limit y Layout Actualizado

## Cambios Realizados

### 1. **Selector de Tiempo Configurable**
   - ✅ Agregado selector `<select>` en el dashboard
   - ✅ Opciones: 300s, 500s, 700s (defecto), 1000s, 2000s
   - ✅ Parámetro `time_limit` pasado a todos los endpoints

### 2. **Endpoints Actualizados con Soporte de time_limit**
   - ✅ `/api/vitals/case/<id>/full?time_limit=XXX`
   - ✅ `/api/etco2/case/<id>/full?time_limit=XXX`
   - ✅ `/api/bis/case/<id>/full?time_limit=XXX`
   - Defecto: 700 segundos si no se especifica

### 3. **Nuevo Layout del Dashboard**
   - ✅ **Estadísticas primero** (arriba, con relieve y gradiente)
   - ✅ **Vitales Monitoreados** (gráfico de HR, Presión, ETCO2)
   - ✅ **Señales BIS** (gráfico de 7 señales BIS)
   - Todos los gráficos con **ancho completo (100%)**

### 4. **Estilos Mejorados**
   - ✅ Estadísticas con **gradiente azul claro** (fondo visual mejorado)
   - ✅ Items de estadísticas con **efecto hover** (suben 2px)
   - ✅ Ambos gráficos con el **mismo estilo** (bordes, sombras, padding)
   - ✅ Heights diferenciados:
     - Vitales: 500px
     - BIS: 600px (más espacio para 7 señales)
   - ✅ Sombras mejoradas para mejor profundidad

### 5. **Estructura HTML**
```
1. Selector de Caso y Tiempo (entrada del usuario)
2. Estadísticas (con relieve, gradiente, items horizontales)
3. Gráfico de Vitales (HR, Presión, ETCO2)
4. Gráfico de BIS (7 señales con colores)
```

### 6. **Funcionalidad JavaScript**
```javascript
function loadCase(caseId, timeLimit = 700)
  // Acepta parámetro timeLimit (por defecto 700)
  // Pasa a todos los endpoints: /api/vitals/... /api/etco2/... /api/bis/...

function loadCustomCase()
  // Lee timeLimit del selector #timeLimitSelect
  // Convierte a int y pasa a loadCase()

function loadBISChart(caseId, timeLimit = 700)
  // Acepta y usa timeLimit en la URL
```

## Características

✅ **Defecto Inteligente**: 700 segundos por defecto (buen balance)
✅ **Flexible**: Cambiar tiempo sin recargar página
✅ **Responsive**: Layout se adapta a diferentes pantallas
✅ **Visual**: Estadísticas destacadas con gradiente y relieve
✅ **Consistente**: Ambos gráficos con mismo formato/estilos
✅ **Validado**: Todas las pruebas pasando (5/5)

## Testing

```bash
cd /home/aln-ubuntu/Escritorio/vitalDB
uv run python validate_modular.py
# Output: 5/5 pruebas pasaron ✓
```

## Cómo Usar

1. **Abrir dashboard**: http://localhost:6700/dashboard
2. **Seleccionar caso**: Ingresar número (ej: 2, 3, 4, 5, etc)
3. **Seleccionar tiempo**: Elegir duración (300s a 2000s)
4. **Cargar**: Click en "Cargar" o presionar Enter
5. **Ver datos**: Estadísticas, vitales y BIS se muestran abajo

## Estructura de Datos

Cada fetch ahora incluye el parámetro `time_limit`:
```
/api/vitals/case/2/full?time_limit=700
/api/etco2/case/2/full?time_limit=700
/api/bis/case/2/full?time_limit=700
```

Response incluye confirmación:
```json
{
  "case_id": 2,
  "time_limit": 700,
  "data": { ... }
}
```

---
**Estado**: ✅ Completado y Validado
**Fecha**: 23 de Noviembre 2025
