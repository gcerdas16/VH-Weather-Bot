"""
Utilidades para interacción con Telegram.
Incluye retry logic y manejo robusto de errores.
"""

import time
import requests
import telegram
import asyncio
from typing import Optional, BinaryIO
from pathlib import Path

from utils.logger import get_task_logger
from utils.config import Config

logger = get_task_logger("telegram")


class TelegramError(Exception):
    """Error en comunicación con Telegram."""
    pass


def retry_on_failure(max_retries: int = 3, delay: int = 5):
    """
    Decorador para reintentar funciones que fallan.
    
    Args:
        max_retries: Número máximo de reintentos
        delay: Segundos de espera entre reintentos
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(1, max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_retries:
                        logger.warning(
                            f"Intento {attempt}/{max_retries} falló: {e}. "
                            f"Reintentando en {delay}s..."
                        )
                        time.sleep(delay)
                    else:
                        logger.error(
                            f"Falló después de {max_retries} intentos: {e}"
                        )
            raise last_exception
        return wrapper
    return decorator


@retry_on_failure(max_retries=Config.MAX_RETRIES, delay=Config.RETRY_DELAY)
def send_photo_sync(image_bytes: bytes, caption: str = "") -> bool:
    """
    Envía una foto a Telegram usando requests (sync).
    
    Args:
        image_bytes: Bytes de la imagen
        caption: Texto descriptivo
    
    Returns:
        True si se envió exitosamente
    
    Raises:
        TelegramError: Si falla el envío
    """
    logger.info(f"Enviando foto: {caption[:50]}...")
    
    url = f"https://api.telegram.org/bot{Config.TELEGRAM_BOT_TOKEN}/sendPhoto"
    files = {"photo": ("image.jpg", image_bytes, "image/jpeg")}
    data = {"chat_id": Config.TELEGRAM_CHAT_ID, "caption": caption}
    
    try:
        response = requests.post(
            url, 
            files=files, 
            data=data, 
            timeout=Config.HTTP_TIMEOUT
        )
        response.raise_for_status()
        
        result = response.json()
        if result.get("ok"):
            logger.info(f"✅ Foto enviada: {caption[:50]}")
            return True
        else:
            raise TelegramError(f"Telegram API error: {result}")
            
    except requests.exceptions.Timeout:
        raise TelegramError("Timeout al enviar foto")
    except requests.exceptions.RequestException as e:
        raise TelegramError(f"Error de red: {e}")


@retry_on_failure(max_retries=Config.MAX_RETRIES, delay=Config.RETRY_DELAY)
def send_message_sync(text: str, parse_mode: str = "HTML") -> bool:
    """
    Envía un mensaje de texto a Telegram.
    
    Args:
        text: Contenido del mensaje
        parse_mode: Formato (HTML o Markdown)
    
    Returns:
        True si se envió exitosamente
    
    Raises:
        TelegramError: Si falla el envío
    """
    logger.info(f"Enviando mensaje: {text[:50]}...")
    
    url = f"https://api.telegram.org/bot{Config.TELEGRAM_BOT_TOKEN}/sendMessage"
    data = {
        "chat_id": Config.TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": parse_mode
    }
    
    try:
        response = requests.post(url, data=data, timeout=Config.HTTP_TIMEOUT)
        response.raise_for_status()
        
        result = response.json()
        if result.get("ok"):
            logger.info("✅ Mensaje enviado")
            return True
        else:
            raise TelegramError(f"Telegram API error: {result}")
            
    except requests.exceptions.Timeout:
        raise TelegramError("Timeout al enviar mensaje")
    except requests.exceptions.RequestException as e:
        raise TelegramError(f"Error de red: {e}")


async def send_video_async(video_path: str, caption: str = "") -> bool:
    """
    Envía un video a Telegram usando python-telegram-bot (async).
    
    Args:
        video_path: Ruta al archivo de video
        caption: Texto descriptivo
    
    Returns:
        True si se envió exitosamente
    
    Raises:
        TelegramError: Si falla el envío
    """
    logger.info(f"Enviando video: {caption[:50]}...")
    
    if not Path(video_path).exists():
        raise TelegramError(f"Video no encontrado: {video_path}")
    
    try:
        bot = telegram.Bot(token=Config.TELEGRAM_BOT_TOKEN)
        async with bot:
            with open(video_path, "rb") as video_file:
                await bot.send_video(
                    chat_id=Config.TELEGRAM_CHAT_ID,
                    video=video_file,
                    caption=caption,
                    connect_timeout=Config.HTTP_TIMEOUT,
                    read_timeout=Config.HTTP_TIMEOUT,
                )
        logger.info(f"✅ Video enviado: {caption[:50]}")
        return True
        
    except telegram.error.TimedOut:
        raise TelegramError("Timeout al enviar video")
    except Exception as e:
        raise TelegramError(f"Error al enviar video: {e}")


def send_error_alert(task_name: str, error: Exception) -> None:
    """
    Envía una alerta de error al chat de Telegram.
    No lanza excepciones para evitar recursión.
    
    Args:
        task_name: Nombre de la tarea que falló
        error: Excepción que ocurrió
    """
    try:
        message = (
            f"🚨 <b>ERROR EN VHELICOPTERS</b>\n\n"
            f"<b>Tarea:</b> {task_name}\n"
            f"<b>Error:</b> {type(error).__name__}\n"
            f"<b>Detalle:</b> {str(error)[:200]}\n\n"
            f"<i>Revisar logs para más información</i>"
        )
        send_message_sync(message)
    except Exception as e:
        logger.error(f"No se pudo enviar alerta de error: {e}")


def send_health_check() -> None:
    """
    Envía un mensaje de health check al inicio del día.
    """
    try:
        message = (
            f"✅ <b>VHelicopters Operacional</b>\n\n"
            f"Sistema iniciado y funcionando correctamente.\n"
            f"Horario: {Config.START_HOUR}:00 - {Config.END_HOUR}:00\n"
            f"Intervalo: cada {Config.EXECUTION_INTERVAL_MINUTES} min"
        )
        send_message_sync(message)
    except Exception as e:
        logger.error(f"No se pudo enviar health check: {e}")


def send_daily_summary(stats: dict) -> None:
    """
    Envía un resumen diario de operaciones.
    
    Args:
        stats: Diccionario con estadísticas del día
    """
    try:
        message = (
            f"📊 <b>Resumen Diario VHelicopters</b>\n\n"
            f"🛰️ Videos satelitales: {stats.get('satellite_videos', 0)}\n"
            f"📸 Cámaras capturadas: {stats.get('cameras', 0)}\n"
            f"🌤️ Reportes METAR: {stats.get('metar', 0)}\n"
            f"🛬 Screenshots Cóbano: {stats.get('cobano', 0)}\n\n"
            f"❌ Errores: {stats.get('errors', 0)}\n"
            f"✅ Ejecuciones exitosas: {stats.get('successful_runs', 0)}"
        )
        send_message_sync(message)
    except Exception as e:
        logger.error(f"No se pudo enviar resumen diario: {e}")
