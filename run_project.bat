@echo off
echo.
echo ================================================
echo    Personal AI Employee - Gold Build
echo ================================================
echo.
echo Welcome to the Personal AI Employee System!
echo This is a complete implementation with all 4 phases:
echo - Setup & Foundation (Complete)
echo - Bronze Build (Complete)
echo - Silver Build (Complete)
echo - Gold Build (Complete)
echo.
echo Project Status: ✅ PRODUCTION READY
echo Current Phase: 🏆 Gold Build
echo Architecture: 4-Layer (Watchers, Brain, MCP, Memory)
echo AI Implementation: Gemini Pro
echo.
echo ================================================
echo            Launch Options:
echo ================================================
echo 1. Launch with Professional UI (Recommended)
echo 2. Launch in Headless Mode
echo 3. Generate Configuration File
echo 4. View Project Status
echo 5. Exit
echo.
choice /C 12345 /M "Select an option"

if errorlevel 5 goto exit
if errorlevel 4 goto view_status
if errorlevel 3 goto generate_config
if errorlevel 2 goto headless
if errorlevel 1 goto ui

:ui
echo.
echo Launching Personal AI Employee with Professional UI...
python launch.py
goto end

:headless
echo.
echo Launching Personal AI Employee in Headless Mode...
python main.py
goto end

:generate_config
echo.
echo Generating configuration file...
python main.py --config
pause
goto end

:view_status
echo.
type PROJECT_STATUS_REPORT.md
pause
goto end

:exit
echo.
echo Thank you for using Personal AI Employee System!
echo Exiting...

:end
pause
