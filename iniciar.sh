#!/usr/bin/env bash
# Inicialización automática de Frío-Austral Track (Linux / macOS).
# Verifica herramientas, instala dependencias, prepara la base y levanta ambos servicios.
set -uo pipefail

RAIZ="$(cd "$(dirname "$0")" && pwd)"
LOG="$RAIZ/iniciar.log"
: > "$LOG"

ok() { printf '  OK    %s\n' "$1"; }
info() { printf '  ...   %s\n' "$1"; }
registrar() { printf '%s\n' "$*" >> "$LOG"; }
fallo() {
  printf '\n  ERROR: %s\n' "$1"
  printf '  Detalle completo en: %s\n' "$LOG"
  exit 1
}

echo '============================================================'
echo '  FRIO-AUSTRAL TRACK - Inicializacion automatica'
echo '============================================================'

info 'Verificando herramientas base'
command -v python3 >/dev/null 2>&1 || fallo 'Python 3 no esta instalado o no esta en el PATH'
command -v node >/dev/null 2>&1 || fallo 'Node.js no esta instalado o no esta en el PATH'
command -v npm >/dev/null 2>&1 || fallo 'npm no esta instalado'
ok "Python $(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:3])))' 2>/dev/null)"
ok "Node $(node --version 2>/dev/null)"

cd "$RAIZ/backend" 2>/dev/null || fallo 'No se encontro la carpeta backend'

info 'Preparando entorno virtual'
if [ ! -x .venv/bin/python ]; then
  rm -rf .venv
  python3 -m venv .venv >> "$LOG" 2>&1 || fallo 'No se pudo crear el entorno virtual (instale python3-venv)'
fi
ok 'Entorno virtual listo'

info 'Instalando dependencias del backend'
.venv/bin/python -m pip install --upgrade pip >> "$LOG" 2>&1 || fallo 'Fallo la actualizacion de pip'
if ! .venv/bin/python -m pip install -r requirements.txt >> "$LOG" 2>&1; then
  info 'Reintentando sin cache'
  .venv/bin/python -m pip install --no-cache-dir -r requirements.txt >> "$LOG" 2>&1 \
    || fallo 'No se pudieron instalar las dependencias (revise la conexion a internet)'
fi
ok 'Dependencias instaladas'

if [ ! -f .env ]; then
  cp .env.example .env
  info 'Creado backend/.env desde .env.example (revise DB_USER y DB_PASSWORD)'
fi

info 'Verificando MySQL, Node y puertos'
if ! .venv/bin/python verificar_entorno.py; then
  printf '\n'
  fallo 'La verificacion del entorno fallo. Corrija lo indicado arriba y vuelva a intentar.'
fi
.venv/bin/python verificar_entorno.py >> "$LOG" 2>&1
ok 'Entorno verificado'

info 'Aplicando migraciones'
.venv/bin/python manage.py migrate >> "$LOG" 2>&1 || fallo 'Fallo la migracion. Revise MySQL y backend/.env'
ok 'Migraciones aplicadas'

info 'Cargando datos de prueba'
.venv/bin/python manage.py seed_demo >> "$LOG" 2>&1 || fallo 'Fallo la carga de datos de prueba'
ok 'Datos de prueba cargados'

cd "$RAIZ/frontend" 2>/dev/null || fallo 'No se encontro la carpeta frontend'
info 'Instalando dependencias del frontend'
if [ ! -d node_modules ]; then
  if ! npm install >> "$LOG" 2>&1; then
    info 'Reintentando npm install desde cero'
    rm -rf node_modules
    npm install >> "$LOG" 2>&1 || fallo 'Fallo npm install (revise la conexion a internet)'
  fi
fi
ok 'Dependencias del frontend listas'

info 'Levantando servicios'
cd "$RAIZ/backend"
.venv/bin/python manage.py runserver 127.0.0.1:8000 >> "$LOG" 2>&1 &
PID_API=$!
cd "$RAIZ/frontend"
npm run dev >> "$LOG" 2>&1 &
PID_WEB=$!

limpiar() {
  echo
  echo '  Deteniendo servicios...'
  kill "$PID_API" "$PID_WEB" 2>/dev/null || true
  wait "$PID_API" "$PID_WEB" 2>/dev/null || true
}
trap limpiar EXIT INT TERM

for _ in $(seq 1 20); do
  if .venv/bin/python -c "
import socket, sys
s = socket.socket()
try:
    s.connect(('127.0.0.1', 8000))
except OSError:
    sys.exit(1)
finally:
    s.close()
" 2>/dev/null; then break; fi
  sleep 1
done

echo
echo '============================================================'
echo '  Backend  : http://127.0.0.1:8000/api/'
echo '  Frontend : http://localhost:5173'
echo '  Usuarios : admin/Admin12345 - operaciones/Ops12345 - conductor/Conductor123'
echo '  Ctrl+C para detener ambos servicios.'
echo '============================================================'

wait
