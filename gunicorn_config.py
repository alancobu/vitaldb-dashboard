# Configuración de Gunicorn para producción

# Número de trabajadores (ajusta según los núcleos de tu CPU)
workers = 4

# Tipo de trabajadores (asincrónicos para manejar múltiples solicitudes)
worker_class = 'uvicorn.workers.UvicornWorker'

# Dirección y puerto de escucha
bind = '0.0.0.0:8000'

# Nivel de logging
loglevel = 'info'

# Tiempo máximo de espera para solicitudes
timeout = 120

# Nombre del proceso
proc_name = 'vitaldb_server'

# Acceso a logs
accesslog = '-'  # Enviar logs de acceso a stdout
errorlog = '-'   # Enviar logs de errores a stdout