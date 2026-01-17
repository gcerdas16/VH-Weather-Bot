#!/usr/bin/env python3
"""
Script de prueba para VHelicopters.
Ejecuta UN ciclo de todas las tareas para verificar funcionamiento.
"""

import sys
import os

# Agregar directorio actual al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import Config, system_logger

def test_configuration():
    """Prueba 1: Validar configuración."""
    print("\n" + "="*60)
    print("PRUEBA 1: Validación de Configuración")
    print("="*60)
    
    try:
        Config.validate_and_load()
        print("✅ Configuración válida")
        print(f"   Token: {Config.get_masked_token()}")
        print(f"   Chat ID: {Config.TELEGRAM_CHAT_ID}")
        print(f"   Horario: {Config.START_HOUR}:00 - {Config.END_HOUR}:00")
        return True
    except Exception as e:
        print(f"❌ Error en configuración: {e}")
        return False


def test_telegram_connection():
    """Prueba 2: Conexión con Telegram."""
    print("\n" + "="*60)
    print("PRUEBA 2: Conexión con Telegram")
    print("="*60)
    
    try:
        from utils import send_message_sync
        
        message = (
            "🧪 <b>Prueba de Conexión VHelicopters</b>\n\n"
            "Este es un mensaje de prueba.\n"
            "Si lo recibes, la configuración es correcta."
        )
        
        send_message_sync(message)
        print("✅ Mensaje de prueba enviado a Telegram")
        return True
    except Exception as e:
        print(f"❌ Error enviando mensaje: {e}")
        return False


def test_selenium_setup():
    """Prueba 3: Configuración de Selenium."""
    print("\n" + "="*60)
    print("PRUEBA 3: Configuración de Selenium/Chrome")
    print("="*60)
    
    try:
        from utils import selenium_helper
        
        print("Creando ChromeDriver...")
        driver = selenium_helper.get_driver()
        
        print("Navegando a página de prueba...")
        driver.get("https://www.google.com")
        
        print(f"Título de página: {driver.title}")
        
        selenium_helper.release_driver()
        print("✅ Selenium funcionando correctamente")
        return True
        
    except Exception as e:
        print(f"❌ Error con Selenium: {e}")
        return False
    finally:
        try:
            selenium_helper.quit_driver()
        except:
            pass


def test_single_camera():
    """Prueba 4: Captura de una cámara."""
    print("\n" + "="*60)
    print("PRUEBA 4: Captura de Cámara (Cartago)")
    print("="*60)
    
    try:
        import requests
        from bs4 import BeautifulSoup
        from urllib.parse import urljoin
        from utils import send_photo_sync
        
        # Probar con Cartago (suele ser confiable)
        camera = {
            "name": "🧪 TEST - Cartago",
            "page_url": "https://cartagoenvivo.com/",
            "image_id": "liveImage",
        }
        
        print(f"Descargando imagen de {camera['name']}...")
        page_response = requests.get(camera["page_url"], timeout=15)
        page_response.raise_for_status()
        
        soup = BeautifulSoup(page_response.content, "lxml")
        img_tag = soup.find("img", id=camera["image_id"])
        
        if not img_tag:
            print("❌ No se encontró la imagen")
            return False
        
        img_src = img_tag.get("src")
        full_img_url = urljoin(camera["page_url"], img_src)
        
        img_response = requests.get(full_img_url, timeout=15)
        img_response.raise_for_status()
        
        print("Enviando a Telegram...")
        send_photo_sync(img_response.content, caption=camera["name"])
        
        print("✅ Cámara capturada y enviada")
        return True
        
    except Exception as e:
        print(f"❌ Error capturando cámara: {e}")
        return False


def test_metar():
    """Prueba 5: Obtención de METAR."""
    print("\n" + "="*60)
    print("PRUEBA 5: Reportes METAR")
    print("="*60)
    
    try:
        import requests
        from utils import send_message_sync, AIRPORTS
        
        icaos = ",".join(AIRPORTS.keys())
        metar_url = f"https://aviationweather.gov/api/data/metar?ids={icaos}&format=json"
        
        print("Obteniendo reportes METAR...")
        response = requests.get(metar_url, timeout=15)
        response.raise_for_status()
        metar_data = response.json()
        
        if not metar_data:
            print("❌ No se recibieron datos METAR")
            return False
        
        print(f"Recibidos {len(metar_data)} reportes")
        
        message_parts = ["🧪 <b>TEST - Reportes METAR</b>\n"]
        for report in metar_data:
            icao = report.get("icaoId")
            raw_text = report.get("rawOb")
            message_parts.append(f"\n<b>{icao}</b>: <code>{raw_text[:50]}...</code>")
        
        send_message_sync("\n".join(message_parts))
        print("✅ METAR obtenidos y enviados")
        return True
        
    except Exception as e:
        print(f"❌ Error obteniendo METAR: {e}")
        return False


def main():
    """Ejecuta todas las pruebas."""
    
    print("\n" + "🧪 "*20)
    print("SUITE DE PRUEBAS - VHelicopters v2.0")
    print("🧪 "*20)
    
    # Cargar configuración de .env
    from dotenv import load_dotenv
    load_dotenv()
    
    results = []
    
    # Ejecutar pruebas
    results.append(("Configuración", test_configuration()))
    
    if results[-1][1]:  # Solo si la config es válida
        results.append(("Conexión Telegram", test_telegram_connection()))
        results.append(("Selenium/Chrome", test_selenium_setup()))
        results.append(("Captura Cámara", test_single_camera()))
        results.append(("METAR", test_metar()))
    
    # Resumen
    print("\n" + "="*60)
    print("RESUMEN DE PRUEBAS")
    print("="*60)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    total_pass = sum(1 for _, r in results if r)
    total_tests = len(results)
    
    print(f"\nResultado: {total_pass}/{total_tests} pruebas exitosas")
    
    if total_pass == total_tests:
        print("\n🎉 ¡Todas las pruebas pasaron! El sistema está listo para deployar.")
        return 0
    else:
        print("\n⚠️ Algunas pruebas fallaron. Revisa los errores arriba.")
        return 1


if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n⚠️ Pruebas interrumpidas por el usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n💥 Error fatal en pruebas: {e}")
        sys.exit(1)
