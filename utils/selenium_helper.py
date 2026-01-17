"""
Utilidades para Selenium con optimizaciones y anti-bot measures.
"""

from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from typing import Optional

from utils.logger import get_task_logger
from utils.config import Config

logger = get_task_logger("selenium")


class SeleniumHelper:
    """Helper para manejar operaciones de Selenium de forma eficiente."""
    
    _driver: Optional[webdriver.Chrome] = None
    _driver_in_use: bool = False
    
    @classmethod
    def get_driver(cls) -> webdriver.Chrome:
        """
        Obtiene una instancia del driver de Chrome.
        Reutiliza el driver existente si está disponible.
        
        Returns:
            WebDriver de Chrome configurado
        """
        if cls._driver is None or cls._driver_in_use:
            logger.info("Creando nueva instancia de ChromeDriver...")
            cls._driver = cls._create_driver()
        else:
            logger.info("Reutilizando ChromeDriver existente")
        
        cls._driver_in_use = True
        return cls._driver
    
    @classmethod
    def release_driver(cls) -> None:
        """Marca el driver como disponible para reutilización."""
        cls._driver_in_use = False
        logger.debug("Driver liberado para reutilización")
    
    @classmethod
    def quit_driver(cls) -> None:
        """Cierra y limpia el driver completamente."""
        if cls._driver is not None:
            try:
                cls._driver.quit()
                logger.info("ChromeDriver cerrado")
            except Exception as e:
                logger.warning(f"Error al cerrar driver: {e}")
            finally:
                cls._driver = None
                cls._driver_in_use = False
    
    @classmethod
    def _create_driver(cls) -> webdriver.Chrome:
        """
        Crea una nueva instancia del driver con configuración optimizada.
        
        Returns:
            WebDriver configurado
        """
        options = Options()
        
        # Configuraciones básicas
        if Config.SELENIUM_HEADLESS:
            options.add_argument("--headless=new")  # Nuevo headless mode
        
        if Config.SELENIUM_NO_SANDBOX:
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
        
        # Optimizaciones de rendimiento
        options.add_argument("--disable-gpu")
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-software-rasterizer")
        options.add_argument("--disable-dev-tools")
        
        # Tamaño de ventana
        options.add_argument("--window-size=1920,1080")
        
        # Anti-bot measures
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)
        
        # User agent realista
        options.add_argument(
            "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
        
        # Preferencias adicionales
        prefs = {
            "profile.default_content_setting_values.notifications": 2,  # Bloquear notificaciones
            "profile.default_content_settings.popups": 0,  # Bloquear popups
        }
        options.add_experimental_option("prefs", prefs)
        
        # Crear servicio y driver
        service = ChromeService()
        driver = webdriver.Chrome(service=service, options=options)
        
        # Ocultar propiedades de webdriver
        driver.execute_cdp_cmd(
            "Page.addScriptToEvaluateOnNewDocument",
            {
                "source": """
                    Object.defineProperty(navigator, 'webdriver', {
                        get: () => undefined
                    });
                """
            },
        )
        
        # Timeouts
        driver.set_page_load_timeout(Config.SELENIUM_TIMEOUT)
        driver.implicitly_wait(10)
        
        logger.info("✅ ChromeDriver creado y configurado")
        return driver
    
    @staticmethod
    def wait_for_element(
        driver: webdriver.Chrome,
        by: By,
        value: str,
        timeout: int = 30,
        condition: str = "presence"
    ):
        """
        Espera por un elemento con diferentes condiciones.
        
        Args:
            driver: WebDriver
            by: Tipo de selector (By.ID, By.XPATH, etc.)
            value: Valor del selector
            timeout: Tiempo máximo de espera en segundos
            condition: Tipo de condición ('presence', 'clickable', 'visible')
        
        Returns:
            Elemento encontrado
        """
        wait = WebDriverWait(driver, timeout)
        
        conditions_map = {
            "presence": EC.presence_of_element_located,
            "clickable": EC.element_to_be_clickable,
            "visible": EC.visibility_of_element_located,
        }
        
        condition_func = conditions_map.get(condition, EC.presence_of_element_located)
        
        try:
            element = wait.until(condition_func((by, value)))
            logger.debug(f"Elemento encontrado: {value}")
            return element
        except Exception as e:
            logger.error(f"Timeout esperando elemento: {value}")
            raise
    
    @staticmethod
    def safe_click(driver: webdriver.Chrome, element) -> bool:
        """
        Hace clic en un elemento de forma segura usando JavaScript si es necesario.
        
        Args:
            driver: WebDriver
            element: Elemento a clickear
        
        Returns:
            True si el clic fue exitoso
        """
        try:
            # Intentar clic normal primero
            element.click()
            return True
        except Exception:
            try:
                # Si falla, usar JavaScript
                driver.execute_script("arguments[0].click();", element)
                logger.debug("Clic realizado via JavaScript")
                return True
            except Exception as e:
                logger.error(f"Error al hacer clic: {e}")
                return False
    
    @staticmethod
    def take_screenshot(driver: webdriver.Chrome, filename: str) -> bool:
        """
        Toma un screenshot de la página completa.
        
        Args:
            driver: WebDriver
            filename: Nombre del archivo donde guardar
        
        Returns:
            True si se guardó exitosamente
        """
        try:
            driver.save_screenshot(filename)
            logger.info(f"Screenshot guardado: {filename}")
            return True
        except Exception as e:
            logger.error(f"Error al tomar screenshot: {e}")
            return False


# Instancia global del helper
selenium_helper = SeleniumHelper()
