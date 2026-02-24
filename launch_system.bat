@echo off
title Personal AI Employee - Platinum Build

echo.
echo ================================================
echo      PERSONAL AI EMPLOYEE - PLATINUM BUILD
echo ================================================
echo.
echo Project Status: [COMPLETED] - All 5 Phases Implemented
echo Current Phase: [PLATINUM BUILD] - PRODUCTION READY
echo Architecture: 4-Layer (Watchers, Brain, MCP Servers, Memory)
echo ================================================
echo.

:menu
echo.
echo Select Launch Option:
echo.
echo 1. Interactive Menu (Recommended)
echo 2. Direct Launch (Standard)
echo 3. Professional UI
echo 4. Headless Mode
echo 5. Memory-Efficient Mode
echo 6. Mock Implementation (Lowest Resource)
echo 7. Generate Configuration
echo 8. Run Basic Test
echo 9. Exit
echo.
set /p choice="Enter your choice (1-9): "

if "%choice%"=="1" goto option1
if "%choice%"=="2" goto option2
if "%choice%"=="3" goto option3
if "%choice%"=="4" goto option4
if "%choice%"=="5" goto option5
if "%choice%"=="6" goto option6
if "%choice%"=="7" goto option7
if "%choice%"=="8" goto option8
if "%choice%"=="9" goto option9

echo Invalid choice. Please try again.
goto menu

:option1
echo.
echo Starting Interactive Menu...
python run.py
pause
goto menu

:option2
echo.
echo Starting Direct Launch...
python main.py
pause
goto menu

:option3
echo.
echo Starting Professional UI...
python launch.py
pause
goto menu

:option4
echo.
echo Starting Headless Mode...
python start_headless.py
pause
goto menu

:option5
echo.
echo Starting Memory-Efficient Mode...
python start_headless_memory_efficient.py
pause
goto menu

:option6
echo.
echo Starting Mock Implementation...
python start_mock.py
pause
goto menu

:option7
echo.
echo Generating Configuration...
python main.py --config
pause
goto menu

:option8
echo.
echo Running Basic Test...
python run_main_test.py
pause
goto menu

:option9
echo.
echo Exiting...
exit /b