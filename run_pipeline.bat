@echo off
setlocal EnableDelayedExpansion
chcp 65001 >nul

cd /d "%~dp0"

REM Si se pasa --setup, crea el entorno virtual .venv e instala requirements.txt
if /I "%~1"=="--setup" (
    echo [SETUP] Creando entorno virtual en .venv ...
    python -m venv .venv
    if errorlevel 1 (
        echo [ERROR] No se pudo crear el entorno virtual con 'python -m venv .venv'.
        exit /b 1
    )
    echo [SETUP] Instalando dependencias desde requirements.txt ...
    ".venv\Scripts\python.exe" -m pip install --upgrade pip
    ".venv\Scripts\pip.exe" install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Fallo la instalacion de dependencias en .venv.
        exit /b 1
    )
    echo [OK] Entorno .venv configurado correctamente.
    shift
    if "%~1"=="" exit /b 0
)

REM Usar .venv si existe; de lo contrario usar el interprete python disponible en PATH
if exist ".venv\Scripts\python.exe" (
    set "PYTHON_BIN=.venv\Scripts\python.exe"
) else (
    set "PYTHON_BIN=python"
)

"%PYTHON_BIN%" run_pipeline.py %*
exit /b %ERRORLEVEL%
