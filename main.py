"""
VHelicopters - Sistema de Monitoreo Meteorológico
Versión 2.0 - Refactorizada y Optimizada

Sistema automatizado para recolección y distribución de:
- Imágenes satelitales de Costa Rica
- Cámaras en vivo de volcanes
- Reportes METAR de aeropuertos
- Vista del aeropuerto de Cóbano
"""

import os
import sys
import time
import base64
import asyncio
import requests
import imageio
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Optional

from bs4 import BeautifulSoup
from urllib.parse import urljoin

from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException, WebDriverException

# Importar utilidades
from utils import (
    Config,
    system_logger,
    get_task_logger,
    send_photo_sync,
    send_message_sync,
    send_video_async,
    send_error_alert,
    send_health_check,
    send_daily_summary,
    selenium_helper,
    SATELLITE_MAPS,
    CAMERAS,
    AIRPORTS,
)

# Loggers específicos por tarea
logger_sat = get_task_logger("satellite")
logger_cobano = get_task_logger("cobano")
logger_cameras = get_task_logger("cameras")


# ==============================================================================
# ESTADÍSTICAS GLOBALES
# ==============================================================================

class Statistics:
    """Contenedor de estadísticas de ejecución."""
    
    def __init__(self):
        self.reset_daily()
    
    def reset_daily(self):
        """Reinicia las estadísticas diarias."""
        self.satellite_videos = 0
        self.cameras = 0
        self.metar = 0
        self.cobano = 0
        self.errors = 0
        self.successful_runs = 0
        self.last_reset = datetime.now()
    
    def to_dict(self) -> dict:
        """Convierte las estadísticas a diccionario."""
        return {
            'satellite_videos': self.satellite_videos,
            'cameras': self.cameras,
            'metar': self.metar,
            'cobano': self.cobano,
            'errors': self.errors,
            'successful_runs': self.successful_runs,
        }


stats = Statistics()


# ==============================================================================
# GESTIÓN DE ARCHIVOS TEMPORALES
# ==============================================================================

def cleanup_temp_files(pattern: str = "*"):
    """
    Limpia archivos temporales para evitar llenado de disco.
    
    Args:
        pattern: Patrón de archivos a eliminar (default: todos)
    """
    temp_extensions = ['.gif', '.mp4', '.png', '.tmp']
    current_dir = Path(".")
    
    files_deleted = 0
    for ext in temp_extensions:
        for file in current_dir.glob(f"{pattern}{ext}"):
            try:
                file.unlink()
                files_deleted += 1
                system_logger.debug(f"Archivo temporal eliminado: {file}")
            except Exception as e:
                system_logger.warning(f"No se pudo eliminar {file}: {e}")
    
    if files_deleted > 0:
        system_logger.info(f"🧹 {files_deleted} archivos temporales limpiados")


# ==============================================================================
# TAREA 1: IMÁGENES SATELITALES
# ==============================================================================

def task_satellite_images() -> bool:
    """
    Descarga y procesa imágenes satelitales de Costa Rica.
    
    Returns:
        True si la tarea se completó exitosamente
    """
    logger_sat.info("=" * 60)
    logger_sat.info("INICIANDO: Imágenes Satelitales")
    logger_sat.info("=" * 60)
    
    driver = None
    success = True
    
    try:
        driver = selenium_helper.get_driver()
        
        for map_data in SATELLITE_MAPS:
            gif_path = f"{map_data['output_filename']}.gif"
            video_path = f"{map_data['output_filename']}.mp4"
            error_path = f"error_{map_data['output_filename']}.png"
            
            try:
                logger_sat.info(f"📡 Procesando: {map_data['caption']}")
                
                # Navegar a la página
                driver.get(Config.SATELLITE_URL)
                
                # Buscar y hacer clic en el mapa específico
                map_link_xpath = (
                    f"//h3[text()='{map_data['link_text']}']/following-sibling::a[1]"
                )
                map_element = selenium_helper.wait_for_element(
                    driver, By.XPATH, map_link_xpath, timeout=20
                )
                selenium_helper.safe_click(driver, map_element)
                
                # Esperar y hacer clic en "Download Loop"
                download_button = selenium_helper.wait_for_element(
                    driver, By.ID, "downloadLoop", timeout=30, condition="clickable"
                )
                download_button.click()
                
                # Esperar a que se cargue el GIF
                logger_sat.info("Esperando GIF...")
                gif_element = selenium_helper.wait_for_element(
                    driver,
                    By.XPATH,
                    "//div[@id='animatedGifWrapper']/img[starts-with(@src, 'data:image/gif;base64,')]",
                    timeout=Config.SELENIUM_TIMEOUT
                )
                
                # Extraer y decodificar el GIF
                base64_src = gif_element.get_attribute("src")
                base64_data = base64_src.split(",", 1)[1]
                
                with open(gif_path, "wb") as f:
                    f.write(base64.b64decode(base64_data))
                logger_sat.info(f"✅ GIF descargado: {gif_path}")
                
                # Convertir GIF a MP4
                logger_sat.info("🎬 Convirtiendo a MP4...")
                with imageio.get_reader(gif_path) as reader:
                    with imageio.get_writer(
                        video_path,
                        format="FFMPEG",
                        mode="I",
                        fps=10,
                        codec="libx264"
                    ) as writer:
                        for frame in reader:
                            writer.append_data(frame)
                logger_sat.info(f"✅ Video creado: {video_path}")
                
                # Enviar a Telegram
                asyncio.run(send_video_async(video_path, map_data["caption"]))
                stats.satellite_videos += 1
                
                # Limpiar archivos de este mapa
                for file_path in [gif_path, video_path, error_path]:
                    if Path(file_path).exists():
                        Path(file_path).unlink()
                
            except TimeoutException:
                logger_sat.error(f"❌ Timeout en: {map_data['caption']}")
                if driver:
                    selenium_helper.take_screenshot(driver, error_path)
                stats.errors += 1
                success = False
                
            except Exception as e:
                logger_sat.error(f"❌ Error en {map_data['caption']}: {e}")
                if driver:
                    selenium_helper.take_screenshot(driver, error_path)
                stats.errors += 1
                success = False
    
    except Exception as e:
        logger_sat.error(f"❌ Error crítico en tarea satelital: {e}")
        send_error_alert("Imágenes Satelitales", e)
        success = False
    
    finally:
        if driver:
            selenium_helper.release_driver()
        cleanup_temp_files("cr_*")
    
    logger_sat.info("FINALIZADA: Imágenes Satelitales")
    return success


# ==============================================================================
# TAREA 2: IMAGEN CÓBANO
# ==============================================================================

def task_cobano_screenshot() -> bool:
    """
    Captura screenshot del aeropuerto de Cóbano.
    
    Returns:
        True si la tarea se completó exitosamente
    """
    logger_cobano.info("=" * 60)
    logger_cobano.info("INICIANDO: Imagen Cóbano")
    logger_cobano.info("=" * 60)
    
    driver = None
    success = True
    
    try:
        driver = selenium_helper.get_driver()
        
        logger_cobano.info(f"Navegando a: {Config.COBANO_URL}")
        driver.get(Config.COBANO_URL)
        
        # Cambiar al iframe
        logger_cobano.info("Cambiando al iframe de la cámara...")
        iframe = selenium_helper.wait_for_element(
            driver,
            By.XPATH,
            "//iframe[contains(@src, 'skylinewebcams')]",
            timeout=15
        )
        driver.switch_to.frame(iframe)
        
        # Hacer clic en Play
        logger_cobano.info("Haciendo clic en Play...")
        play_button = selenium_helper.wait_for_element(
            driver,
            By.CSS_SELECTOR,
            "div.player-poster.clickable",
            timeout=15,
            condition="clickable"
        )
        selenium_helper.safe_click(driver, play_button)
        
        # Esperar a que el video cargue
        logger_cobano.info(f"Esperando {Config.VIDEO_LOAD_WAIT}s a que cargue el video...")
        time.sleep(Config.VIDEO_LOAD_WAIT)
        
        # Tomar screenshot del elemento de video
        logger_cobano.info("Tomando screenshot...")
        video_element = selenium_helper.wait_for_element(
            driver,
            By.CSS_SELECTOR,
            "video[data-html5-video]",
            timeout=15,
            condition="visible"
        )
        
        screenshot_bytes = video_element.screenshot_as_png
        
        # Enviar a Telegram
        send_photo_sync(screenshot_bytes, caption="🛬 Aeropuerto de Cóbano")
        stats.cobano += 1
        
        logger_cobano.info("✅ Screenshot enviado exitosamente")
        
    except Exception as e:
        logger_cobano.error(f"❌ Error en captura Cóbano: {e}")
        send_error_alert("Imagen Cóbano", e)
        stats.errors += 1
        success = False
    
    finally:
        if driver:
            # Volver al contenido principal
            try:
                driver.switch_to.default_content()
            except:
                pass
            selenium_helper.release_driver()
    
    logger_cobano.info("FINALIZADA: Imagen Cóbano")
    return success


# ==============================================================================
# TAREA 3: CÁMARAS Y METAR
# ==============================================================================

def task_cameras_and_metar() -> bool:
    """
    Captura imágenes de cámaras y obtiene reportes METAR.
    
    Returns:
        True si la tarea se completó exitosamente
    """
    logger_cameras.info("=" * 60)
    logger_cameras.info("INICIANDO: Cámaras y METAR")
    logger_cameras.info("=" * 60)
    
    success = True
    cameras_success = 0
    cameras_failed = 0
    
    # Sub-tarea: Procesar cámaras
    logger_cameras.info(f"📸 Procesando {len(CAMERAS)} cámaras...")
    
    for camera in CAMERAS:
        try:
            logger_cameras.info(f"Procesando: {camera['name']}")
            
            # Obtener página de la cámara
            page_response = requests.get(
                camera["page_url"],
                timeout=Config.HTTP_TIMEOUT
            )
            page_response.raise_for_status()
            
            # Parsear HTML
            soup = BeautifulSoup(page_response.content, "lxml")
            img_tag = soup.find("img", id=camera["image_id"])
            
            if not img_tag:
                logger_cameras.warning(
                    f"⚠️ No se encontró imagen para {camera['name']}"
                )
                cameras_failed += 1
                continue
            
            # Obtener URL completa de la imagen
            img_src = img_tag.get("src")
            full_img_url = urljoin(
                camera.get("base_url", camera["page_url"]),
                img_src
            )
            
            # Descargar imagen
            img_response = requests.get(full_img_url, timeout=Config.HTTP_TIMEOUT)
            img_response.raise_for_status()
            
            # Enviar a Telegram
            send_photo_sync(img_response.content, caption=camera["name"])
            cameras_success += 1
            stats.cameras += 1
            
            # Pequeña pausa entre cámaras
            time.sleep(2)
            
        except requests.exceptions.Timeout:
            logger_cameras.warning(f"⏱️ Timeout en {camera['name']}")
            cameras_failed += 1
            stats.errors += 1
            
        except Exception as e:
            logger_cameras.warning(f"⚠️ Error en {camera['name']}: {e}")
            cameras_failed += 1
            stats.errors += 1
            continue
    
    logger_cameras.info(
        f"Cámaras completadas: {cameras_success} exitosas, {cameras_failed} fallidas"
    )
    
    # Sub-tarea: Procesar METAR
    logger_cameras.info("🌤️ Procesando reportes METAR...")
    
    try:
        icaos = ",".join(AIRPORTS.keys())
        metar_url = f"{Config.METAR_API_URL}?ids={icaos}&format=json"
        
        response = requests.get(metar_url, timeout=Config.HTTP_TIMEOUT)
        response.raise_for_status()
        metar_data = response.json()
        
        if not metar_data:
            logger_cameras.warning("⚠️ No se recibieron datos METAR")
        else:
            # Formatear mensaje
            message_parts = ["<b>🛰️ Reportes METAR</b>\n"]
            
            for report in metar_data:
                icao = report.get("icaoId")
                raw_text = report.get("rawOb")
                airport_name = AIRPORTS.get(icao, icao)
                
                message_parts.append(
                    f"\n<b>{airport_name} ({icao})</b>\n"
                    f"<code>{raw_text}</code>"
                )
            
            final_message = "\n".join(message_parts)
            send_message_sync(final_message)
            stats.metar += len(metar_data)
            
            logger_cameras.info(f"✅ {len(metar_data)} reportes METAR enviados")
            
    except Exception as e:
        logger_cameras.error(f"❌ Error en METAR: {e}")
        stats.errors += 1
        success = False
    
    logger_cameras.info("FINALIZADA: Cámaras y METAR")
    return success and (cameras_failed == 0)


# ==============================================================================
# SCHEDULER Y CONTROL DE HORARIO
# ==============================================================================

def is_within_operating_hours() -> bool:
    """
    Verifica si estamos dentro del horario de operación.
    
    Returns:
        True si estamos en horario operativo
    """
    now = datetime.now()
    current_hour = now.hour
    
    return Config.START_HOUR <= current_hour < Config.END_HOUR


def get_next_execution_time() -> datetime:
    """
    Calcula el próximo tiempo de ejecución.
    
    Returns:
        Datetime del próximo ciclo
    """
    now = datetime.now()
    next_time = now + timedelta(minutes=Config.EXECUTION_INTERVAL_MINUTES)
    
    # Si el próximo ciclo está fuera de horario, programar para mañana
    if next_time.hour >= Config.END_HOUR:
        tomorrow = now + timedelta(days=1)
        next_time = tomorrow.replace(
            hour=Config.START_HOUR,
            minute=0,
            second=0,
            microsecond=0
        )
    
    return next_time


def execute_all_tasks() -> None:
    """Ejecuta todas las tareas en secuencia."""
    
    system_logger.info("🚀 INICIANDO CICLO DE EJECUCIÓN")
    system_logger.info("=" * 80)
    
    start_time = time.time()
    
    try:
        # Tarea 1: Imágenes Satelitales
        success1 = task_satellite_images()
        
        # Tarea 2: Imagen Cóbano
        success2 = task_cobano_screenshot()
        
        # Tarea 3: Cámaras y METAR
        success3 = task_cameras_and_metar()
        
        # Determinar éxito general
        if success1 and success2 and success3:
            stats.successful_runs += 1
            system_logger.info("✅ CICLO COMPLETADO EXITOSAMENTE")
        else:
            system_logger.warning("⚠️ CICLO COMPLETADO CON ERRORES")
    
    except Exception as e:
        system_logger.error(f"❌ ERROR CRÍTICO EN CICLO: {e}")
        send_error_alert("Ciclo de ejecución", e)
        stats.errors += 1
    
    finally:
        # Limpiar cualquier archivo temporal restante
        cleanup_temp_files()
        
        # Cerrar Selenium si quedó abierto
        selenium_helper.quit_driver()
        
        elapsed = time.time() - start_time
        system_logger.info(f"⏱️ Tiempo de ejecución: {elapsed:.1f}s")
        system_logger.info("=" * 80)


def main_loop() -> None:
    """Loop principal del scheduler."""
    
    system_logger.info("🚁 VHelicopters iniciado")
    system_logger.info(f"Horario: {Config.START_HOUR}:00 - {Config.END_HOUR}:00")
    system_logger.info(f"Intervalo: cada {Config.EXECUTION_INTERVAL_MINUTES} minutos")
    
    # Enviar health check al inicio
    send_health_check()
    
    # Fecha del último resumen enviado
    last_summary_date = datetime.now().date()
    
    while True:
        try:
            now = datetime.now()
            
            # Verificar si es un nuevo día para resetear estadísticas
            if now.date() != last_summary_date:
                # Enviar resumen del día anterior
                send_daily_summary(stats.to_dict())
                
                # Resetear estadísticas
                stats.reset_daily()
                last_summary_date = now.date()
                
                system_logger.info("📊 Estadísticas diarias reseteadas")
            
            # Verificar si estamos en horario operativo
            if is_within_operating_hours():
                execute_all_tasks()
                
                # Calcular próxima ejecución
                next_exec = get_next_execution_time()
                wait_seconds = (next_exec - datetime.now()).total_seconds()
                
                system_logger.info(
                    f"⏰ Próxima ejecución: {next_exec.strftime('%H:%M:%S')} "
                    f"(en {int(wait_seconds/60)} minutos)"
                )
                time.sleep(max(1, wait_seconds))
            
            else:
                # Fuera de horario - esperar hasta mañana
                next_start = datetime.now().replace(
                    hour=Config.START_HOUR,
                    minute=0,
                    second=0,
                    microsecond=0
                )
                
                if datetime.now().hour >= Config.END_HOUR:
                    next_start += timedelta(days=1)
                
                wait_seconds = (next_start - datetime.now()).total_seconds()
                
                system_logger.info(
                    f"😴 Fuera de horario operativo. "
                    f"Próximo inicio: {next_start.strftime('%Y-%m-%d %H:%M:%S')}"
                )
                time.sleep(max(60, wait_seconds))  # Mínimo 1 minuto
        
        except KeyboardInterrupt:
            system_logger.info("⚠️ Interrupción manual detectada")
            break
        
        except Exception as e:
            system_logger.error(f"❌ Error en loop principal: {e}")
            send_error_alert("Loop principal", e)
            time.sleep(60)  # Esperar 1 minuto antes de reintentar


# ==============================================================================
# PUNTO DE ENTRADA
# ==============================================================================

if __name__ == "__main__":
    try:
        # Validar configuración
        Config.validate_and_load()
        
        # Configurar logger con nivel de config
        from utils.logger import setup_logger
        setup_logger(level=Config.LOG_LEVEL)
        
        # Iniciar loop principal
        main_loop()
    
    except KeyboardInterrupt:
        system_logger.info("👋 VHelicopters detenido manualmente")
        selenium_helper.quit_driver()
        sys.exit(0)
    
    except Exception as e:
        system_logger.critical(f"💥 Error fatal: {e}")
        send_error_alert("Sistema", e)
        selenium_helper.quit_driver()
        sys.exit(1)
