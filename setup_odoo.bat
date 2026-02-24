@echo off
echo ================================================
echo    Setting Up Odoo for Personal AI Employee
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
    echo After installing Docker, run this script again.
    pause
    exit /b 1
)

echo [OK] Docker is installed
echo.

REM Create Odoo data directory
if not exist "odoo_data" (
    mkdir odoo_data
    echo [OK] Created odoo_data directory
)

REM Create Odoo configuration
echo Creating Odoo configuration...
(
echo [options]
echo admin_passwd = admin
echo db_host = False
echo db_port = False
echo db_user = odoo
echo db_password = odoo
echo data_dir = /mnt/extra-addons
echo addons_path = /mnt/extra-addons
echo logfile = /var/log/odoo/odoo.log
echo log_level = info
) > odoo.conf

echo [OK] Created Odoo configuration
echo.

echo Starting Odoo with Docker...
docker run -d ^
    --name odoo_community ^
    -p 8069:8069 ^
    -v %CD%\odoo_data:/mnt/extra-addons ^
    -v %CD%\odoo.conf:/etc/odoo/odoo.conf ^
    -e ODOO_ADMIN_PASSWD=admin ^
    -e ODOO_DB=odoo_db ^
    odoo:16.0

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Failed to start Odoo container
    echo.
    echo You can also try installing Odoo manually:
    echo 1. Download from https://www.odoo.com/page/download
    echo 2. Or use: pip install odoo
    pause
    exit /b 1
)

echo.
echo [OK] Odoo container started successfully!
echo.
echo ================================================
echo    Odoo is now running!
echo ================================================
echo.
echo Access Odoo at: http://localhost:8069
echo Master Password: admin
echo Database: odoo_db
echo.
echo Wait 30-60 seconds for Odoo to fully start...
echo.

REM Wait for Odoo to start
timeout /t 5 /nobreak >nul

REM Open Odoo in browser
start http://localhost:8069

echo [OK] Opened Odoo in your browser
echo.
echo To stop Odoo: docker stop odoo_community
echo To restart: docker start odoo_community
echo.

REM Update .env file
echo.
echo Updating .env file with Odoo credentials...
(
echo # Odoo Configuration
echo ODOO_URL=http://localhost:8069
echo ODOO_DB=odoo_db
echo ODOO_USERNAME=admin
echo ODOO_PASSWORD=admin
) >> .env

echo [OK] .env file updated with Odoo credentials
echo.
echo ================================================
echo    Setup Complete!
echo ================================================
echo.
pause
