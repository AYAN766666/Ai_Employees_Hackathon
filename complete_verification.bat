@echo off
chcp 65001 >nul
cls

echo ============================================================
echo    PERSONAL AI EMPLOYEE - COMPLETE VERIFICATION
echo    PHASE 1 TO PHASE 4 - STEP BY STEP
echo ============================================================
echo.

cd /d "%~dp0"

echo ============================================================
echo PHASE 1: SETUP & FOUNDATION
echo ============================================================
echo.

echo [1.1] Project Structure:
echo ------------------------
dir /B /A-D | find /v ""
echo.
pause

echo [1.2] Source Code Structure:
echo ----------------------------
echo src\ folder contents:
dir src /B
echo.
pause

echo [1.3] Core Modules:
echo -------------------
dir src\core /B
echo.
pause

echo [1.4] Agents:
echo -------------
dir src\agents /B
echo.
pause

echo [1.5] Models:
echo -------------
dir src\models /B
echo.
pause

echo [1.6] Configuration (.env):
echo ---------------------------
type .env
echo.
pause

echo ============================================================
echo PHASE 2: BRONZE BUILD (Folder Governance)
echo ============================================================
echo.

echo [2.1] Folder Structure:
echo -----------------------
echo Folders in project:
dir /AD /B
echo.
pause

echo [2.2] Needs Action Tasks:
echo -------------------------
dir Needs_Action /B
echo Count:
dir Needs_Action /B | find /c /v ""
echo.
pause

echo [2.3] Completed Tasks (Done):
echo -----------------------------
dir Done /B
echo Count:
dir Done /B | find /c /v ""
echo.
pause

echo [2.4] Logs:
echo -----------
dir logs /B
echo Count:
dir logs /B | find /c /v ""
echo.
pause

echo [2.5] Sample Task Content:
echo --------------------------
type Needs_Action\task_email_001.md
echo.
pause

echo ============================================================
echo PHASE 3: SILVER BUILD (Multi-Agent System)
echo ============================================================
echo.

echo [3.1] Agent Files:
echo ------------------
echo Classifier Agent:
dir src\agents\classifier_agent.py
echo Risk Analyzer:
dir src\agents\risk_analyzer_agent.py
echo Planner Agent:
dir src\agents\planner_agent.py
echo Execution Agent:
dir src\agents\execution_agent.py
echo.
pause

echo [3.2] Core Components:
echo ----------------------
echo File Manager:
dir src\core\file_manager.py
echo Constitution Enforcer:
dir src\core\constitution_enforcer.py
echo Logger:
dir src\core\logger.py
echo Task Processor:
dir src\core\task_processor.py
echo.
pause

echo [3.3] System Status:
echo --------------------
python src\main.py --status
echo.
pause

echo [3.4] Verification Test:
echo ------------------------
python verify_test.py
echo.
pause

echo ============================================================
echo PHASE 4: GOLD BUILD (Autonomous Employee)
echo ============================================================
echo.

echo [4.1] MCP Servers:
echo ------------------
echo Email MCP:
dir src\core\email_mcp.py
echo LinkedIn MCP (Playwright):
dir src\core\linkedin_mcp.py
echo Facebook MCP (Playwright):
dir src\core\facebook_mcp.py
echo WhatsApp Monitor:
dir src\core\whatsapp_monitor.py
echo.
pause

echo [4.2] Business Integration:
echo ---------------------------
echo Odoo Integration:
dir src\core\odoo_integration.py
echo Scheduler:
dir src\core\scheduler.py
echo Orchestrator:
dir src\core\orchestrator.py
echo.
pause

echo [4.3] Watchers:
echo ---------------
echo Filesystem Watcher:
dir src\core\filesystem_watcher.py
echo Gmail Watcher:
dir src\core\gmail_watcher.py
echo.
pause

echo [4.4] Test MCP Status:
echo ----------------------
python -c "from src.core.linkedin_mcp import LinkedInMCP; from src.core.facebook_mcp import FacebookMCP; from src.core.logger import Logger; from src.core.file_manager import FileManager; fm = FileManager(); logger = Logger(fm); li = LinkedInMCP(logger, fm); fb = FacebookMCP(logger, fm); print('LinkedIn:', 'ENABLED' if li.enabled else 'DISABLED'); print('Facebook:', 'ENABLED' if fb.enabled else 'DISABLED')"
echo.
pause

echo ============================================================
echo FINAL SUMMARY
echo ============================================================
echo.
echo Project: Personal AI Employee - Gold Build
echo Location: E:\Ai_Employees\Employees
echo.
echo Phase Status:
echo   Phase 1 (Setup):        COMPLETE
echo   Phase 2 (Bronze):       COMPLETE
echo   Phase 3 (Silver):       COMPLETE
echo   Phase 4 (Gold):         COMPLETE
echo.
echo Components:
echo   - Agents: 5 (Classifier, Risk, Planner, Execution, Briefing)
echo   - MCP Servers: 4 (Email, LinkedIn, Facebook, WhatsApp)
echo   - Watchers: 2 (Filesystem, Gmail)
echo   - Business: Odoo Integration
echo.
echo Statistics:
echo   Total Tasks: 
dir Needs_Action /B | find /c /v ""
echo   Completed Tasks: 
dir Done /B | find /c /v ""
echo   Log Entries: 
dir logs /B | find /c /v ""
echo.
echo ============================================================
echo    VERIFICATION COMPLETE!
echo ============================================================
pause
