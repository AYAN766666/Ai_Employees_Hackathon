#!/usr/bin/env python3
"""
Approve and process the WhatsApp message task
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.core.task_processor import TaskProcessor


def approve_and_process_whatsapp_task():
    """Approve the pending WhatsApp task and process it"""
    print("Approving and Processing WhatsApp Task...")
    print("="*50)

    task_processor = TaskProcessor()

    # Get all tasks in Pending Approval folder
    pending_task_ids = task_processor.file_manager.list_tasks_in_folder("pending_approval")

    if not pending_task_ids:
        print("No tasks found in Pending Approval folder.")
        # Let's also check the needs_action folder in case it's there
        needs_action_ids = task_processor.file_manager.list_tasks_in_folder("needs_action")
        if needs_action_ids:
            print(f"Found {len(needs_action_ids)} tasks in Needs Action folder:")
            for task_id in needs_action_ids:
                print(f"  - {task_id}")
        return

    print(f"Found {len(pending_task_ids)} task(s) in Pending Approval folder:")

    for task_id in pending_task_ids:
        print(f"  Processing task: {task_id}")

        # Read the task from pending approval folder
        task = task_processor.file_manager.read_task_file(task_id, "pending_approval")

        if not task:
            print(f"    Could not read task {task_id}")
            continue

        print(f"    Content preview: {task.content[:100]}...")
        print(f"    Category: {task.category}")
        print(f"    Current status: {task.approval_status}")

        # Approve and process the task
        result = task_processor.process_approved_task(task_id)

        print(f"    Approval processing result: {result.get('status', 'unknown')}")
        if result.get('status') == 'success':
            print(f"    Task approved and processed successfully!")
            if 'execution_result' in result:
                exec_result = result['execution_result']
                print(f"    Execution status: {exec_result.get('status', 'unknown')}")
        else:
            print(f"    Error: {result.get('message', 'Unknown error')}")
        print()

    # Show final system status
    status = task_processor.get_system_status()
    print("Final System Status:")
    for folder, count in status['folders'].items():
        print(f"  {folder}: {count}")


if __name__ == "__main__":
    approve_and_process_whatsapp_task()