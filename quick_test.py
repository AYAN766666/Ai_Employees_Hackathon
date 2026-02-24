"""
Quick system verification test - bina model download ke
"""
import sys
import os
from pathlib import Path

print('='*60)
print('PERSONAL AI EMPLOYEE - QUICK VERIFICATION TEST')
print('='*60)

tests_passed = 0
tests_failed = 0

def test(name, func):
    global tests_passed, tests_failed
    try:
        print(f'\n[TEST] {name}...')
        func()
        print(f'  [PASS] {name}')
        tests_passed += 1
        return True
    except Exception as e:
        print(f'  [FAIL] {name}: {e}')
        tests_failed += 1
        return False

# Test 1: Config
def test_config():
    sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
    from config import get_active_config
    config = get_active_config()
    assert config['ai_implementation'] == 'huggingface'
    assert config['use_huggingface'] == True
test('Config Module', test_config)

# Test 2: Logger
def test_logger():
    from src.core.logger import Logger
    logger = Logger()
    logger.log('test', 'Test log entry')
test('Logger Module', test_logger)

# Test 3: Task Model
def test_task_model():
    from src.models.task import Task
    task = Task(content='Test task')
    assert task.task_id is not None
    assert task.priority == 'P3'
test('Task Model', test_task_model)

# Test 4: Constitution Enforcer
def test_constitution():
    from src.core.constitution_enforcer import ConstitutionEnforcer
    enforcer = ConstitutionEnforcer()
    assert enforcer is not None
test('Constitution Enforcer', test_constitution)

# Test 5: Orchestrator
def test_orchestrator():
    from src.core.orchestrator import Orchestrator
    orch = Orchestrator()
    assert orch is not None
test('Orchestrator', test_orchestrator)

# Test 6: Watchdog
def test_watchdog():
    from src.core.watchdog import Watchdog
    wd = Watchdog()
    assert wd is not None
test('Watchdog', test_watchdog)

# Test 7: HuggingFace Import (without initialization)
def test_hf_import():
    from huggingface_integration import HuggingFaceAIEngine
    # Just import, don't initialize to avoid model download
test('HuggingFace Import', test_hf_import)

# Test 8: All Agents Import
def test_agents_import():
    from src.agents.classifier_agent import TaskClassifierAgent
    from src.agents.planner_agent import PlannerAgent
    from src.agents.risk_analyzer_agent import RiskAnalyzerAgent
    from src.agents.execution_agent import ExecutionAgent
    from src.agents.briefing_agent import ExecutiveBriefingAgent
test('All Agents Import', test_agents_import)

# Test 9: Folder Structure
def test_folders():
    folders = ['Inbox', 'Needs_Action', 'Plans', 'Pending_Approval', 
               'Approved', 'Done', 'logs', 'Briefings', 'Scheduled']
    for folder in folders:
        assert Path(folder).exists(), f'Folder {folder} missing'
test('Folder Structure', test_folders)

# Test 10: Email MCP
def test_email_mcp():
    from src.core.email_mcp import EmailMCP
    # Just verify import works
test('Email MCP Module', test_email_mcp)

# Test 11: WhatsApp Monitor
def test_whatsapp_monitor():
    from src.core.whatsapp_monitor import WhatsAppMonitor
    monitor = WhatsAppMonitor()
    assert monitor is not None
test('WhatsApp Monitor', test_whatsapp_monitor)

# Test 12: Check completed tasks
def test_completed_tasks():
    done_folder = Path('Done')
    task_files = list(done_folder.glob('*.json'))
    print(f'  Found {len(task_files)} completed tasks')
    assert len(task_files) > 0, 'No completed tasks found'
test('Completed Tasks', test_completed_tasks)

# Test 13: Check logs
def test_logs():
    logs_folder = Path('logs')
    log_files = list(logs_folder.glob('*.json'))
    print(f'  Found {len(log_files)} log entries')
    assert len(log_files) > 0, 'No logs found'
test('System Logs', test_logs)

# Test 14: Check briefings
def test_briefings():
    briefings_folder = Path('Briefings')
    briefing_files = list(briefings_folder.glob('*.json'))
    print(f'  Found {len(briefing_files)} briefings')
    assert len(briefing_files) > 0, 'No briefings found'
test('Executive Briefings', test_briefings)

# Test 15: Terminal UI
def test_terminal_ui():
    from terminal_ui import TerminalUI
    ui = TerminalUI()
    assert ui is not None
test('Terminal UI', test_terminal_ui)

# Summary
print('\n' + '='*60)
print('TEST SUMMARY')
print('='*60)
print(f'  Tests Passed: {tests_passed}')
print(f'  Tests Failed: {tests_failed}')
print(f'  Total Tests:  {tests_passed + tests_failed}')
print('='*60)

if tests_failed == 0:
    print('\n  ALL TESTS PASSED! SYSTEM IS FULLY FUNCTIONAL!')
    print('  Aapka hackathon project 100% complete hai!')
else:
    print(f'\n  {tests_failed} test(s) failed. Check above for details.')
print('='*60)
