# 🔄 GUÍA: Actualizar GitHub con VHelicopters v2.0

## ESCENARIO A: Ya existe un repositorio de GitHub

### 1. Verificar estado actual
```bash
cd "/Users/gustavocerdascampos/Downloads/Proyectos/Proyectos Deplegados/GCWARE/VHelipcoters V.Final/totalizado-unificado"

git status
```

### 2. Agregar todos los cambios
```bash
# Agregar todos los archivos nuevos y modificados
git add .

# Verificar qué se va a commitear
git status
```

### 3. Hacer commit con mensaje descriptivo
```bash
git commit -m "v2.0: Refactorización completa - Sistema optimizado y robusto

- Código modularizado en paquete utils/
- Sistema de logging profesional
- Retry logic y manejo de errores robusto
- Scheduler interno (6am-6pm)
- Reutilización de ChromeDriver (ahorro 70% RAM)
- Monitoreo con health checks y alertas
- Documentación completa (README, DEPLOYMENT, CHANGELOG)
- Suite de pruebas automatizadas
- Optimización de costos ($20/mes → $5-8/mes)
- Todas las vulnerabilidades corregidas"
```

### 4. Push a GitHub
```bash
# Si estás en la branch main
git push origin main

# Si estás en otra branch (ejemplo: master)
git push origin master
```

### 5. Verificar en GitHub
- Ve a tu repositorio en GitHub
- Deberías ver todos los archivos nuevos
- Verifica que el commit aparezca

---

## ESCENARIO B: NO existe repositorio (Primera vez)

### 1. Inicializar Git (si no está inicializado)
```bash
cd "/Users/gustavocerdascampos/Downloads/Proyectos/Proyectos Deplegados/GCWARE/VHelipcoters V.Final/totalizado-unificado"

# Verificar si ya está inicializado
ls -la | grep .git

# Si NO existe .git, inicializar:
git init
git branch -M main
```

### 2. Crear .gitignore (ya existe, verificar)
```bash
cat .gitignore
```

### 3. Hacer primer commit
```bash
git add .
git commit -m "v2.0: VHelicopters - Sistema completo refactorizado"
```

### 4. Crear repositorio en GitHub
**Opción 1: Via Web (Más fácil)**
1. Ve a https://github.com/new
2. Nombre del repo: `vhelicopters` (o el que prefieras)
3. Descripción: "Sistema automatizado de monitoreo meteorológico"
4. **NO inicializar con README** (ya tenemos uno)
5. Click "Create repository"

**Opción 2: Via GitHub CLI**
```bash
# Instalar gh cli si no lo tenés
brew install gh  # En Mac

# Login
gh auth login

# Crear repo
gh repo create vhelicopters --private --source=. --remote=origin --push
```

### 5. Conectar repositorio local con GitHub
```bash
# Usar la URL que te dio GitHub (ejemplo):
git remote add origin https://github.com/TU_USUARIO/vhelicopters.git

# Verificar
git remote -v
```

### 6. Push inicial
```bash
git push -u origin main
```

---

## ESCENARIO C: Usar el repositorio que ya existe pero crear nueva branch

### 1. Crear branch para v2.0
```bash
cd "/Users/gustavocerdascampos/Downloads/Proyectos/Proyectos Deplegados/GCWARE/VHelipcoters V.Final/totalizado-unificado"

# Crear y cambiar a nueva branch
git checkout -b v2.0-refactor

# Verificar que estás en la nueva branch
git branch
```

### 2. Agregar cambios
```bash
git add .
git status
```

### 3. Commit
```bash
git commit -m "v2.0: Refactorización completa del sistema"
```

### 4. Push de la nueva branch
```bash
git push -u origin v2.0-refactor
```

### 5. Crear Pull Request en GitHub
1. Ve a tu repositorio en GitHub
2. Verás un banner "Compare & pull request"
3. Click en ese botón
4. Revisa los cambios
5. Click "Create pull request"
6. Una vez revisado, hace "Merge pull request"

---

## ⚠️ IMPORTANTE: Verificar .env NO se suba

### Antes de hacer push, SIEMPRE verificar:
```bash
# Ver qué archivos se van a subir
git status

# El archivo .env NO debe aparecer
# Si aparece, hacer:
echo ".env" >> .gitignore
git rm --cached .env  # Si ya lo agregaste por error
git add .gitignore
```

### Verificar .gitignore funcione
```bash
# Este comando NO debe mostrar .env
git ls-files | grep .env

# Debería estar vacío o solo mostrar .env.example
```

---

## 🔍 Troubleshooting Git

### Error: "fatal: not a git repository"
```bash
# Estás en el directorio correcto?
pwd

# Inicializar git
git init
```

### Error: "refusing to merge unrelated histories"
```bash
git pull origin main --allow-unrelated-histories
```

### Error: "failed to push some refs"
```bash
# Primero hacer pull
git pull origin main --rebase
git push origin main
```

### Cancelar cambios no deseados
```bash
# Ver cambios
git status

# Descartar cambios de un archivo
git checkout -- nombre_archivo

# Descartar TODOS los cambios (¡cuidado!)
git reset --hard HEAD
```

### Ver historial de commits
```bash
git log --oneline
```

### Ver diferencias antes de commit
```bash
git diff
```

---

## ✅ Checklist Final Antes de Push

- [ ] Archivo `.env` NO está en los archivos a subir
- [ ] `.gitignore` incluye `.env`
- [ ] Todos los archivos necesarios están agregados
- [ ] Commit message es descriptivo
- [ ] Estás en la branch correcta

---

## 🚀 Después del Push

### Para deployar en Railway desde GitHub:

1. **Railway Dashboard**
   - New Project
   - Deploy from GitHub repo
   - Seleccionar repositorio `vhelicopters`
   - Seleccionar branch `main`

2. **Configurar Variables**
   - TELEGRAM_BOT_TOKEN
   - TELEGRAM_CHAT_ID

3. **Deploy automático**
   - Railway detecta el Dockerfile
   - Build se inicia automáticamente
   - Logs disponibles en Railway dashboard

---

## 📞 Si algo sale mal

```bash
# Revisar logs de git
git log

# Ver estado actual
git status

# Ver branches
git branch -a

# Volver a un commit anterior (emergencia)
git reset --hard COMMIT_HASH
```

---

**¿Dudas? Ejecutá los comandos uno por uno y revisá el output**
