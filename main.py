# main.py - SCRIPT UNIFICADO Y SECUENCIAL (VERSIÓN FINAL COMPLETA)

import os
import time
import base64
import imageio
import telegram
import asyncio
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from dotenv import load_dotenv

# Selenium imports
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

# --- 1. CONFIGURACIÓN GLOBAL ---
load_dotenv()
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# ==============================================================================
# SECCIÓN DE AYUDANTES (HELPERS)
# ==============================================================================


def setup_selenium_driver():
    """Configura el driver de Selenium para las tareas que lo necesiten."""
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("window-size=1280x1024")

    service = ChromeService()
    driver = webdriver.Chrome(service=service, options=options)
    print("WebDriver de Selenium configurado exitosamente.")
    return driver


def enviar_foto_telegram_requests(imagen_bytes, caption=""):
    """Envía una imagen (usando la librería requests) a Telegram."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("Error: Variables de entorno de Telegram no configuradas.")
        return

    print(f"Enviando foto '{caption}' a Telegram...")
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto"
    files = {"photo": ("image.jpg", imagen_bytes, "image/jpeg")}
    data = {"chat_id": TELEGRAM_CHAT_ID, "caption": caption}
    try:
        response = requests.post(url, files=files, data=data, timeout=30)
        response.raise_for_status()
        if response.json().get("ok"):
            print(f"¡Foto '{caption}' enviada con éxito!")
        else:
            print(f"Error en respuesta de Telegram para '{caption}': {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"Error de red al enviar foto a Telegram: {e}")


async def send_video_telegram_async(video_path, caption):
    """Envía un video (usando la librería python-telegram-bot) a Telegram."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("Error: Variables de entorno de Telegram no configuradas.")
        return
    try:
        print(f"Preparando para enviar '{caption}' por Telegram...")
        bot = telegram.Bot(token=TELEGRAM_BOT_TOKEN)
        async with bot:
            with open(video_path, "rb") as video_file:
                await bot.send_video(
                    chat_id=TELEGRAM_CHAT_ID,
                    video=video_file,
                    caption=caption,
                    connect_timeout=30,
                    read_timeout=30,
                )
        print("Video enviado a Telegram exitosamente.")
    except Exception as e:
        print(f"Error al enviar el video por Telegram: {e}")


# ==============================================================================
# TAREA 1: IMÁGENES SATELITALES (Usa Selenium)
# ==============================================================================
def tarea_imagen_satelital():
    print("\n--- INICIANDO TAREA 1: Imágenes Satelitales ---")

    INITIAL_URL = "https://rammb.cira.colostate.edu/ramsdis/online/rmtc.asp#Central_and_South_America"
    MAPS_TO_PROCESS = [
        {
            "link_text": "Costa Rica 1 km Visible",
            "output_filename": "cr_vis1",
            "caption": "Video: Costa Rica 1 km Visible",
        },
        {
            "link_text": "Costa Rica 2 km Visible",
            "output_filename": "cr_vis2",
            "caption": "Video: Costa Rica 2 km Visible",
        },
        {
            "link_text": "Costa Rica 2 km Short Wave - IR2",
            "output_filename": "cr_ir2",
            "caption": "Video: Costa Rica 2 km Short Wave - IR2",
        },
        {
            "link_text": "Costa Rica 2 km Thermal Infrared - IR4",
            "output_filename": "cr_ir4",
            "caption": "Video: Costa Rica 2 km Thermal Infrared - IR4",
        },
    ]

    for map_data in MAPS_TO_PROCESS:
        driver = None
        gif_path = f"{map_data['output_filename']}.gif"
        video_path = f"{map_data['output_filename']}.mp4"
        error_path = f"error_{map_data['output_filename']}.png"

        try:
            print(f"\nProcesando mapa: {map_data['caption']}")
            driver = setup_selenium_driver()

            driver.get(INITIAL_URL)
            map_link_xpath = (
                f"//h3[text()='{map_data['link_text']}']/following-sibling::a[1]"
            )
            map_link_element = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.XPATH, map_link_xpath))
            )
            driver.execute_script("arguments[0].click();", map_link_element)

            WebDriverWait(driver, 30).until(
                EC.element_to_be_clickable((By.ID, "downloadLoop"))
            ).click()

            img_locator = (
                By.XPATH,
                "//div[@id='animatedGifWrapper']/img[starts-with(@src, 'data:image/gif;base64,')]",
            )
            gif_element = WebDriverWait(driver, 90).until(
                EC.presence_of_element_located(img_locator)
            )

            base64_src = gif_element.get_attribute("src")
            base64_data = base64_src.split(",", 1)[1]

            with open(gif_path, "wb") as f:
                f.write(base64.b64decode(base64_data))
            print("GIF guardado.")

            with imageio.get_reader(gif_path) as reader:
                with imageio.get_writer(
                    video_path, format="FFMPEG", mode="I", fps=10, codec="libx264"
                ) as writer:
                    for frame in reader:
                        writer.append_data(frame)
            print("Conversión a MP4 completada.")

            asyncio.run(send_video_telegram_async(video_path, map_data["caption"]))

        except Exception as e:
            print(
                f"--- ERROR en mapa '{map_data['caption']}': {e.__class__.__name__} ---"
            )
            if driver:
                driver.save_screenshot(error_path)
        finally:
            if driver:
                driver.quit()
            for file in [gif_path, video_path, error_path]:
                if os.path.exists(file):
                    os.remove(file)
            print(f"--- Fin del sub-proceso para: {map_data['caption']} ---")

    print("--- TAREA 1: Imágenes Satelitales FINALIZADA ---")


# ==============================================================================
# TAREA 2: IMAGEN CÓBANO (Usa Selenium)
# ==============================================================================
def tarea_imagen_cobano():
    print("\n--- INICIANDO TAREA 2: Imagen Cóbano ---")
    driver = None
    try:
        driver = setup_selenium_driver()
        url = "https://www.cobanoairport.com/camara-2/"
        print(f"Accediendo a la URL: {url}")
        driver.get(url)

        wait = WebDriverWait(driver, 15)
        print("Cambiando al iframe de la cámara...")
        iframe_selector = (By.XPATH, "//iframe[contains(@src, 'skylinewebcams')]")
        wait.until(EC.frame_to_be_available_and_switch_to_it(iframe_selector))

        print("Haciendo clic en 'Play'...")
        play_button_selector = (By.CSS_SELECTOR, "div.player-poster.clickable")
        play_button = wait.until(EC.element_to_be_clickable(play_button_selector))
        play_button.click()

        print("Esperando a que el video cargue (15 seg)...")
        time.sleep(15)

        print("Tomando screenshot...")
        video_element_selector = (By.CSS_SELECTOR, "video[data-html5-video]")
        video_element = wait.until(
            EC.visibility_of_element_located(video_element_selector)
        )
        screenshot_bytes = video_element.screenshot_as_png

        enviar_foto_telegram_requests(
            screenshot_bytes, caption="Cámara del Aeropuerto de Cóbano"
        )

    except Exception as e:
        print(f"--- ERROR en Tarea Cóbano: {e.__class__.__name__} ---")
    finally:
        if driver:
            driver.quit()
    print("--- TAREA 2: Imagen Cóbano FINALIZADA ---")


# ==============================================================================
# TAREA 3: CÁMARAS Y METAR (Usa Requests)
# ==============================================================================
def tarea_camaras_y_metar():
    print("\n--- INICIANDO TAREA 3: Cámaras y METAR ---")

    # --- LISTA DE CÁMARAS COMPLETA (Restaurada de tu script original) ---
    CAMERAS = [
        {
            "name": "Cartago",
            "page_url": "https://cartagoenvivo.com/",
            "image_id": "liveImage",
        },
        {
            "name": "Volcan Turrialba",
            "page_url": "https://www.ovsicori.una.ac.cr/index.php/vulcanologia/camara-volcanes-2/camara-v-turrialba",
            "base_url": "https://www.ovsicori.una.ac.cr",
            "image_id": "camara",
        },
        {
            "name": "Volcan Irazu",
            "page_url": "https://www.ovsicori.una.ac.cr/index.php/vulcanologia/camara-volcanes-2/camara-2-v-turrialba",
            "base_url": "https://www.ovsicori.una.ac.cr",
            "image_id": "camara",
        },
        {
            "name": "Poas Crater",
            "page_url": "https://www.ovsicori.una.ac.cr/index.php/vulcanologia/camara-volcanes-2/camara-crater-v-poas",
            "base_url": "https://www.ovsicori.una.ac.cr",
            "image_id": "camara",
        },
        {
            "name": "Poas SO del Crater",
            "page_url": "https://www.ovsicori.una.ac.cr/index.php/vulcanologia/camara-volcanes-2/camara-v-poas-so-del-crater",
            "base_url": "https://www.ovsicori.una.ac.cr",
            "image_id": "camara",
        },
        {
            "name": "Poas Chahuites",
            "page_url": "https://www.ovsicori.una.ac.cr/index.php/vulcanologia/camara-volcanes-2/camara-v-poas-chahuites",
            "base_url": "https://www.ovsicori.una.ac.cr",
            "image_id": "camara",
        },
        {
            "name": "Rincon de la Vieja Sensoria",
            "page_url": "https://www.ovsicori.una.ac.cr/index.php/vulcanologia/camara-volcanes-2/rincon-de-la-vieja-sensoria2",
            "base_url": "https://www.ovsicori.una.ac.cr",
            "image_id": "camara",
        },
        {
            "name": "Rincon de la Vieja Curubande",
            "page_url": "https://www.ovsicori.una.ac.cr/index.php/vulcanologia/camara-volcanes-2/camara-v-rincon-de-la-vieja-curubande",
            "base_url": "https://www.ovsicori.una.ac.cr",
            "image_id": "camara",
        },
        {
            "name": "Rincon de la Vieja Gavilan",
            "page_url": "https://www.ovsicori.una.ac.cr/index.php/vulcanologia/camara-volcanes-2/rincon-de-la-vieja-gavilan",
            "base_url": "https://www.ovsicori.una.ac.cr",
            "image_id": "camara",
        },
        {
            "name": "Reserva Karen Mogensen",
            "page_url": "https://www.forestepersempre.org/fps/progetti/CostaRica/webcam/Karen-webcam.html",
            "base_url": "https://www.forestepersempre.org",
            "image_id": "webcam",
        },
    ]
    AEROPUERTOS = {
        "MROC": "Juan Santamaría",
        "MRPV": "Tobías Bolaños (Pavas)",
        "MRLB": "Daniel Oduber (Liberia)",
    }

    # --- Sub-tarea: Procesar Cámaras ---
    for camera in CAMERAS:
        try:
            print(f"Procesando cámara: {camera['name']}")
            page_response = requests.get(camera["page_url"], timeout=15)
            page_response.raise_for_status()
            soup = BeautifulSoup(page_response.content, "lxml")
            img_tag = soup.find("img", id=camera["image_id"])
            if not img_tag:
                print(f"No se encontró la imagen para '{camera['name']}'.")
                continue

            img_src = img_tag.get("src")
            full_img_url = urljoin(camera.get("base_url", camera["page_url"]), img_src)
            img_response = requests.get(full_img_url, timeout=15)
            img_response.raise_for_status()

            enviar_foto_telegram_requests(img_response.content, caption=camera["name"])
            time.sleep(2)
        except Exception as e:
            print(f"Error procesando '{camera['name']}': {e}. Omitiendo.")
            continue

    # --- Sub-tarea: Procesar METAR ---
    print("\nProcesando reportes METAR...")
    try:
        icaos_string = ",".join(AEROPUERTOS.keys())
        api_url = (
            f"https://aviationweather.gov/api/data/metar?ids={icaos_string}&format=json"
        )
        response = requests.get(api_url, timeout=15)
        response.raise_for_status()
        metar_data = response.json()
        if not metar_data:
            print("No se recibieron datos METAR de la API.")
            return

        mensaje_partes = ["<b>🛰️ Reportes METAR</b>\n"]
        for reporte in metar_data:
            icao = reporte.get("icaoId")
            texto_crudo = reporte.get("rawOb")
            nombre_aeropuerto = AEROPUERTOS.get(icao, icao)
            mensaje_partes.append(
                f"\n<b>📍 {nombre_aeropuerto} ({icao})</b>\n<code>{texto_crudo}</code>"
            )

        mensaje_final = "\n".join(mensaje_partes)

        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        data = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": mensaje_final,
            "parse_mode": "HTML",
        }
        requests.post(url, data=data, timeout=20)
        print("¡Mensaje METAR enviado con éxito!")

    except Exception as e:
        print(f"Error al procesar METAR: {e}")

    print("--- TAREA 3: Cámaras y METAR FINALIZADA ---")


# ==============================================================================
# EJECUCIÓN PRINCIPAL
# ==============================================================================
if __name__ == "__main__":
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print(
            "ERROR CRÍTICO: Las variables de entorno de Telegram no están configuradas."
        )
    else:
        print("INICIANDO PROCESO SECUENCIAL DE TAREAS...")
        try:
            tarea_imagen_satelital()
        except Exception as e:
            print(f"ERROR INESPERADO EN tarea_imagen_satelital: {e}")

        try:
            tarea_imagen_cobano()
        except Exception as e:
            print(f"ERROR INESPERADO EN tarea_imagen_cobano: {e}")

        try:
            tarea_camaras_y_metar()
        except Exception as e:
            print(f"ERROR INESPERADO EN tarea_camaras_y_metar: {e}")

        print("\nPROCESO SECUENCIAL COMPLETO HA FINALIZADO.")
