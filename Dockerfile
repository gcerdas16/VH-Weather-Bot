# ==============================================================
# VHelicopters - Dockerfile Optimizado
# ==============================================================
# Imagen base: Python 3.10 (balance entre estabilidad y features)
FROM python:3.10-slim

# Metadatos
LABEL maintainer="Gustavo Cerdas Campos"
LABEL description="VHelicopters - Sistema de Monitoreo Meteorológico"
LABEL version="2.0"

# Variables de entorno
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DEBIAN_FRONTEND=noninteractive

# Directorio de trabajo
WORKDIR /app

# ==============================================================
# INSTALACIÓN DE DEPENDENCIAS DEL SISTEMA
# ==============================================================

RUN apt-get update && apt-get install -y \
    # Herramientas básicas
    ca-certificates \
    curl \
    gnupg \
    unzip \
    wget \
    # FFmpeg para procesamiento de video
    ffmpeg \
    # Dependencias de Chrome
    fonts-liberation \
    libasound2 \
    libatk-bridge2.0-0 \
    libatk1.0-0 \
    libatspi2.0-0 \
    libcups2 \
    libdbus-1-3 \
    libdrm2 \
    libgbm1 \
    libgtk-3-0 \
    libnspr4 \
    libnss3 \
    libwayland-client0 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libxkbcommon0 \
    libxrandr2 \
    xdg-utils \
    --no-install-recommends \
    # Limpiar cache
    && rm -rf /var/lib/apt/lists/*

# ==============================================================
# INSTALACIÓN DE GOOGLE CHROME Y CHROMEDRIVER
# ==============================================================

# Agregar repositorio de Google Chrome
RUN curl -fsSL https://dl.google.com/linux/linux_signing_key.pub | gpg --dearmor -o /usr/share/keyrings/google-chrome-keyring.gpg \
    && echo "deb [arch=amd64 signed-by=/usr/share/keyrings/google-chrome-keyring.gpg] http://dl.google.com/linux/chrome/deb/ stable main" > /etc/apt/sources.list.d/google-chrome.list

# Instalar Google Chrome
RUN apt-get update \
    && apt-get install -y google-chrome-stable \
    && rm -rf /var/lib/apt/lists/*

# Instalar ChromeDriver compatible
RUN CHROME_VERSION=$(google-chrome --version | awk '{print $3}' | cut -d '.' -f 1) \
    && CHROMEDRIVER_VERSION=$(curl -sS "https://googlechromelabs.github.io/chrome-for-testing/LATEST_RELEASE_${CHROME_VERSION}") \
    && wget -q "https://storage.googleapis.com/chrome-for-testing-public/${CHROMEDRIVER_VERSION}/linux64/chromedriver-linux64.zip" \
    && unzip chromedriver-linux64.zip \
    && mv chromedriver-linux64/chromedriver /usr/local/bin/chromedriver \
    && chmod +x /usr/local/bin/chromedriver \
    && rm -rf chromedriver-linux64.zip chromedriver-linux64

# Verificar instalación
RUN google-chrome --version && chromedriver --version

# ==============================================================
# INSTALACIÓN DE DEPENDENCIAS DE PYTHON
# ==============================================================

# Copiar requirements primero (mejor cache de Docker)
COPY requirements.txt .

# Instalar dependencias de Python
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# ==============================================================
# COPIAR CÓDIGO DE LA APLICACIÓN
# ==============================================================

# Copiar todo el código
COPY . .

# Crear directorio para logs (opcional)
RUN mkdir -p /app/logs

# ==============================================================
# CONFIGURACIÓN FINAL
# ==============================================================

# Usuario no-root para seguridad (opcional pero recomendado)
RUN useradd -m -u 1000 vhelicopters \
    && chown -R vhelicopters:vhelicopters /app

USER vhelicopters

# Health check (Railway lo usará para monitorear)
HEALTHCHECK --interval=5m --timeout=30s --start-period=30s --retries=3 \
    CMD pgrep -f "python main.py" > /dev/null || exit 1

# ==============================================================
# COMANDO DE INICIO
# ==============================================================

CMD ["python", "-u", "main.py"]
