#!/usr/bin/env bash
# Inicialización automática de Frío-Austral Track (Linux / macOS).
set -e
RAIZ="$(cd "$(dirname "$0")" && pwd)"

echo '============================================================'
echo '  FRIO-AUSTRAL TRACK - Inicializacion automatica'
echo '============================================================'

command -v python3 >/dev/null || { echo 'ERROR: python3 no encontrado'; exit 1; }
command -v node >/dev/null || { echo 'ERROR: node no encontrado'; exit 1; }

echo '[1/6] Entorno virtual del backend'
cd "$RAIZ/backend"
[ -d .venv ] || python3 -m venv .venv

echo '[2/6] Dependencias del backend'
.venv/bin/pip install --quiet --upgrade pip
.venv/bin/pip install --quiet -r requirements.txt

echo '[3/6] Archivo de entorno'
if [ ! -f .env ]; then
  cp .env.example .env
  echo '  ADVERTENCIA: revise backend/.env con sus credenciales de MySQL.'
fi

echo '[4/6] Migraciones y datos de prueba'
.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_demo

echo '[5/6] Dependencias del frontend'
cd "$RAIZ/frontend"
[ -d node_modules ] || npm install

echo '[6/6] Levantando servicios'
cd "$RAIZ/backend"
.venv/bin/python manage.py runserver &
PID_API=$!
cd "$RAIZ/frontend"
npm run dev &
PID_WEB=$!

cleanup() {
  echo
  echo 'Deteniendo servicios...'
  kill "$PID_API" "$PID_WEB" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

echo
echo '  Backend  : http://127.0.0.1:8000/api/'
echo '  Frontend : http://localhost:5173'
echo '  Usuarios : admin/Admin12345 - operaciones/Ops12345 - conductor/Conductor123'
echo '  Ctrl+C para detener ambos servicios.'
wait
