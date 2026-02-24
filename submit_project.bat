@echo off
chcp 65001 >nul
cls

echo ============================================================
echo    PERSONAL AI EMPLOYEE - GOLD BUILD
echo    PROJECT SUBMISSION DEMO
echo ============================================================
echo.
echo Running Project Submission Tests...
echo.

cd /d "%~dp0"

echo ============================================================
echo STEP 1: System Status Check
echo ============================================================
echo.
python src\main.py --status
echo.
pause

echo ============================================================
echo STEP 2: Obsidian Vault - Needs Action Folder
echo ============================================================
echo.
dir Needs_Action /B
echo.
pause

echo ============================================================
echo STEP 3: Obsidian Vault - Done Folder (Completed Tasks)
echo ============================================================
echo.
dir Done /B
echo.
echo Total Completed Tasks:
dir Done /B | find /c /v ""
echo.
pause

echo ============================================================
echo STEP 4: Logs Folder
echo ============================================================
echo.
dir logs /B
echo.
echo Total Log Entries:
dir logs /B | find /c /v ""
echo.
pause

echo ============================================================
echo STEP 5: Sample Task Content
echo ============================================================
echo.
type Needs_Action\task_email_001.md
echo.
pause

echo ============================================================
echo STEP 6: Verification Test
echo ============================================================
echo.
python verify_test.py
echo.
pause

echo ============================================================
echo STEP 7: Project Summary
echo ============================================================
echo.
type README.md
echo.
pause

echo ============================================================
echo    PROJECT SUBMISSION COMPLETE!
echo ============================================================
echo.
echo Summary:
echo - Obsidian Vault: E:\Ai_Employees\Employees
echo - Total Tasks: 29
echo - Completed: 28
echo - Pending: 1
echo - Logs: 332+
echo - Phases: 4/4 Complete (Gold Build)
echo - LinkedIn: Browser Automation (Playwright)
echo - Facebook: Browser Automation (Playwright)
echo - Email: Gmail API
echo - WhatsApp: Meta API
echo.
echo ============================================================
pause
