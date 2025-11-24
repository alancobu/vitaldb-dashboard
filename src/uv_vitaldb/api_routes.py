"""
Rutas y endpoints de la API
"""

from flask import Blueprint, jsonify, request
from datetime import datetime
import logging
from typing import Tuple

from .data_loader import get_signal_cached, get_hr_cached, get_cache_info
from .config import PRESSURE_SIGNAL_OPTIONS, TIME_LIMIT, HR_SIGNAL
import numpy as np

logger = logging.getLogger(__name__)

# Crear blueprint
api_bp = Blueprint('api', __name__, url_prefix='/api')


@api_bp.route('/health', methods=['GET'])
def health():
    """Health check del servidor"""
    cache_info = get_cache_info()
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.now().isoformat(),
        'cached_cases': cache_info['cached_cases'],
        'version': '0.2.0'
    }), 200


@api_bp.route('/cases', methods=['GET'])
def get_cases():
    """Retorna lista de casos disponibles"""
    return jsonify({
        'available_cases': [2, 3, 4, 5]
    }), 200


@api_bp.route('/hr/cases/summary', methods=['GET'])
def get_cases_summary():
    """Resumen de todos los casos"""
    try:
        cases_data = {}
        for case_id in [2, 3, 4, 5]:
            try:
                data = get_hr_cached(case_id)
                stats = data['stats']
                cases_data[case_id] = {
                    'min': stats['min'],
                    'max': stats['max'],
                    'mean': stats['mean'],
                    'valid_points': stats['valid_points']
                }
            except Exception as e:
                logger.error(f"Error en caso {case_id}: {str(e)}")
                cases_data[case_id] = {'error': str(e)}
        
        return jsonify({'cases': cases_data}), 200
    except Exception as e:
        logger.error(f"Error en get_cases_summary: {str(e)}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/hr/case/<int:case_id>/summary', methods=['GET'])
def get_case_summary(case_id):
    """Estadísticas de un caso"""
    try:
        data = get_hr_cached(case_id)
        return jsonify({
            'case_id': case_id,
            'statistics': data['stats']
        }), 200
    except Exception as e:
        logger.error(f"Error en get_case_summary: {str(e)}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/hr/case/<int:case_id>/full', methods=['GET'])
def get_case_full(case_id):
    """Datos completos de HR"""
    try:
        data = get_hr_cached(case_id)
        return jsonify({
            'case_id': case_id,
            'data': {
                'time': data['time'],
                'heart_rate': data['hr']
            }
        }), 200
    except Exception as e:
        logger.error(f"Error en get_case_full: {str(e)}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/hr/case/<int:case_id>/chunked', methods=['GET'])
def get_case_chunked(case_id):
    """Datos reducidos (optimizado)"""
    try:
        chunk_size = int(request.args.get('chunk_size', 50))
        data = get_hr_cached(case_id)
        
        time_data = data['time']
        hr_data = data['hr']
        
        # Reducir datos cada N puntos
        indices = np.arange(0, len(time_data), chunk_size)
        chunked_time = [time_data[i] for i in indices if i < len(time_data)]
        chunked_hr = [hr_data[i] for i in indices if i < len(time_data)]
        
        return jsonify({
            'case_id': case_id,
            'original_points': len(time_data),
            'chunked_points': len(chunked_time),
            'chunk_size': chunk_size,
            'data': {
                'time': chunked_time,
                'heart_rate': chunked_hr
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Error en get_case_chunked: {str(e)}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/vitals/case/<int:case_id>/full', methods=['GET'])
def get_vitals_full(case_id):
    """
    Obtiene datos de HR y presiones completos.
    Intenta múltiples fuentes de presión en orden de preferencia.
    Parámetro opcional: time_limit (segundos, defecto 700)
    """
    try:
        # Obtener time_limit del parámetro de query, o usar el defecto (700)
        time_limit = int(request.args.get('time_limit', TIME_LIMIT))
        
        # Primero cargar HR
        hr_data = get_signal_cached(case_id, [HR_SIGNAL], time_limit=time_limit)
        
        # Luego intentar cargar presiones
        pressure_data = None
        selected_option = None
        
        for option in PRESSURE_SIGNAL_OPTIONS:
            try:
                # Obtener lista de señales de presión (filtrar None)
                pressure_signals = [s for s in [option['sbp'], option['dbp'], option['mbp']] if s]
                
                if not pressure_signals:
                    continue
                
                temp_data = get_signal_cached(case_id, pressure_signals, time_limit=time_limit)
                
                # Verificar si hay datos válidos para presión
                has_valid_data = False
                for signal_name in pressure_signals:
                    if signal_name in temp_data['signals']:
                        valid_points = temp_data['signals'][signal_name].get('stats', {}).get('valid_points', 0)
                        if valid_points > 0:
                            has_valid_data = True
                            break
                
                if has_valid_data:
                    pressure_data = temp_data
                    selected_option = option
                    logger.info(f"✓ Presión encontrada para caso {case_id}: {option['sbp']}")
                    break
            except Exception as e:
                logger.debug(f"Opción de presión no disponible: {str(e)}")
                continue
        
        # Combinar HR y presiones en un solo objeto
        all_signals = dict(hr_data['signals'])
        if pressure_data:
            all_signals.update(pressure_data['signals'])
        
        return jsonify({
            'case_id': case_id,
            'data': {
                'time': hr_data['time'],
                'signals': all_signals
            },
            'pressure_source': selected_option['sbp'] if selected_option else None,
            'time_limit': time_limit
        }), 200
        
    except Exception as e:
        logger.error(f"Error en get_vitals_full: {str(e)}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/etco2/case/<int:case_id>/full', methods=['GET'])
def get_etco2_full(case_id: int):
    """
    Obtiene datos completos de ETCO2 para un caso.
    Parámetro opcional: time_limit (segundos, defecto 700)
    """
    try:
        from .data_loader import get_etco2_cached
        
        # Obtener time_limit del parámetro de query, o usar el defecto
        time_limit = int(request.args.get('time_limit', TIME_LIMIT))
        
        etco2_data = get_etco2_cached(case_id, time_limit=time_limit)
        
        if etco2_data is None:
            return jsonify({
                'case_id': case_id,
                'etco2': None,
                'message': 'ETCO2 no disponible para este caso'
            }), 200
        
        return jsonify({
            'case_id': case_id,
            'etco2': {
                'time': etco2_data['time'],
                'values': etco2_data['values'],
                'stats': etco2_data['stats'],
                'source': etco2_data['source']
            },
            'time_limit': time_limit
        }), 200
        
    except Exception as e:
        logger.error(f"Error en get_etco2_full: {str(e)}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/bis/case/<int:case_id>/full', methods=['GET'])
def get_bis_full(case_id: int):
    """
    Obtiene datos completos de BIS para un caso.
    Parámetro opcional: time_limit (segundos, defecto 700)
    """
    try:
        from .data_loader import get_bis_cached
        
        # Obtener time_limit del parámetro de query, o usar el defecto
        time_limit = int(request.args.get('time_limit', TIME_LIMIT))
        
        bis_data = get_bis_cached(case_id, time_limit=time_limit)
        
        if bis_data is None:
            return jsonify({
                'case_id': case_id,
                'bis': None,
                'message': 'BIS no disponible para este caso'
            }), 200
        
        return jsonify({
            'case_id': case_id,
            'bis': bis_data,
            'time_limit': time_limit
        }), 200
        
    except Exception as e:
        logger.error(f"Error en get_bis_full: {str(e)}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/vitals/case/<int:case_id>/complete', methods=['GET'])
def get_vitals_complete(case_id: int):
    """Obtiene TODOS los vitales disponibles: HR + Presiones + ETCO2"""
    try:
        from .data_loader import get_vitals_complete
        
        # Validar case_id
        if case_id not in [2, 3, 4, 5]:
            return jsonify({'error': f'Caso {case_id} no disponible'}), 404
        
        vitals = get_vitals_complete(case_id, time_limit=TIME_LIMIT)
        
        return jsonify({
            'case_id': case_id,
            'data': vitals
        }), 200
        
    except Exception as e:
        logger.error(f"Error en get_vitals_complete: {str(e)}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/eeg/spectrogram/<int:case_id>', methods=['GET'])
def get_eeg_spectrogram(case_id: int):
    """
    Obtiene espectrograma EEG con análisis de bandas de frecuencia.
    Parámetro opcional: time_limit (segundos, defecto 700)
    """
    try:
        from .data_loader import get_eeg_spectrogram
        
        # Obtener time_limit del parámetro de query
        time_limit = int(request.args.get('time_limit', TIME_LIMIT))
        
        spec_data = get_eeg_spectrogram(case_id, time_limit=time_limit)
        
        if spec_data is None:
            return jsonify({
                'case_id': case_id,
                'spectrogram': None,
                'message': 'Espectrograma EEG no disponible para este caso'
            }), 200
        
        return jsonify({
            'case_id': case_id,
            'spectrogram': spec_data,
            'time_limit': time_limit
        }), 200
        
    except Exception as e:
        logger.error(f"Error en get_eeg_spectrogram: {str(e)}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/orchestra/case/<int:case_id>/full', methods=['GET'])
def get_orchestra_full(case_id: int):
    """
    Obtiene datos completos de Orchestra (TCI) para un caso.
    - Propofol Ce (μg/ml)
    - Remifentanil Ce (ng/ml)
    Parámetro opcional: time_limit (segundos, defecto 700)
    """
    try:
        from .data_loader import get_orchestra_cached
        
        # Obtener time_limit del parámetro de query
        time_limit = int(request.args.get('time_limit', TIME_LIMIT))
        
        orchestra_data = get_orchestra_cached(case_id, time_limit=time_limit)
        
        if orchestra_data is None:
            return jsonify({
                'case_id': case_id,
                'orchestra': None,
                'message': 'Datos Orchestra no disponibles para este caso'
            }), 200
        
        return jsonify({
            'case_id': case_id,
            'orchestra': orchestra_data,
            'time_limit': time_limit
        }), 200
        
    except Exception as e:
        logger.error(f"Error en get_orchestra_full: {str(e)}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/patient/case/<int:case_id>', methods=['GET'])
def get_patient_info(case_id):
    """
    Obtiene información demográfica y clínica del paciente
    Incluye: edad, sexo, altura, peso, ASA, tipo de cirugía, etc.
    """
    try:
        import vitaldb
        
        # Obtener información clínica del caso
        clinical_info = {}
        
        try:
            # Cargar información del caso desde VitalDB
            # VitalDB provee información clínica a través de vitaldb.vital_recs
            df = vitaldb.vital_recs
            
            if df is not None and not df.empty:
                case_row = df[df['caseid'] == case_id]
                
                if not case_row.empty:
                    case_data = case_row.iloc[0]
                    
                    # Extraer información disponible
                    clinical_info = {
                        'case_id': case_id,
                        'age': int(case_data.get('age', 0)) if case_data.get('age') else None,
                        'sex': str(case_data.get('sex', 'N/A')) if case_data.get('sex') else 'N/A',
                        'height': float(case_data.get('height', 0)) if case_data.get('height') else None,
                        'weight': float(case_data.get('weight', 0)) if case_data.get('weight') else None,
                        'bmi': None,
                        'asa': str(case_data.get('asa', 'N/A')) if case_data.get('asa') else 'N/A',
                        'emop': str(case_data.get('emop', 'N/A')) if case_data.get('emop') else 'N/A',
                        'optype': str(case_data.get('optype', 'N/A')) if case_data.get('optype') else 'N/A',
                        'opname': str(case_data.get('opname', 'N/A')) if case_data.get('opname') else 'N/A',
                        'department': str(case_data.get('department', 'N/A')) if case_data.get('department') else 'N/A',
                        'approach': str(case_data.get('approach', 'N/A')) if case_data.get('approach') else 'N/A',
                        'position': str(case_data.get('position', 'N/A')) if case_data.get('position') else 'N/A',
                        'preop_dm': bool(case_data.get('preop_dm', False)) if case_data.get('preop_dm') is not None else False,
                        'preop_htn': bool(case_data.get('preop_htn', False)) if case_data.get('preop_htn') is not None else False,
                        'preop_pvd': bool(case_data.get('preop_pvd', False)) if case_data.get('preop_pvd') is not None else False
                    }
                    
                    # Calcular BMI si altura y peso están disponibles
                    if clinical_info['height'] and clinical_info['weight'] and clinical_info['height'] > 0:
                        height_m = clinical_info['height'] / 100  # convertir cm a metros
                        clinical_info['bmi'] = round(clinical_info['weight'] / (height_m ** 2), 1)
                    
                    logger.info(f"Información clínica obtenida para caso {case_id}")
                    return jsonify({
                        'success': True,
                        'case_id': case_id,
                        'patient_info': clinical_info
                    }), 200
                else:
                    logger.warning(f"No se encontró información clínica para caso {case_id}")
                    return jsonify({
                        'success': False,
                        'case_id': case_id,
                        'message': 'Información clínica no disponible para este caso',
                        'patient_info': {'case_id': case_id}
                    }), 200
            else:
                logger.warning("No se pudo cargar la base de datos clínica de VitalDB")
                return jsonify({
                    'success': False,
                    'case_id': case_id,
                    'message': 'Base de datos clínica no disponible',
                    'patient_info': {'case_id': case_id}
                }), 200
                
        except Exception as e:
            logger.error(f"Error al obtener información clínica: {str(e)}")
            return jsonify({
                'success': False,
                'case_id': case_id,
                'message': f'Error: {str(e)}',
                'patient_info': {'case_id': case_id}
            }), 200
            
    except Exception as e:
        logger.error(f"Error en get_patient_info: {str(e)}")
        return jsonify({'error': str(e)}), 500

