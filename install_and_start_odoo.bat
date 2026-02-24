@echo off
echo ================================================
echo    Installing and Starting Odoo with Docker
echo ================================================
echo.

REM Check if Docker is installed
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker is not installed!
    echo.
    echo Please install Docker Desktop from:
    echo https://www.docker.com/products/docker-desktop/
    echo.
    echo After installing Docker:
    echo 1. Run: docker run -d --name odoo -p 8069:8069 odoo:16.0
    echo 2. Then open: http://localhost:8069
    pause
    exit /b 1
)

echo [OK] Docker is installed
echo.

REM Check if Odoo container already exists
docker ps -a --filter "name=odoo" --format "{{.Names}}" | findstr "odoo" >nul 2>&1
if %errorlevel% equ 0 (
    echo [INFO] Odoo container already exists
    echo.
    set /p choice="Do you want to remove and recreate it? (y/n): "
    if /i "%choice%"=="y" (
        echo Removing existing container...
        docker rm -f odoo
    ) else (
        echo Starting existing container...
        docker start odoo
        goto open_browser
    )
)

echo Pulling Odoo image (this may take a few minutes)...
docker pull odoo:16.0

echo.
echo Creating Odoo data directory...
if not exist "odoo_data" mkdir odoo_data

echo.
echo Starting Odoo container...
docker run -d --name odoo ^
    -p 8069:8069 ^
    -v "%CD%\odoo_data:/var/lib/odoo" ^
    odoo:16.0

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Failed to start Odoo container
    pause
    exit /b 1
)

:open_browser
echo.
echo [OK] Odoo container started!
echo.
echo Waiting for Odoo to initialize (30 seconds)...
echo.

REM Wait for Odoo to start
timeout /t 30 /nobreak

echo.
echo Opening Odoo in browser...
start http://localhost:8069

echo.
echo ================================================
echo    Odoo is Now Running!
echo ================================================
echo.
echo URL: http://localhost:8069
echo Database: Create 'odoo_db'
echo Master Password: admin
echo Email: admin
echo Password: admin
echo.
echo To stop Odoo: docker stop odoo
echo To restart: docker start odoo
echo.
echo ================================================
echo.

REM Test Odoo connection
echo Testing Odoo connection...
python -c "import time; time.sleep(5); import requests; r = requests.get('http://localhost:8069'); print('Connection:', 'SUCCESS' if r.status_code == 200 else 'FAILED')" 2>nul

echo.
pause
