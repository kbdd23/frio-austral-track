@echo off
setlocal enabledelayedexpansion
title Frio-Austral Track - Inicializacion
set "RAIZ=%~dp0"
set "LOG=%RAIZ%iniciar.log"
if exist "%LOG%" del "%LOG%" >nul 2>&1

echo ============================================================
echo   FRIO-AUSTRAL TRACK - Inicializacion automatica
echo ============================================================
echo.

call :verificar_python
if errorlevel 1 goto :fin_error
call :verificar_node
if errorlevel 1 goto :fin_error
call :preparar_venv
if errorlevel 1 goto :fin_error
call :instalar_dependencias
if errorlevel 1 goto :fin_error
call :preparar_env
if errorlevel 1 goto :fin_error
call :verificar_entorno
if errorlevel 1 goto :fin_error
call :migrar
if errorlevel 1 goto :fin_error
call :preparar_frontend
if errorlevel 1 goto :fin_error
call :levantar
if errorlevel 1 goto :fin_error

goto :fin_ok


:verificar_python
echo [1/8] Verificando Python...
where python >nul 2>nul
if errorlevel 1 (
    echo   ERROR: Python no esta instalado o no esta en el PATH.
    exit /b 1
)
for /f "delims=" %%v in ('python --version 2^>^&1') do set "PYVER=%%v"
echo !PYVER! | findstr /i "was not found no se encontro no se encontr" >nul
if not errorlevel 1 (
    echo   ERROR: "python" apunta al alias de Microsoft Store, no a una instalacion real.
    echo   Instale Python 3.10+ desde python.org y desactive el alias en Configuracion.
    exit /b 1
)
echo   !PYVER!
exit /b 0


:verificar_node
echo [2/8] Verificando Node.js...
where node >nul 2>nul
if errorlevel 1 (
    echo   ERROR: Node.js no esta instalado o no esta en el PATH.
    echo   Instale Node.js 18+ desde nodejs.org y reabra la consola.
    exit /b 1
)
for /f "delims=" %%v in ('node --version 2^>^&1') do set "NODEVER=%%v"
echo   Node !NODEVER!
exit /b 0


:preparar_venv
echo [3/8] Preparando entorno virtual...
pushd "%RAIZ%backend"
if not exist ".venv\Scripts\python.exe" (
    if exist ".venv" rmdir /s /q ".venv"
    python -m venv .venv
    if errorlevel 1 (
        echo   ERROR: no se pudo crear el entorno virtual.
        popd
        exit /b 1
    )
)
popd
exit /b 0


:instalar_dependencias
echo [4/8] Instalando dependencias del backend...
pushd "%RAIZ%backend"
".venv\Scripts\python.exe" -m pip install --upgrade pip >> "%LOG%" 2>&1
".venv\Scripts\python.exe" -m pip install -r requirements.txt >> "%LOG%" 2>&1
if errorlevel 1 (
    echo   Reintentando instalacion sin cache...
    ".venv\Scripts\python.exe" -m pip install --no-cache-dir -r requirements.txt >> "%LOG%" 2>&1
    if errorlevel 1 (
        echo   ERROR: no se pudieron instalar las dependencias.
        echo   Revise la conexion a internet y backend\requirements.txt
        popd
        exit /b 1
    )
)
popd
exit /b 0


:preparar_env
echo [5/8] Preparando archivo .env...
pushd "%RAIZ%backend"
if not exist ".env" (
    copy ".env.example" ".env" >nul
    echo   Creado backend\.env desde .env.example
    echo   Revise DB_USER y DB_PASSWORD antes de continuar.
)
popd
exit /b 0


:verificar_entorno
echo [6/8] Verificando MySQL, Node y puertos...
pushd "%RAIZ%backend"
".venv\Scripts\python.exe" verificar_entorno.py
if errorlevel 1 (
    echo.
    echo   ERROR: la verificacion del entorno fallo.
    echo   Corrija lo indicado arriba y vuelva a ejecutar este archivo.
    popd
    exit /b 1
)
popd
exit /b 0


:migrar
echo [7/8] Aplicando migraciones y datos de prueba...
pushd "%RAIZ%backend"
".venv\Scripts\python.exe" manage.py migrate >> "%LOG%" 2>&1
if errorlevel 1 (
    echo   ERROR: fallo la migracion. Revise MySQL y backend\.env
    echo   Detalle completo en %LOG%
    popd
    exit /b 1
)
".venv\Scripts\python.exe" manage.py seed_demo >> "%LOG%" 2>&1
if errorlevel 1 (
    echo   ERROR: fallo la carga de datos de prueba. Detalle en %LOG%
    popd
    exit /b 1
)
popd
exit /b 0


:preparar_frontend
echo [8/8] Preparando frontend...
pushd "%RAIZ%frontend"
if not exist "node_modules" (
    call npm install >> "%LOG%" 2>&1
    if errorlevel 1 (
        echo   Reintentando npm install desde cero...
        if exist "node_modules" rmdir /s /q "node_modules"
        call npm install >> "%LOG%" 2>&1
        if errorlevel 1 (
            echo   ERROR: fallo npm install. Detalle en %LOG%
            popd
            exit /b 1
        )
    )
)
popd
exit /b 0


:levantar
echo.
echo Levantando servicios en ventanas separadas...
pushd "%RAIZ%backend"
start "Frio-Austral API" cmd /k ".venv\Scripts\python.exe manage.py runserver"
popd
timeout /t 3 >nul
pushd "%RAIZ%frontend"
start "Frio-Austral Web" cmd /k "npm run dev"
popd
exit /b 0


:fin_ok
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
exit /b 0


:fin_error
echo.
echo La inicializacion se detuvo. Revise los mensajes anteriores.
echo Registro detallado: %LOG%
pause
endlocal
exit /b 1
