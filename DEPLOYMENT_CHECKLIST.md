# ✅ CHECKLIST DE DEPLOYMENT - VHelicopters v2.0

## Pre-Deployment (Local)

### 1. Configuración Local
- [ ] Archivo `.env` creado (basado en `.env.example`)
- [ ] `TELEGRAM_BOT_TOKEN` configurado
- [ ] `TELEGRAM_CHAT_ID` configurado
- [ ] Bot agregado al chat de Telegram
- [ ] Permisos del bot verificados (puede enviar mensajes)

### 2. Testing Local
```bash
# Instalar dependencias
pip install -r requirements.txt

# Ejecutar suite de pruebas
python test_system.py
```

- [ ] ✅ Prueba de configuración: PASS
- [ ] ✅ Prueba de Telegram: PASS
- [ ] ✅ Prueba de Selenium: PASS
- [ ] ✅ Prueba de cámara: PASS
- [ ] ✅ Prueba de METAR: PASS

### 3. Verificación de Código
- [ ] No hay archivos `.env` en el repo
- [ ] `.gitignore` está presente
- [ ] Dependencias en `requirements.txt` tienen versiones fijas
- [ ] Dockerfile está presente
- [ ] README.md está completo

---

## Deployment en Railway

### 4. Preparar Railway
- [ ] Cuenta de Railway creada
- [ ] Plan Hobby activado ($5/mes - requerido para RAM)
- [ ] Método de pago configurado

### 5. Crear Proyecto
- [ ] Nuevo proyecto creado en Railway
- [ ] Nombre del proyecto: `vhelicopters` (o similar)

### 6. Configurar Variables de Entorno

En Railway Dashboard → Variables:

**REQUERIDAS:**
- [ ] `TELEGRAM_BOT_TOKEN` = `tu_token_aqui`
- [ ] `TELEGRAM_CHAT_ID` = `tu_chat_id_aqui`

**OPCIONALES (ya tienen defaults):**
- [ ] `TZ` = `America/Costa_Rica`
- [ ] `LOG_LEVEL` = `INFO`
- [ ] `EXECUTION_INTERVAL_MINUTES` = `60`
- [ ] `START_HOUR` = `6`
- [ ] `END_HOUR` = `18`

### 7. Deploy

**Opción A: Desde GitHub (Recomendado)**
- [ ] Repositorio creado en GitHub
- [ ] Código pusheado a GitHub
- [ ] En Railway: "Deploy from GitHub repo"
- [ ] Repositorio seleccionado
- [ ] Branch `main` seleccionada

**Opción B: Railway CLI**
```bash
railway login
railway init
railway up
```
- [ ] CLI instalado
- [ ] Login completado
- [ ] Proyecto inicializado
- [ ] Deploy ejecutado

### 8. Verificar Build
- [ ] Build iniciado automáticamente
- [ ] Dockerfile detectado ✅
- [ ] Build completado sin errores ✅
- [ ] Servicio en estado "Running" ✅

---

## Post-Deployment

### 9. Verificación Inmediata

**Logs:**
```bash
railway logs
```

Buscar:
- [ ] "✅ Configuración validada exitosamente"
- [ ] "🚁 VHelicopters iniciado"
- [ ] "Horario: 6:00 - 18:00"
- [ ] Sin errores críticos

**Telegram:**
- [ ] Mensaje de "VHelicopters Operacional" recibido
- [ ] Health check exitoso

### 10. Verificación de Horario

**Si está dentro de 6am-6pm:**
- [ ] Esperar ~5 minutos
- [ ] Verificar que inicia primer ciclo
- [ ] Revisar logs: "🚀 INICIANDO CICLO DE EJECUCIÓN"

**Si está fuera de 6am-6pm:**
- [ ] Verificar logs: "😴 Fuera de horario operativo"
- [ ] Ver próximo inicio programado
- [ ] Normal que no haya actividad hasta mañana

### 11. Primer Ciclo Completo

Cuando se ejecute el primer ciclo (6am-6pm):

**Telegram debe recibir:**
- [ ] 4 videos satelitales (Costa Rica)
- [ ] 1 foto de Cóbano
- [ ] 10 fotos de cámaras (volcanes)
- [ ] 1 mensaje con METAR de 3 aeropuertos

**Logs deben mostrar:**
- [ ] "✅ CICLO COMPLETADO EXITOSAMENTE"
- [ ] "⏰ Próxima ejecución: [hora]"

---

## Monitoreo Continuo

### 12. Primeras 24 Horas
- [ ] Revisar logs cada 2-3 horas
- [ ] Verificar que los ciclos se ejecutan
- [ ] Confirmar recepción en Telegram
- [ ] Sin alertas de error

### 13. Primera Semana
- [ ] Revisar logs diariamente
- [ ] Verificar resumen diario en Telegram
- [ ] Monitorear uso de recursos en Railway
- [ ] Verificar costos acumulados

### 14. Configuración de Alertas
- [ ] Email de Railway configurado
- [ ] Notificaciones de fallos activadas
- [ ] Límite de gasto configurado (opcional)

---

## Troubleshooting Checklist

### Si NO llegan mensajes:

**Verificar Config:**
- [ ] Variables en Railway correctas
- [ ] Token válido (no expirado)
- [ ] Chat ID correcto (puede ser negativo para grupos)
- [ ] Bot tiene permisos en el chat

**Verificar Logs:**
```bash
railway logs | grep ERROR
```
- [ ] Sin errores de "TELEGRAM_BOT_TOKEN not found"
- [ ] Sin errores de "Unauthorized"
- [ ] Sin errores de "Chat not found"

**Verificar Horario:**
- [ ] Servicio está en horario operativo (6am-6pm Costa Rica)
- [ ] Timezone correcto: `TZ=America/Costa_Rica`

### Si el servicio crashea:

**Verificar RAM:**
- [ ] Plan Hobby activo (no Free)
- [ ] Uso de RAM < 1GB
- [ ] Si OOM: upgrade a plan superior

**Verificar Build:**
- [ ] Dockerfile sin errores de sintaxis
- [ ] ChromeDriver se instaló correctamente
- [ ] Dependencias instaladas

### Si hay errores en tareas específicas:

**Satelitales:**
- [ ] Sitio RAMMB accesible
- [ ] Selenium funcionando
- [ ] Timeouts adecuados

**Cóbano:**
- [ ] Sitio Cóbano accesible
- [ ] iframe carga correctamente
- [ ] Video load wait suficiente

**Cámaras:**
- [ ] Sitios OVSICORI accesibles
- [ ] IDs de imágenes no cambiaron
- [ ] Timeouts HTTP adecuados

**METAR:**
- [ ] API Aviation Weather accesible
- [ ] Códigos ICAO correctos
- [ ] Formato JSON válido

---

## Mantenimiento Programado

### Semanal
- [ ] Revisar logs de la semana
- [ ] Verificar tasa de éxito/fallo
- [ ] Comprobar costos

### Mensual
- [ ] Actualizar dependencias si hay patches de seguridad
- [ ] Revisar uso de recursos
- [ ] Evaluar necesidad de ajustes

### Trimestral
- [ ] Audit de seguridad
- [ ] Revisión de costos vs presupuesto
- [ ] Evaluar nuevas features

---

## Rollback Plan

### Si algo sale mal:

**Plan A: Rollback en Railway**
1. [ ] Dashboard → Deployments
2. [ ] Seleccionar deployment anterior
3. [ ] Click "Redeploy"

**Plan B: Revertir código**
```bash
git revert HEAD
git push
```

**Plan C: Módulos antiguos**
- [ ] Servicios v1.0 disponibles como backup
- [ ] Reactivar si es crítico
- [ ] Investigar problema en v2.0

---

## Contactos de Emergencia

**Cliente:**
- Nombre: [Hangar Aeroportuario]
- Contacto: [Número/Email]
- Horario: [Horario de soporte]

**Desarrollador:**
- Nombre: Gustavo Cerdas Campos
- Email: [Tu email]
- Disponibilidad: [Tu horario]

**Servicios:**
- Railway Support: https://railway.app/help
- Telegram Support: @BotSupport

---

## 🎉 Deployment Exitoso

Cuando todas las verificaciones pasen:

- [ ] ✅ Build exitoso
- [ ] ✅ Servicio corriendo
- [ ] ✅ Logs sin errores
- [ ] ✅ Mensajes llegando a Telegram
- [ ] ✅ Ciclos ejecutándose correctamente
- [ ] ✅ Recursos dentro de límites
- [ ] ✅ Cliente notificado

**Estado: PRODUCCIÓN ✅**

---

**Fecha de Deployment**: _____________  
**Deployed por**: _____________  
**Versión**: 2.0  
**Ambiente**: Production

---

*Guardar esta checklist completada para referencia futura*
