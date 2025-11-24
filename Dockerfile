# Stage 1: Builder
FROM python:3.11-slim AS builder

WORKDIR /app

# Instalar uv
RUN pip install uv

# Copiar archivos de configuración
COPY pyproject.toml uv.lock* ./

# Crear venv y instalar dependencias
RUN uv venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
RUN uv pip install -e .

# Stage 2: Runtime
FROM python:3.11-slim

WORKDIR /app

# Copiar venv del builder
COPY --from=builder /opt/venv /opt/venv

# Copiar código de la aplicación
COPY . .

ENV PATH="/opt/venv/bin:$PATH"
ENV FLASK_APP=hr_api_server.py
ENV FLASK_ENV=production

# Puerto del servidor
EXPOSE 6700

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:6700/api/health')"

# Comando de inicio
CMD ["flask", "run", "--host=0.0.0.0"]
