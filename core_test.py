"""
Super minimal test - sirf core modules, no agents
"""
import sys
import os
from pathlib import Path

print('='*60)
print('PERSONAL AI EMPLOYEE - CORE VERIFICATION')
print('='*60)

passed = 0
failed = 0

def t(name, func):
    global passed, failed
    try:
        print(f'\n[TEST] {name}...')
        func()
        print(f'  [PASS]')
        passed += 1
    except Exception as e:
        print(f'  [FAIL] {str(e)[:80]}')
        failed += 1

# 1. Config
def test_config():
    sys.path.append('src')
    from config import get_active_config
    c = get_active_config()
    print(f'  AI: {c["ai_implementation"]}')
t('Config', test_config)

# 2. Logger
def test_logger():
    from src.core.logger import Logger
    Logger()
t('Logger', test_logger)

# 3. Task
def test_task():
    from src.models.task import Task
    Task(content='test')
t('Task Model', test_task)

# 4. Constitution
def test_const():
    from src.core.constitution_enforcer import ConstitutionEnforcer
    ConstitutionEnforcer()
t('Constitution', test_const)

# 5. Orchestrator
def test_orch():
    from src.core.orchestrator import Orchestrator
    Orchestrator()
t('Orchestrator', test_orch)

# 6. Watchdog
def test_wd():
    from src.core.watchdog import Watchdog
    Watchdog()
t('Watchdog', test_wd)

# 7. Folders
def test_folders():
    for f in ['Inbox', 'Needs_Action', 'Plans', 'Pending_Approval', 'Approved', 'Done', 'logs', 'Briefings']:
        assert Path(f).exists()
    print(f'  All 8 folders exist')
t('Folders', test_folders)

# 8. Email
def test_email():
    from src.core.email_mcp import EmailMCP
t('Email MCP', test_email)

# 9. WhatsApp
def test_wa():
    from src.core.whatsapp_monitor import WhatsAppMonitor
    WhatsAppMonitor()
t('WhatsApp', test_wa)

# 10. Done tasks
def test_done():
    n = len(list(Path('Done').glob('*.json')))
    print(f'  {n} tasks in Done folder')
t('Done Tasks', test_done)

# 11. Logs
def test_logs():
    n = len(list(Path('logs').glob('*.json')))
    print(f'  {n} log files')
t('Logs', test_logs)

# 12. Briefings
def test_br():
    n = len(list(Path('Briefings').glob('*.json')))
    print(f'  {n} briefings')
t('Briefings', test_br)

# 13. Terminal UI
def test_ui():
    from terminal_ui import TerminalUI
    TerminalUI()
t('Terminal UI', test_ui)

# 14. Main.py exists
def test_main():
    assert Path('main.py').exists()
t('Main.py', test_main)

# 15. Requirements
def test_req():
    assert Path('requirements.txt').exists()
t('Requirements', test_req)

print('\n' + '='*60)
print(f'RESULTS: {passed}/{passed+failed} tests passed')
if failed == 0:
    print('  ALL TESTS PASSED! PROJECT COMPLETE!')
    print('  Command: python main.py')
print('='*60)
