"""
Configuración centralizada de la aplicación
"""

# Configuración de presión arterial
PRESSURE_CONFIGS = {
    'sbp': {'mean': 120, 'sd': 10},  # SBP: 110-130 mmHg
    'dbp': {'mean': 80, 'sd': 8},    # DBP: 72-88 mmHg
    'mbp': {'mean': 93, 'sd': 7}     # MBP: 86-100 mmHg
}

# Opciones de señales de presión en orden de preferencia
# (Sin HR - se carga por separado)
PRESSURE_SIGNAL_OPTIONS = [
    {
        'sbp': 'Solar8000/NIBP_SBP',
        'dbp': 'Solar8000/NIBP_DBP',
        'mbp': 'Solar8000/NIBP_MBP',
        'name': 'NIBP (No-Invasiva)'
    },
    {
        'sbp': 'Solar8000/ART_SBP',
        'dbp': 'Solar8000/ART_DBP',
        'mbp': 'Solar8000/ART_MBP',
        'name': 'ART Solar8000 (Invasiva)'
    },
    {
        'sbp': 'SNUADC/ART',
        'dbp': 'Solar8000/ART_DBP',
        'mbp': 'Solar8000/ART_MBP',
        'name': 'SNUADC/ART'
    },
    {
        'sbp': None,
        'dbp': None,
        'mbp': 'EV1000/ART_MBP',
        'name': 'EV1000'
    }
]

# Parámetros de tiempo
TIME_LIMIT = 700  # segundos
HR_SIGNAL = 'Solar8000/HR'

# Señales BIS (Índice Bispectral para monitoreo de consciencia)
BIS_SIGNALS = [
    'BIS/BIS',
    'BIS/EEG1_WAV',
    'BIS/EEG2_WAV',
    'BIS/EMG',
    'BIS/SEF',
    'BIS/SQI',
    'BIS/SR'
]

# Configuración de BIS
BIS_CONFIGS = {
    'BIS/BIS': {'mean': 50, 'sd': 15, 'label': 'BIS (0-100)', 'range': [0, 100]},
    'BIS/EEG1_WAV': {'mean': 0, 'sd': 50, 'label': 'EEG1 (µV)'},
    'BIS/EEG2_WAV': {'mean': 0, 'sd': 50, 'label': 'EEG2 (µV)'},
    'BIS/EMG': {'mean': 30, 'sd': 20, 'label': 'EMG (dB)'},
    'BIS/SEF': {'mean': 10, 'sd': 5, 'label': 'SEF (Hz)'},
    'BIS/SQI': {'mean': 80, 'sd': 15, 'label': 'SQI (%)'},
    'BIS/SR': {'mean': 15, 'sd': 10, 'label': 'SR (%)'}
}

# Configuración de ETCO2 (dióxido de carbono exhalado)
ETCO2_CONFIGS = {
    'etco2': {'mean': 40, 'sd': 5}  # ETCO2: 35-45 mmHg (normal)
}

# Bandas de frecuencia EEG (Análisis Espectral)
EEG_BANDS = {
    'delta': {'freq_range': [1, 3], 'label': 'Delta (1-3 Hz)', 'color': '#ef4444'},      # Rojo
    'theta': {'freq_range': [3.5, 7.5], 'label': 'Theta (3.5-7.5 Hz)', 'color': '#f59e0b'},  # Naranja
    'alfa': {'freq_range': [8, 13], 'label': 'Alfa (8-13 Hz)', 'color': '#10b981'},   # Verde
    'beta': {'freq_range': [12, 33], 'label': 'Beta (12-33 Hz)', 'color': '#06b6d4'}, # Cian
    'gamma': {'freq_range': [25, 100], 'label': 'Gamma (25-100 Hz)', 'color': '#8b5cf6'}  # Púrpura
}

# Opciones de señales de ETCO2 en orden de preferencia
ETCO2_SIGNAL_OPTIONS = [
    {
        'signals': ['Solar8000/ETCO2'],
        'etco2': 'Solar8000/ETCO2'
    },
    {
        'signals': ['Primus/ETCO2'],
        'etco2': 'Primus/ETCO2'
    }
]

# Señales de Anestesia (Orchestra - TCI = Target-Controlled Infusion)
ANESTHESIA_SIGNALS = [
    'Orchestra/PPF20_CE',   # Propofol concentración efectiva (µg/ml)
    'Orchestra/RFTN20_CE',  # Remifentanil concentración efectiva (ng/ml)
    'Orchestra/RFTN50_CE'   # Remifentanil concentración efectiva alternativa
]

# Configuración de señales de anestesia
ANESTHESIA_CONFIGS = {
    'Orchestra/PPF20_CE': {
        'mean': 2.5, 
        'sd': 1.0, 
        'label': 'Propofol CE (µg/ml)', 
        'range': [0, 6],
        'color': '#3b82f6'  # Azul
    },
    'Orchestra/RFTN20_CE': {
        'mean': 3.0, 
        'sd': 1.5, 
        'label': 'Remifentanil CE (ng/ml)', 
        'range': [0, 8],
        'color': '#8b5cf6'  # Púrpura
    },
    'Orchestra/RFTN50_CE': {
        'mean': 3.0, 
        'sd': 1.5, 
        'label': 'Remifentanil CE (ng/ml)', 
        'range': [0, 8],
        'color': '#a855f7'  # Púrpura claro
    }
}

# Opciones de señales de anestesia en orden de preferencia
ANESTHESIA_SIGNAL_OPTIONS = [
    {
        'ppf': 'Orchestra/PPF20_CE',
        'rftn': 'Orchestra/RFTN20_CE',
        'name': 'Orchestra TCI (20)'
    },
    {
        'ppf': 'Orchestra/PPF20_CE',
        'rftn': 'Orchestra/RFTN50_CE',
        'name': 'Orchestra TCI (50)'
    },
    {
        'ppf': 'Orchestra/PPF20_CE',
        'rftn': None,
        'name': 'Solo Propofol'
    }
]

# Colores
COLORS = {
    'hr': '#667eea',
    'pressure': '#ff6b6b',
    'etco2': '#ffd700',  # Dorado para ETCO2
    'bis': '#00d084',    # Verde para BIS
    'eeg1': '#8b5cf6',   # Púrpura para EEG1
    'eeg2': '#ec4899',   # Rosa para EEG2
    'emg': '#f59e0b',    # Naranja para EMG
    'sef': '#06b6d4',    # Cian para SEF
    'sqi': '#10b981',    # Verde oscuro para SQI
    'sr': '#ef4444',     # Rojo para SR
    'sbp_ref': 'rgba(34, 139, 34, 0.1)',
    'dbp_ref': 'rgba(65, 105, 225, 0.1)',
    'mbp_ref': 'rgba(255, 140, 0, 0.1)',
    'etco2_ref': 'rgba(255, 215, 0, 0.1)'  # Dorado transparente
}

# Puerto del servidor
PORT = 6700
DEBUG = False
