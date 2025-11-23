"""
Módulo de carga y procesamiento de datos de VitalDB
"""

import numpy as np
import logging
import json
import os
from typing import Dict, List, Tuple, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

# Caché en memoria
signal_cache = {}

# Configuración de persistencia
CACHE_DIR = Path(__file__).parent.parent.parent / ".cache"
CACHE_DIR.mkdir(exist_ok=True)


def safe_float(val: float) -> Optional[float]:
    """Convierte NaN a None (JSON safe)"""
    return None if np.isnan(val) else float(val)


def get_cache_key(case_id: int, signal_names: List[str], time_limit: int) -> str:
    """Genera una clave única para el caché"""
    signals_str = '_'.join(sorted(signal_names))
    return f"{case_id}_{signals_str}_{time_limit}"


def get_cache_filepath(case_id: int, signal_names: List[str], time_limit: int) -> Path:
    """Retorna la ruta del archivo de caché"""
    cache_key = get_cache_key(case_id, signal_names, time_limit)
    return CACHE_DIR / f"{cache_key}.json"


def load_cache_from_disk(cache_key: str) -> Optional[Dict]:
    """Carga datos del caché en disco"""
    cache_path = CACHE_DIR / f"{cache_key}.json"
    try:
        if cache_path.exists():
            with open(cache_path, 'r') as f:
                logger.info(f"✓ Caché cargado desde disco: {cache_key}")
                return json.load(f)
    except Exception as e:
        logger.warning(f"⚠️  Error leyendo caché: {e}")
    return None


def save_cache_to_disk(cache_key: str, data: Dict) -> bool:
    """Guarda datos en el caché de disco"""
    try:
        cache_path = CACHE_DIR / f"{cache_key}.json"
        # Crear directorio padre si no existe
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        with open(cache_path, 'w') as f:
            json.dump(data, f)
        logger.info(f"✓ Caché guardado en disco: {cache_key}")
        return True
    except Exception as e:
        logger.warning(f"⚠️  Error guardando caché: {e}")
        return False


def get_signal_cached(case_id: int, signal_names: List[str], time_limit: int = 700) -> Dict:
    """
    Obtiene datos de múltiples señales con caché.
    
    Estrategia de caché:
    1. Primero intenta caché en memoria
    2. Luego intenta caché en disco
    3. Si no está en caché, carga de VitalDB
    
    Args:
        case_id: ID del caso
        signal_names: Lista de nombres de señales
        time_limit: Límite de tiempo en segundos
        
    Returns:
        Dict con datos y estadísticas para cada señal
    """
    cache_key = get_cache_key(case_id, signal_names, time_limit)
    
    # 1️⃣ Intentar caché en memoria
    if cache_key in signal_cache:
        logger.info(f"✓ Usando caché en memoria para {cache_key}")
        return signal_cache[cache_key]
    
    # 2️⃣ Intentar caché en disco
    cached_data = load_cache_from_disk(cache_key)
    if cached_data:
        signal_cache[cache_key] = cached_data
        return cached_data
    
    # 3️⃣ Cargar de VitalDB
    try:
        import vitaldb as vd
        
        logger.info(f"📥 Cargando datos de VitalDB para caso {case_id}: {signal_names}...")
        data_raw = vd.load_case(case_id, signal_names, 1)[:time_limit, :]
        
        # Procesar datos para cada señal
        time = np.arange(len(data_raw))
        cached_data = {'time': time.tolist(), 'signals': {}}
        
        for i, signal_name in enumerate(signal_names):
            signal_data = data_raw[:, i]
            valid_mask = ~np.isnan(signal_data)
            time_valid = time[valid_mask]
            signal_valid = signal_data[valid_mask]
            
            # Calcular estadísticas
            cached_data['signals'][signal_name] = {
                'time': time_valid.tolist(),
                'values': signal_valid.tolist(),
                'stats': {
                    'min': safe_float(np.nanmin(signal_data)),
                    'max': safe_float(np.nanmax(signal_data)),
                    'mean': safe_float(np.nanmean(signal_data)),
                    'std': safe_float(np.nanstd(signal_data)),
                    'valid_points': int(np.sum(valid_mask)),
                    'total_points': len(signal_data),
                    'missing_percentage': float((1 - np.sum(valid_mask) / len(signal_data)) * 100)
                }
            }
        
        # Guardar en ambos cachés (memoria y disco)
        signal_cache[cache_key] = cached_data
        save_cache_to_disk(cache_key, cached_data)
        logger.info(f"✓ Datos cargados y cacheados para caso {case_id}")
        
        return cached_data
        
    except Exception as e:
        logger.error(f"❌ Error cargando datos para caso {case_id}: {str(e)}")
        raise


def get_hr_cached(case_id: int, signal_name: str = 'Solar8000/HR', time_limit: int = 700) -> Dict:
    """
    Obtiene datos de HR con caché (función legacy para compatibilidad).
    """
    data = get_signal_cached(case_id, [signal_name], time_limit)
    signal_data = data['signals'][signal_name]
    return {
        'time': signal_data['time'],
        'hr': signal_data['values'],
        'stats': signal_data['stats']
    }


def get_cache_info() -> Dict:
    """Retorna información del caché"""
    disk_files = list(CACHE_DIR.glob("*.json"))
    return {
        'cached_cases_memory': len(signal_cache),
        'cached_cases_disk': len(disk_files),
        'cache_dir': str(CACHE_DIR),
        'keys': list(signal_cache.keys())
    }


def clear_cache(disk: bool = False):
    """
    Limpia el caché
    
    Args:
        disk: Si True, también limpia el caché de disco
    """
    global signal_cache
    signal_cache = {}
    logger.info("✓ Caché en memoria limpiado")
    
    if disk:
        try:
            for cache_file in CACHE_DIR.glob("*.json"):
                cache_file.unlink()
            logger.info("✓ Caché en disco limpiado")
        except Exception as e:
            logger.warning(f"⚠️  Error limpiando caché en disco: {e}")


def get_etco2_cached(case_id: int, time_limit: int = 700) -> Optional[Dict]:
    """
    Obtiene datos de ETCO2 con detección automática de fuente.
    
    Intenta cargar ETCO2 de múltiples fuentes en orden de preferencia:
    1. Solar8000/ETCO2
    2. Primus/ETCO2
    
    Args:
        case_id: ID del caso
        time_limit: Límite de tiempo en segundos
        
    Returns:
        Dict con datos de ETCO2 o None si no está disponible
    """
    from .config import ETCO2_SIGNAL_OPTIONS
    
    for option in ETCO2_SIGNAL_OPTIONS:
        etco2_signal = option['etco2']
        try:
            data = get_signal_cached(case_id, [etco2_signal], time_limit)
            signal_data = data['signals'][etco2_signal]
            
            # Verificar que hay datos válidos
            if signal_data['stats']['valid_points'] > 0:
                logger.info(f"✓ ETCO2 encontrado: {etco2_signal}")
                return {
                    'source': etco2_signal,
                    'time': signal_data['time'],
                    'values': signal_data['values'],
                    'stats': signal_data['stats']
                }
        except Exception as e:
            logger.debug(f"⚠️  {etco2_signal} no disponible: {str(e)}")
            continue
    
    logger.warning(f"❌ ETCO2 no disponible para caso {case_id}")
    return None


def get_vitals_complete(case_id: int, time_limit: int = 700) -> Dict:
    """
    Obtiene todos los vitales disponibles: HR, Presiones y ETCO2
    
    Args:
        case_id: ID del caso
        time_limit: Límite de tiempo en segundos
        
    Returns:
        Dict con HR, presiones y ETCO2 (si disponibles)
    """
    from .config import HR_SIGNAL, PRESSURE_SIGNAL_OPTIONS
    
    result = {
        'case_id': case_id,
        'time_limit': time_limit,
        'signals': {}
    }
    
    # Cargar HR
    try:
        hr_data = get_signal_cached(case_id, [HR_SIGNAL], time_limit)
        result['signals'][HR_SIGNAL] = hr_data['signals'][HR_SIGNAL]
    except Exception as e:
        logger.warning(f"❌ HR no disponible: {e}")
    
    # Cargar Presión
    pressure_found = False
    for option in PRESSURE_SIGNAL_OPTIONS:
        try:
            pressure_signals = [s for s in option['signals'] if s]  # Filtrar None
            pressure_data = get_signal_cached(case_id, pressure_signals, time_limit)
            
            # Verificar que hay datos válidos en al menos una señal
            if any(pressure_data['signals'][s]['stats']['valid_points'] > 0 
                   for s in pressure_signals if s in pressure_data['signals']):
                result['signals'].update(pressure_data['signals'])
                result['pressure_source'] = option
                pressure_found = True
                logger.info(f"✓ Presión encontrada: {option['sbp']}")
                break
        except Exception as e:
            logger.debug(f"⚠️  Presión {option['sbp']} no disponible")
            continue
    
    # Cargar ETCO2
    etco2_data = get_etco2_cached(case_id, time_limit)
    if etco2_data:
        result['signals']['ETCO2'] = {
            'time': etco2_data['time'],
            'values': etco2_data['values'],
            'stats': etco2_data['stats'],
            'source': etco2_data['source']
        }
        result['etco2_source'] = etco2_data['source']
    
    return result


def get_bis_cached(case_id: int, time_limit: int = 700) -> Optional[Dict]:
    """
    Obtiene datos de señales BIS (Índice Bispectral)
    
    Args:
        case_id: ID del caso
        time_limit: Límite de tiempo en segundos
        
    Returns:
        Dict con datos BIS o None si no está disponible
    """
    from .config import BIS_SIGNALS
    
    try:
        bis_data = get_signal_cached(case_id, BIS_SIGNALS, time_limit)
        
        # Filtrar solo señales con datos válidos
        valid_signals = {}
        for signal_name in BIS_SIGNALS:
            if signal_name in bis_data['signals']:
                signal_data = bis_data['signals'][signal_name]
                if signal_data['stats']['valid_points'] > 0:
                    valid_signals[signal_name] = signal_data
        
        if valid_signals:
            logger.info(f"✓ BIS encontrado: {len(valid_signals)} señales")
            return {
                'time': bis_data['time'],
                'signals': valid_signals
            }
    except Exception as e:
        logger.debug(f"⚠️  BIS no disponible: {e}")
    
    return None


def get_eeg_spectrogram(case_id: int, time_limit: int = 700) -> Optional[Dict]:
    """
    Calcula el espectrograma EEG real (frecuencia vs tiempo).
    Usa la metodología exacta del notebook de referencia con SRATE=128 Hz.
    
    Args:
        case_id: ID del caso
        time_limit: Límite de tiempo en segundos
        
    Returns:
        Dict con espectrograma (frecuencias x tiempo) o None
    """
    from .config import EEG_BANDS
    from scipy import signal as scipy_signal
    import vitaldb
    
    try:
        # ✅ CARGAR DATOS EXACTAMENTE COMO EL NOTEBOOK
        # Con SRATE = 128 Hz (alta resolución)
        SRATE = 128
        logger.info(f"📊 Cargando datos EEG para caso {case_id} a {SRATE} Hz...")
        
        # Cargar señal BIS/EEG1_WAV a 128 Hz
        track_name = 'BIS/EEG1_WAV'
        vals = vitaldb.load_case(case_id, [track_name], 1 / SRATE)
        
        if vals is None or len(vals) == 0:
            logger.warning(f"⚠️  No hay datos EEG disponibles para caso {case_id}")
            return None
        
        # Extraer solo la columna EEG (columna 0)
        eeg_values = vals[:, 0]
        
        # Limitar a time_limit segundos
        max_samples = int(time_limit * SRATE)
        if len(eeg_values) > max_samples:
            eeg_values = eeg_values[:max_samples]
        
        logger.info(f"  - Muestras totales: {len(eeg_values)} (~{len(eeg_values)/SRATE:.1f}s)")
        
        # ✅ LIMPIEZA: Remover NaN
        valid_mask = ~np.isnan(eeg_values)
        eeg_clean = eeg_values[valid_mask]
        
        if len(eeg_clean) < 100:
            logger.warning(f"⚠️  Insuficientes datos válidos después de limpieza")
            return None
        
        logger.info(f"  - Puntos válidos: {len(eeg_clean)} después de limpieza NaN")
        
        fs = SRATE  # Frecuencia de muestreo real
        
        # ✅ PASO 1: APLICAR FILTRO FIR PASA-BANDA (0.5-50 Hz)
        logger.info("  - Aplicando filtro FIR pasa-banda (0.5-50 Hz)...")
        try:
            lowcut = 0.5
            highcut = 50
            numtaps = 101
            
            nyquist = 0.5 * fs
            low = lowcut / nyquist
            high = highcut / nyquist
            
            # Diseñar y aplicar filtro FIR
            fir_coeff = scipy_signal.firwin(numtaps, [low, high], pass_zero=False)
            eeg_filtered = scipy_signal.lfilter(fir_coeff, 1, eeg_clean)
            logger.info(f"     Filtro aplicado: {lowcut:.1f}-{highcut:.1f} Hz, {numtaps} taps")
        except Exception as e:
            logger.warning(f"     Error aplicando filtro: {e}")
            eeg_filtered = eeg_clean
        
        # ✅ PASO 2: CALCULAR ESPECTROGRAMA (parámetros exactos del notebook)
        # nperseg = 3 * fs = 3 * 128 = 384 samples (3 segundos)
        # noverlap = 1 * fs = 128 samples (1 segundo)
        nperseg = 3 * fs  # 3 segundos
        noverlap = 1 * fs  # 1 segundo de overlap
        
        logger.info(f"  - Espectrograma: nperseg={nperseg} (~{nperseg/fs:.1f}s), noverlap={noverlap} (~{noverlap/fs:.1f}s)")
        
        f, t, Sxx = scipy_signal.spectrogram(
            eeg_filtered,
            fs=fs,
            window='hann',
            nperseg=nperseg,
            noverlap=noverlap,
            scaling='spectrum'
        )
        
        # ✅ PASO 3: CONVERTIR A DECIBELIOS
        Sxx_dB = 10 * np.log10(Sxx + 1e-10)
        
        logger.info(f"✓ Espectrograma shape: {Sxx_dB.shape}")
        logger.info(f"  - Frecuencias: {f[0]:.1f} - {f[-1]:.1f} Hz ({len(f)} bins)")
        logger.info(f"  - Ventanas tiempo: {len(t)} (~{t[-1]/len(t):.2f}s cada una)")
        logger.info(f"  - Rango dB: {Sxx_dB.min():.1f} - {Sxx_dB.max():.1f} dB")
        
        # ✅ PASO 4: LIMITAR FRECUENCIAS A 0-40 Hz (como notebook)
        freq_mask = f <= 40
        f_limited = f[freq_mask]
        Sxx_dB_limited = Sxx_dB[freq_mask, :]
        
        logger.info(f"  - Frecuencias limitadas: 0-40 Hz ({len(f_limited)} bins)")
        
        # ✅ PASO 5: NORMALIZAR para colormap (-25 a 15 dB)
        vmin = -25
        vmax = 15
        Sxx_norm = (Sxx_dB_limited - vmin) / (vmax - vmin)
        Sxx_norm = np.clip(Sxx_norm, 0, 1)
        
        # Crear diccionario de bandas
        bands_info = {}
        for band_name, band_info in EEG_BANDS.items():
            bands_info[band_name] = {
                'range': band_info['freq_range'],
                'label': band_info['label'],
                'color': band_info['color']
            }
        
        logger.info(f"✓ Espectrograma final: {Sxx_norm.shape[0]} frecuencias × {Sxx_norm.shape[1]} tiempos")
        logger.info(f"  - Resolución temporal: ~{t[-1]/len(t):.2f}s por ventana")
        
        return {
            'z': Sxx_norm.tolist(),
            'frequencies': f_limited.tolist(),
            'time': t.tolist(),
            'bands': bands_info,
            'fs': float(fs),
            'note': f'Datos cargados a {fs} Hz, espectrograma con ventanas de 3s y overlap de 1s'
        }
        
    except ImportError:
        logger.warning("⚠️  scipy no disponible, no se puede calcular espectrograma")
        return None
    except Exception as e:
        logger.error(f"Error calculando espectrograma EEG: {e}")
        import traceback
        traceback.print_exc()
        return None


def get_orchestra_cached(case_id: int, time_limit: int = 700) -> Optional[Dict]:
    """
    Obtiene datos de concentraciones de fármacos Orchestra (TCI) y gases anestésicos
    - Orchestra/PPF20_CE: Concentración efecto de Propofol (μg/ml)
    - Orchestra/RFTN20_CE: Concentración efecto de Remifentanil (ng/ml)
    - Primus/EXP_SEVO: Sevoflurano expirado (%)
    - Primus/INSP_SEVO: Sevoflurano inspirado (%)
    - Primus/EXP_DES: Desflurano expirado (%)
    - Primus/INSP_DES: Desflurano inspirado (%)
    - Orchestra/DEX2_RATE: Dexmedetomidina tasa (μg/kg/h)
    - Orchestra/DEX4_RATE: Dexmedetomidina tasa alternativa (μg/kg/h)
    """
    try:
        logger.info(f"Cargando datos Orchestra/TCI para caso {case_id}...")
        
        signal_names = [
            'Orchestra/PPF20_CE', 
            'Orchestra/RFTN20_CE',
            'Primus/EXP_SEVO',
            'Primus/INSP_SEVO',
            'Primus/EXP_DES',
            'Primus/INSP_DES',
            'Orchestra/DEX2_RATE',
            'Orchestra/DEX4_RATE'
        ]
        data = get_signal_cached(case_id, signal_names, time_limit)
        
        if not data or 'time' not in data or 'signals' not in data:
            logger.warning(f"No se encontraron datos Orchestra/TCI para caso {case_id}")
            return None
        
        # Extraer datos desde la estructura 'signals'
        time = data['time']
        signals = data['signals']
        
        # Propofol y Remifentanil
        propofol_data = signals.get('Orchestra/PPF20_CE', {})
        remifentanil_data = signals.get('Orchestra/RFTN20_CE', {})
        
        # Sevoflurano
        sevo_exp_data = signals.get('Primus/EXP_SEVO', {})
        sevo_insp_data = signals.get('Primus/INSP_SEVO', {})
        
        # Desflurano
        des_exp_data = signals.get('Primus/EXP_DES', {})
        des_insp_data = signals.get('Primus/INSP_DES', {})
        
        # Dexmedetomidina
        dex2_data = signals.get('Orchestra/DEX2_RATE', {})
        dex4_data = signals.get('Orchestra/DEX4_RATE', {})
        
        # Contar valores válidos
        propofol_valid = sum(1 for v in propofol_data.get('values', []) if v is not None)
        remifentanil_valid = sum(1 for v in remifentanil_data.get('values', []) if v is not None)
        sevo_exp_valid = sum(1 for v in sevo_exp_data.get('values', []) if v is not None)
        sevo_insp_valid = sum(1 for v in sevo_insp_data.get('values', []) if v is not None)
        des_exp_valid = sum(1 for v in des_exp_data.get('values', []) if v is not None)
        des_insp_valid = sum(1 for v in des_insp_data.get('values', []) if v is not None)
        dex2_valid = sum(1 for v in dex2_data.get('values', []) if v is not None)
        dex4_valid = sum(1 for v in dex4_data.get('values', []) if v is not None)
        
        # Verificar que tengamos al menos algunos datos
        total_valid = (propofol_valid + remifentanil_valid + sevo_exp_valid + 
                      sevo_insp_valid + des_exp_valid + des_insp_valid + dex2_valid + dex4_valid)
        
        if total_valid == 0:
            logger.warning(f"No hay valores válidos de Orchestra/TCI para caso {case_id}")
            return None
        
        result = {
            'time': time,
            'propofol': {
                'time': propofol_data.get('time', []),
                'values': propofol_data.get('values', []),
                'name': 'Propofol Ce',
                'unit': 'μg/ml',
                'signal': 'Orchestra/PPF20_CE',
                'valid_count': propofol_valid
            },
            'remifentanil': {
                'time': remifentanil_data.get('time', []),
                'values': remifentanil_data.get('values', []),
                'name': 'Remifentanil Ce',
                'unit': 'ng/ml',
                'signal': 'Orchestra/RFTN20_CE',
                'valid_count': remifentanil_valid
            },
            'sevoflurane_exp': {
                'time': sevo_exp_data.get('time', []),
                'values': sevo_exp_data.get('values', []),
                'name': 'Sevoflurano Exp',
                'unit': '%',
                'signal': 'Primus/EXP_SEVO',
                'valid_count': sevo_exp_valid
            },
            'sevoflurane_insp': {
                'time': sevo_insp_data.get('time', []),
                'values': sevo_insp_data.get('values', []),
                'name': 'Sevoflurano Insp',
                'unit': '%',
                'signal': 'Primus/INSP_SEVO',
                'valid_count': sevo_insp_valid
            },
            'desflurane_exp': {
                'time': des_exp_data.get('time', []),
                'values': des_exp_data.get('values', []),
                'name': 'Desflurano Exp',
                'unit': '%',
                'signal': 'Primus/EXP_DES',
                'valid_count': des_exp_valid
            },
            'desflurane_insp': {
                'time': des_insp_data.get('time', []),
                'values': des_insp_data.get('values', []),
                'name': 'Desflurano Insp',
                'unit': '%',
                'signal': 'Primus/INSP_DES',
                'valid_count': des_insp_valid
            },
            'dexmedetomidine2': {
                'time': dex2_data.get('time', []),
                'values': dex2_data.get('values', []),
                'name': 'Dexmedetomidina',
                'unit': 'μg/kg/h',
                'signal': 'Orchestra/DEX2_RATE',
                'valid_count': dex2_valid
            },
            'dexmedetomidine4': {
                'time': dex4_data.get('time', []),
                'values': dex4_data.get('values', []),
                'name': 'Dexmedetomidina (alt)',
                'unit': 'μg/kg/h',
                'signal': 'Orchestra/DEX4_RATE',
                'valid_count': dex4_valid
            }
        }
        
        logger.info(f"✓ Datos TCI cargados: PPF={propofol_valid}, RMF={remifentanil_valid}, "
                   f"SEVO={sevo_exp_valid}/{sevo_insp_valid}, DES={des_exp_valid}/{des_insp_valid}, "
                   f"DEX={dex2_valid}/{dex4_valid}")
        return result
        
    except Exception as e:
        logger.error(f"Error obteniendo datos Orchestra/TCI: {e}")
        import traceback
        traceback.print_exc()
        return None

