#!/usr/bin/env python3
"""
Process email tasks specifically from the Approved folder
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.core.task_processor import TaskProcessor


def process_approved_emails():
    """Process any email tasks in the Approved folder"""
    print("Processing email tasks in Approved folder...")

    task_processor = TaskProcessor()

    # Show system status
    status = task_processor.get_system_status()
    print("System Status:")
    for folder, count in status['folders'].items():
        print(f"  {folder}: {count}")

    # Process tasks in approved folder
    result = task_processor.process_tasks_in_folder("approved")
    print(f"\nProcessed {result['processed_count']} tasks from Approved folder")

    for i, task_result in enumerate(result['results']):
        print(f"  Task {i+1}: {task_result.get('status', 'unknown')}")
        if task_result.get('status') == 'error':
            print(f"    Error: {task_result.get('message', 'Unknown error')}")
        elif 'execution_result' in task_result:
            exec_result = task_result['execution_result']
            print(f"    Execution: {exec_result.get('status', 'unknown')}")
            if exec_result.get('status') == 'error':
                print(f"    Error: {exec_result.get('message', 'Unknown error')}")

    # Show updated status
    updated_status = task_processor.get_system_status()
    print("\nUpdated System Status:")
    for folder, count in updated_status['folders'].items():
        print(f"  {folder}: {count}")


if __name__ == "__main__":
    process_approved_emails()