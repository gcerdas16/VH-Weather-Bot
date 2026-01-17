# 🚀 Guía de Deployment - VHelicopters en Railway

## Pre-requisitos Completados ✅

- [x] Código refactorizado y optimizado
- [x] Dependencias con versiones fijas
- [x] Dockerfile optimizado
- [x] Sistema de logging implementado
- [x] Manejo de errores robusto
- [x] Validación de configuración
- [x] Health checks incluidos

## Pasos para Deployar

### 1. Preparar Variables de Entorno

En Railway, configura las siguientes variables de entorno:

```
TELEGRAM_BOT_TOKEN=tu_token_aqui
TELEGRAM_CHAT_ID=tu_chat_id_aqui
```

**Variables opcionales** (ya tienen defaults):
```
TZ=America/Costa_Rica
LOG_LEVEL=INFO
EXECUTION_INTERVAL_MINUTES=60
START_HOUR=6
END_HOUR=18
```

### 2. Método A: Deploy desde GitHub (Recomendado)

```bash
# 1. Crear repositorio en GitHub
git init
git add .
git commit -m "VHelicopters v2.0 - Optimizado"
git branch -M main
git remote add origin <tu-repo-url>
git push -u origin main

# 2. En Railway:
# - New Project
# - Deploy from GitHub repo
# - Seleccionar el repositorio
# - Railway detectará el Dockerfile automáticamente
```

### 3. Método B: Deploy directo con Railway CLI

```bash
# Instalar Railway CLI
npm i -g @railway/cli

# Login
railway login

# Crear proyecto
railway init

# Configurar variables
railway variables set TELEGRAM_BOT_TOKEN=<tu-token>
railway variables set TELEGRAM_CHAT_ID=<tu-chat-id>

# Deploy
railway up
```

### 4. Verificar Deployment

```bash
# Ver logs en tiempo real
railway logs

# Deberías ver:
# ✅ Configuración validada exitosamente
# 🚁 VHelicopters iniciado
# Horario: 6:00 - 18:00
# ...
```

## Configuración de Recursos en Railway

### Plan Recomendado
- **Plan**: Hobby ($5/mes)
- **Razón**: Necesitas >512MB RAM para Chrome

### Recursos Estimados
- **RAM**: ~800MB
- **CPU**: Bajo (spikes durante procesamiento)
- **Disco**: <500MB
- **Red**: <1GB/mes

### Costo Mensual Estimado
- Base: $5/mes (Hobby plan)
- Extras: $0-3/mes (uso adicional)
- **Total**: $5-8/mes

## Monitoreo Post-Deployment

### 1. Verificar Health Check
Railway mostrará el estado del servicio. Debe estar en "Running" ✅

### 2. Revisar Logs
```bash
railway logs
```

Busca:
- ✅ "Configuración validada"
- ✅ "VHelicopters iniciado"
- ✅ "CICLO COMPLETADO EXITOSAMENTE"

### 3. Verificar Telegram
- Deberías recibir un mensaje de "VHelicopters Operacional"
- Después, los reportes llegarán según el horario configurado

## Troubleshooting Común

### Error: "Variables de entorno faltantes"
**Solución**: Verifica que `TELEGRAM_BOT_TOKEN` y `TELEGRAM_CHAT_ID` estén configuradas en Railway

### Error: "Out of memory"
**Solución**: Upgrade a Hobby plan ($5/mes). Free tier (512MB) no es suficiente para Chrome.

### Error: "ChromeDriver not found"
**Solución**: El Dockerfile ya lo incluye. Haz redeploy:
```bash
railway up --detach
```

### No llegan mensajes a Telegram
**Verificaciones**:
1. Token correcto: `railway variables`
2. Bot agregado al chat
3. Chat ID correcto (puede ser negativo para grupos)
4. Verificar logs: `railway logs`

### Servicio se detiene solo
**Posibles causas**:
1. Error no capturado (revisa logs)
2. Fuera de horario (6am-6pm es normal)
3. Out of memory (upgrade plan)

## Comandos Útiles

```bash
# Ver variables configuradas
railway variables

# Ver logs en vivo
railway logs -f

# Restart servicio
railway restart

# Ver uso de recursos
railway status

# Acceder a shell del contenedor
railway run bash
```

## Actualizaciones Futuras

```bash
# 1. Hacer cambios en código local
# 2. Commit y push
git add .
git commit -m "Descripción del cambio"
git push

# 3. Railway redeploya automáticamente
# O manualmente:
railway up
```

## Backup y Rollback

Railway guarda historial de deployments. Para rollback:

1. Ir a Railway Dashboard
2. Deployments tab
3. Seleccionar deployment anterior
4. Click "Redeploy"

## Soporte

Si algo falla:
1. Revisar logs: `railway logs`
2. Verificar variables: `railway variables`
3. Verificar status: `railway status`
4. Contactar: [tu email/contacto]

---

**¡Listo para deployar!** 🚀
