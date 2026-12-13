@echo off
setlocal enabledelayedexpansion
title Frio-Austral Track - Inicializacion
set "RAIZ=%~dp0"

echo ============================================================
echo   FRIO-AUSTRAL TRACK - Inicializacion automatica
echo ============================================================
echo.

echo [1/7] Verificando Python...
where python >nul 2>nul
if errorlevel 1 (
    echo   ERROR: Python no esta instalado o no esta en el PATH.
    pause
    exit /b 1
)
python --version

echo [2/7] Verificando Node.js...
where node >nul 2>nul
if errorlevel 1 (
    echo   ERROR: Node.js no esta instalado o no esta en el PATH.
    pause
    exit /b 1
)
node --version

echo [3/7] Preparando entorno virtual del backend...
pushd "%RAIZ%backend"
if not exist ".venv" (
    python -m venv .venv
    if errorlevel 1 (
        echo   ERROR: no se pudo crear el entorno virtual.
        popd
        pause
        exit /b 1
    )
)

echo [4/7] Instalando dependencias del backend...
".venv\Scripts\python.exe" -m pip install --quiet --upgrade pip
".venv\Scripts\python.exe" -m pip install --quiet -r requirements.txt
if errorlevel 1 (
    echo   ERROR: fallo la instalacion de dependencias.
    popd
    pause
    exit /b 1
)

if not exist ".env" (
    echo [5/7] Creando .env desde .env.example...
    copy ".env.example" ".env" >nul
    echo   ADVERTENCIA: revise backend\.env con sus credenciales de MySQL.
) else (
    echo [5/7] Archivo .env encontrado.
)

echo [6/7] Aplicando migraciones y datos de prueba...
".venv\Scripts\python.exe" manage.py migrate
if errorlevel 1 (
    echo   ERROR: fallo la migracion. Verifique MySQL y backend\.env
    popd
    pause
    exit /b 1
)
".venv\Scripts\python.exe" manage.py seed_demo
popd

echo [7/7] Preparando frontend...
pushd "%RAIZ%frontend"
if not exist "node_modules" (
    call npm install
    if errorlevel 1 (
        echo   ERROR: fallo npm install.
        popd
        pause
        exit /b 1
    )
)
popd

echo.
echo Levantando servicios en ventanas separadas...
pushd "%RAIZ%backend"
start "Frio-Austral API" cmd /k ".venv\Scripts\python.exe manage.py runserver"
popd
timeout /t 3 >nul
pushd "%RAIZ%frontend"
start "Frio-Austral Web" cmd /k "npm run dev"
popd

echo.
echo ============================================================
echo   Backend  : http://127.0.0.1:8000/api/
echo   Frontend : http://localhost:5173
echo.
echo   Usuarios de prueba:
echo     admin       / Admin12345
echo     operaciones / Ops12345
echo     conductor   / Conductor123
echo ============================================================
pause
endlocal
