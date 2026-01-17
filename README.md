# 🚁 VHelicopters - Sistema de Monitoreo Meteorológico

Sistema automatizado de recolección y distribución de información meteorológica y visual para operaciones de hangar aeroportuario en Costa Rica.

## 📋 Descripción

VHelicopters recopila automáticamente:
- 📡 **Imágenes satelitales** de Costa Rica (4 tipos diferentes)
- 📸 **Cámaras en vivo** de volcanes y ubicaciones estratégicas (10 cámaras)
- 🌤️ **Reportes METAR** de 3 aeropuertos principales
- 🛬 **Vista en vivo** del Aeropuerto de Cóbano

Toda la información se envía automáticamente a un canal de Telegram cada hora durante horario operativo (6am - 6pm).

## 🏗️ Arquitectura

```
┌─────────────────────────────────────┐
│   VHelicopters Unified Service      │
│                                     │
│  ┌──────────────────────────────┐  │
│  │  Scheduler (6am - 6pm)       │  │
│  └──────────┬───────────────────┘  │
│             │                       │
│  ┌──────────▼───────────────────┐  │
│  │  Task 1: Imágenes Satelitales│  │
│  │  - 4 mapas de Costa Rica     │  │
│  │  - Conversión GIF → MP4      │  │
│  └──────────────────────────────┘  │
│                                     │
│  ┌──────────────────────────────┐  │
│  │  Task 2: Imagen Cóbano       │  │
│  │  - Screenshot aeropuerto     │  │
│  └──────────────────────────────┘  │
│                                     │
│  ┌──────────────────────────────┐  │
│  │  Task 3: Cámaras + METAR     │  │
│  │  - 10 cámaras volcanes       │  │
│  │  - 3 reportes METAR          │  │
│  └──────────────────────────────┘  │
│                                     │
│  ┌──────────────────────────────┐  │
│  │  Telegram Bot                │  │
│  │  - Envío de medios           │  │
│  │  - Alertas de errores        │  │
│  └──────────────────────────────┘  │
└─────────────────────────────────────┘
```

## 🚀 Deployment en Railway

### Prerrequisitos

1. Cuenta en [Railway](https://railway.app)
2. Bot de Telegram creado (obtener token de [@BotFather](https://t.me/botfather))
3. Chat ID de Telegram donde se enviarán los reportes

### Pasos de Deployment

1. **Crear nuevo proyecto en Railway**
   ```bash
   railway login
   railway init
   ```

2. **Configurar variables de entorno**
   
   En el dashboard de Railway, agrega:
   ```
   TELEGRAM_BOT_TOKEN=tu_token_aqui
   TELEGRAM_CHAT_ID=tu_chat_id_aqui
   ```

3. **Deploy automático**
   ```bash
   railway up
   ```

4. **Verificar logs**
   ```bash
   railway logs
   ```

### Variables de Entorno

| Variable | Requerida | Default | Descripción |
|----------|-----------|---------|-------------|
| `TELEGRAM_BOT_TOKEN` | ✅ Sí | - | Token del bot de Telegram |
| `TELEGRAM_CHAT_ID` | ✅ Sí | - | ID del chat destino |
| `TZ` | No | `America/Costa_Rica` | Zona horaria |
| `LOG_LEVEL` | No | `INFO` | Nivel de logging |
| `EXECUTION_INTERVAL_MINUTES` | No | `60` | Intervalo entre ejecuciones |
| `START_HOUR` | No | `6` | Hora de inicio (24h) |
| `END_HOUR` | No | `18` | Hora de fin (24h) |

## 💻 Desarrollo Local

### Instalación

```bash
# Clonar repositorio
git clone <repo-url>
cd totalizado-unificado

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# o
venv\Scripts\activate  # Windows

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
# Editar .env con tus credenciales
```

### Ejecutar localmente

```bash
python main.py
```

## 📊 Monitoreo

El sistema incluye:

- ✅ **Health checks** automáticos
- 📝 **Logging estructurado** con timestamps
- 🚨 **Alertas a Telegram** en caso de errores críticos
- 📈 **Métricas** de éxito/fallo por tarea

## 🔧 Configuración de Fuentes

### Imágenes Satelitales
- Fuente: RAMMB/CIRA - Colorado State University
- URL: https://rammb.cira.colostate.edu/ramsdis/online/rmtc.asp

### Cámaras de Volcanes
- Fuente: OVSICORI-UNA
- URL: https://www.ovsicori.una.ac.cr

### Reportes METAR
- Fuente: Aviation Weather Center
- API: https://aviationweather.gov/api/data/metar

### Aeropuertos Monitoreados
- **MROC** - Juan Santamaría (Alajuela)
- **MRPV** - Tobías Bolaños (Pavas)
- **MRLB** - Daniel Oduber (Liberia)

## 📁 Estructura del Proyecto

```
totalizado-unificado/
├── main.py                 # Script principal
├── utils/
│   ├── logger.py          # Sistema de logging
│   ├── telegram_helper.py # Utilidades Telegram
│   ├── selenium_helper.py # Utilidades Selenium
│   └── config.py          # Configuración centralizada
├── requirements.txt        # Dependencias Python
├── Dockerfile             # Configuración Docker
├── .env.example           # Plantilla variables entorno
├── .gitignore            # Archivos ignorados Git
└── README.md             # Este archivo
```

## 🐛 Troubleshooting

### El bot no envía mensajes

1. Verifica que el token sea correcto
2. Asegúrate de que el bot tenga permisos en el chat
3. Revisa los logs: `railway logs`

### Errores con Selenium/Chrome

1. Railway usa contenedores Linux - el Dockerfile incluye Chrome
2. Si falla, verifica los logs de ChromeDriver
3. Puede ser timeout - ajusta `EXECUTION_INTERVAL_MINUTES`

### Consumo alto de memoria

1. El servicio usa ~800MB RAM con Chrome
2. Railway free tier: 512MB - necesitas plan Hobby ($5/mes)
3. Optimizaciones aplicadas: reutilización de driver, cleanup de archivos

## 📈 Costos Estimados

- **Railway Hobby Plan**: $5/mes
- **Recursos**: ~800MB RAM, bajo CPU
- **Network**: <1GB/mes de transferencia
- **Total estimado**: $5-8/mes

## 🔒 Seguridad

- ✅ Secrets en variables de entorno (nunca en código)
- ✅ `.env` excluido de Git
- ✅ Validación de variables al inicio
- ✅ Timeouts en todas las requests
- ✅ Anti-bot measures en Selenium
- ✅ Dependencias con versiones fijas

## 📝 Licencia

Proyecto propietario - GCWARE  
Cliente: Hangar Aeroportuario Costa Rica

## 👨‍💻 Mantenimiento

- Revisar logs semanalmente
- Actualizar dependencias mensualmente
- Verificar fuentes de datos si hay fallos

---

**Desarrollado por**: Gustavo Cerdas Campos  
**Contacto**: [Tu contacto aquí]  
**Última actualización**: Enero 2026
