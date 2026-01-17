"""
Configuración centralizada del sistema VHelicopters.
Valida y proporciona acceso a todas las variables de configuración.
"""

import os
import sys
from typing import Optional
from dotenv import load_dotenv
from utils.logger import system_logger

# Cargar variables de entorno
load_dotenv()


class ConfigError(Exception):
    """Error de configuración."""
    pass


class Config:
    """Configuración centralizada del sistema."""
    
    # Telegram
    TELEGRAM_BOT_TOKEN: str
    TELEGRAM_CHAT_ID: str
    
    # Zona horaria y horario
    TIMEZONE: str = "America/Costa_Rica"
    START_HOUR: int = 6
    END_HOUR: int = 18
    
    # Ejecución
    EXECUTION_INTERVAL_MINUTES: int = 60
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    # URLs de fuentes
    SATELLITE_URL: str = "https://rammb.cira.colostate.edu/ramsdis/online/rmtc.asp#Central_and_South_America"
    COBANO_URL: str = "https://www.cobanoairport.com/camara-2/"
    METAR_API_URL: str = "https://aviationweather.gov/api/data/metar"
    
    # Timeouts (segundos)
    HTTP_TIMEOUT: int = 30
    SELENIUM_TIMEOUT: int = 90
    VIDEO_LOAD_WAIT: int = 15
    
    # Selenium
    SELENIUM_HEADLESS: bool = True
    SELENIUM_NO_SANDBOX: bool = True
    
    # Retry logic
    MAX_RETRIES: int = 3
    RETRY_DELAY: int = 5
    
    @classmethod
    def validate_and_load(cls) -> None:
        """
        Valida que todas las variables requeridas estén presentes.
        Lanza ConfigError si falta alguna variable crítica.
        """
        system_logger.info("Validando configuración...")
        
        # Variables requeridas
        required_vars = {
            'TELEGRAM_BOT_TOKEN': 'Token del bot de Telegram',
            'TELEGRAM_CHAT_ID': 'ID del chat de Telegram',
        }
        
        missing_vars = []
        for var_name, description in required_vars.items():
            value = os.getenv(var_name)
            if not value:
                missing_vars.append(f"  - {var_name}: {description}")
            else:
                setattr(cls, var_name, value)
        
        if missing_vars:
            error_msg = (
                "❌ FALTAN VARIABLES DE ENTORNO REQUERIDAS:\n" +
                "\n".join(missing_vars) +
                "\n\nCrea un archivo .env basado en .env.example"
            )
            system_logger.critical(error_msg)
            raise ConfigError(error_msg)
        
        # Variables opcionales con defaults
        cls.TIMEZONE = os.getenv('TZ', cls.TIMEZONE)
        cls.START_HOUR = int(os.getenv('START_HOUR', cls.START_HOUR))
        cls.END_HOUR = int(os.getenv('END_HOUR', cls.END_HOUR))
        cls.EXECUTION_INTERVAL_MINUTES = int(os.getenv('EXECUTION_INTERVAL_MINUTES', cls.EXECUTION_INTERVAL_MINUTES))
        cls.LOG_LEVEL = os.getenv('LOG_LEVEL', cls.LOG_LEVEL).upper()
        
        # Validaciones lógicas
        if cls.START_HOUR >= cls.END_HOUR:
            raise ConfigError("START_HOUR debe ser menor que END_HOUR")
        
        if not (0 <= cls.START_HOUR <= 23) or not (0 <= cls.END_HOUR <= 23):
            raise ConfigError("Las horas deben estar entre 0 y 23")
        
        if cls.EXECUTION_INTERVAL_MINUTES < 1:
            raise ConfigError("EXECUTION_INTERVAL_MINUTES debe ser al menos 1")
        
        system_logger.info("✅ Configuración validada exitosamente")
        system_logger.info(f"   Horario: {cls.START_HOUR}:00 - {cls.END_HOUR}:00")
        system_logger.info(f"   Intervalo: cada {cls.EXECUTION_INTERVAL_MINUTES} minutos")
        system_logger.info(f"   Zona horaria: {cls.TIMEZONE}")
    
    @classmethod
    def get_masked_token(cls) -> str:
        """Retorna el token de Telegram parcialmente oculto para logs."""
        if not hasattr(cls, 'TELEGRAM_BOT_TOKEN'):
            return "***NOT_SET***"
        token = cls.TELEGRAM_BOT_TOKEN
        if len(token) < 10:
            return "***INVALID***"
        return f"{token[:8]}...{token[-4:]}"


# Mapas satelitales a procesar
SATELLITE_MAPS = [
    {
        "link_text": "Costa Rica 1 km Visible",
        "output_filename": "cr_vis1",
        "caption": "🛰️ Video Satelital: Costa Rica 1km Visible",
    },
    {
        "link_text": "Costa Rica 2 km Visible",
        "output_filename": "cr_vis2",
        "caption": "🛰️ Video Satelital: Costa Rica 2km Visible",
    },
    {
        "link_text": "Costa Rica 2 km Short Wave - IR2",
        "output_filename": "cr_ir2",
        "caption": "🛰️ Video Satelital: Costa Rica 2km Infrarrojo Corto",
    },
    {
        "link_text": "Costa Rica 2 km Thermal Infrared - IR4",
        "output_filename": "cr_ir4",
        "caption": "🛰️ Video Satelital: Costa Rica 2km Infrarrojo Térmico",
    },
]

# Cámaras a monitorear
CAMERAS = [
    {
        "name": "📍 Cartago",
        "page_url": "https://cartagoenvivo.com/",
        "image_id": "liveImage",
    },
    {
        "name": "🌋 Volcán Turrialba",
        "page_url": "https://www.ovsicori.una.ac.cr/index.php/vulcanologia/camara-volcanes-2/camara-v-turrialba",
        "base_url": "https://www.ovsicori.una.ac.cr",
        "image_id": "camara",
    },
    {
        "name": "🌋 Volcán Irazú",
        "page_url": "https://www.ovsicori.una.ac.cr/index.php/vulcanologia/camara-volcanes-2/camara-2-v-turrialba",
        "base_url": "https://www.ovsicori.una.ac.cr",
        "image_id": "camara",
    },
    {
        "name": "🌋 Poás Cráter",
        "page_url": "https://www.ovsicori.una.ac.cr/index.php/vulcanologia/camara-volcanes-2/camara-crater-v-poas",
        "base_url": "https://www.ovsicori.una.ac.cr",
        "image_id": "camara",
    },
    {
        "name": "🌋 Poás SO del Cráter",
        "page_url": "https://www.ovsicori.una.ac.cr/index.php/vulcanologia/camara-volcanes-2/camara-v-poas-so-del-crater",
        "base_url": "https://www.ovsicori.una.ac.cr",
        "image_id": "camara",
    },
    {
        "name": "🌋 Poás Chahuites",
        "page_url": "https://www.ovsicori.una.ac.cr/index.php/vulcanologia/camara-volcanes-2/camara-v-poas-chahuites",
        "base_url": "https://www.ovsicori.una.ac.cr",
        "image_id": "camara",
    },
    {
        "name": "🌋 Rincón Sensoria",
        "page_url": "https://www.ovsicori.una.ac.cr/index.php/vulcanologia/camara-volcanes-2/rincon-de-la-vieja-sensoria2",
        "base_url": "https://www.ovsicori.una.ac.cr",
        "image_id": "camara",
    },
    {
        "name": "🌋 Rincón Curubandé",
        "page_url": "https://www.ovsicori.una.ac.cr/index.php/vulcanologia/camara-volcanes-2/camara-v-rincon-de-la-vieja-curubande",
        "base_url": "https://www.ovsicori.una.ac.cr",
        "image_id": "camara",
    },
    {
        "name": "🌋 Rincón Gavilán",
        "page_url": "https://www.ovsicori.una.ac.cr/index.php/vulcanologia/camara-volcanes-2/rincon-de-la-vieja-gavilan",
        "base_url": "https://www.ovsicori.una.ac.cr",
        "image_id": "camara",
    },
    {
        "name": "🌳 Reserva Karen Mogensen",
        "page_url": "https://www.forestepersempre.org/fps/progetti/CostaRica/webcam/Karen-webcam.html",
        "base_url": "https://www.forestepersempre.org",
        "image_id": "webcam",
    },
]

# Aeropuertos para METAR
AIRPORTS = {
    "MROC": "✈️ Juan Santamaría",
    "MRPV": "✈️ Tobías Bolaños (Pavas)",
    "MRLB": "✈️ Daniel Oduber (Liberia)",
}
