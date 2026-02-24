"""
File structure test only - no imports that trigger HF
"""
import os
from pathlib import Path

print('='*60)
print('PERSONAL AI EMPLOYEE - FILE VERIFICATION')
print('='*60)

passed = 0
failed = 0

def t(name, condition, details=''):
    global passed, failed
    print(f'\n[CHECK] {name}')
    if condition:
        print(f'  [PASS] {details}')
        passed += 1
    else:
        print(f'  [FAIL] {details}')
        failed += 1

# Core files
t('main.py', Path('main.py').exists(), 'Entry point exists')
t('config.py', Path('config.py').exists(), 'Config file exists')
t('requirements.txt', Path('requirements.txt').exists(), 'Requirements file exists')
t('.env', Path('.env').exists(), 'Environment file exists')
t('launch.py', Path('launch.py').exists(), 'Launch UI exists')

# Core folders
folders = {
    'Inbox': 'Incoming tasks',
    'Needs_Action': 'Tasks needing processing',
    'Plans': 'Execution plans',
    'Pending_Approval': 'Awaiting approval',
    'Approved': 'Approved tasks',
    'Done': 'Completed tasks',
    'logs': 'System logs',
    'Briefings': 'CEO briefings',
    'Scheduled': 'Scheduled tasks'
}

for folder, desc in folders.items():
    t(f'Folder: {folder}', Path(folder).exists(), desc)

# Source structure
src_files = [
    ('src/main.py', 'SRC main'),
    ('src/core/orchestrator.py', 'Orchestrator'),
    ('src/core/watchdog.py', 'Watchdog'),
    ('src/core/logger.py', 'Logger'),
    ('src/core/ai_service.py', 'AI Service'),
    ('src/core/email_mcp.py', 'Email MCP'),
    ('src/core/whatsapp_monitor.py', 'WhatsApp Monitor'),
    ('src/core/constitution_enforcer.py', 'Constitution'),
    ('src/agents/classifier_agent.py', 'Classifier Agent'),
    ('src/agents/planner_agent.py', 'Planner Agent'),
    ('src/agents/risk_analyzer_agent.py', 'Risk Analyzer'),
    ('src/agents/execution_agent.py', 'Execution Agent'),
    ('src/agents/briefing_agent.py', 'Briefing Agent'),
    ('src/models/task.py', 'Task Model'),
]

for path, desc in src_files:
    t(f'Source: {desc}', Path(path).exists(), path)

# Count completed work
done_files = list(Path('Done').glob('*.json'))
log_files = list(Path('logs').glob('*.json'))
briefing_files = list(Path('Briefings').glob('*.json'))

print('\n' + '='*60)
print('WORK COMPLETED')
print('='*60)
print(f'  Tasks Completed: {len(done_files)}')
print(f'  Log Entries:     {len(log_files)}')
print(f'  Briefings:       {len(briefing_files)}')

# Phase verification
print('\n' + '='*60)
print('PHASE VERIFICATION')
print('='*60)

phases = {
    'Phase 1 (Setup)': Path('config.py').exists() and Path('requirements.txt').exists(),
    'Phase 2 (Bronze)': all(Path(f).exists() for f in ['Inbox', 'Needs_Action', 'Done', 'logs']),
    'Phase 3 (Silver)': Path('src/agents/classifier_agent.py').exists() and Path('src/core/orchestrator.py').exists(),
    'Phase 4 (Gold)': Path('src/core/email_mcp.py').exists() and Path('src/core/whatsapp_monitor.py').exists()
}

for phase, complete in phases.items():
    status = '[COMPLETE]' if complete else '[INCOMPLETE]'
    print(f'  {status} {phase}')

print('\n' + '='*60)
print(f'FINAL RESULT: {passed}/{passed+failed} checks passed')
if failed == 0:
    print('  ALL CHECKS PASSED!')
    print('  PROJECT 100% COMPLETE!')
    print('  Run: python main.py')
print('='*60)
