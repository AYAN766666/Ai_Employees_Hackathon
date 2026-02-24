#!/usr/bin/env python3
"""
Process the WhatsApp task to send a confirmation message
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.core.task_processor import TaskProcessor
from src.models.task import Task


def process_whatsapp_confirmation_task():
    """Process the task to send a confirmation message to your WhatsApp number"""
    print("Processing WhatsApp Confirmation Task...")
    print("="*50)

    task_processor = TaskProcessor()

    # Get all tasks in Needs_Action folder
    task_ids = task_processor.file_manager.list_tasks_in_folder("needs_action")

    if not task_ids:
        print("No tasks found in Needs_Action folder.")
        return

    # Find tasks related to WhatsApp confirmation
    whatsapp_tasks = []
    for task_id in task_ids:
        task = task_processor.file_manager.read_task_file(task_id, "needs_action")
        if task and "03198130598" in task.content and "confirmation message" in task.content.lower():
            whatsapp_tasks.append(task)

    if not whatsapp_tasks:
        print("No WhatsApp confirmation tasks found in Needs_Action folder.")
        print("Available tasks:")
        for task_id in task_ids:
            task = task_processor.file_manager.read_task_file(task_id, "needs_action")
            if task:
                print(f"  - {task_id}: {task.content[:100]}...")
        return

    # Process the WhatsApp confirmation task
    for task in whatsapp_tasks:
        print(f"Processing task: {task.task_id}")
        print(f"Content: {task.content[:200]}...")

        # Process the task through the system
        result = task_processor.process_task(task)

        print(f"Task processing result: {result['status']}")
        if result['status'] == 'success':
            print(f"  - Priority: {result['priority']}")
            print(f"  - Category: {result['category']}")
            print(f"  - Risk Level: {result['risk_level']}")
            print(f"  - Approval Required: {result['approval_required']}")
            print(f"  - Final Folder: {result['folder_path']}")
        print()

    # Show system status after processing
    status = task_processor.get_system_status()
    print("System Status After Processing:")
    for folder, count in status['folders'].items():
        print(f"  {folder}: {count}")


def create_whatsapp_reply_task():
    """Create a specific task to send a WhatsApp reply to your number"""
    print("\nCreating a WhatsApp reply task...")

    task_processor = TaskProcessor()

    # Create a task that would simulate sending a message to your WhatsApp
    whatsapp_reply_content = """---
type: approval_request
action: send_whatsapp
to: 03198130598
subject: "WhatsApp Message from AI Employee"
status: pending
---

# WhatsApp Message Request

## Details
- **To**: 03198130598
- **Subject**: WhatsApp Message from AI Employee
- **Type**: WhatsApp Message

## Content
Hello! This is the AI Employee system acknowledging receipt of your test message. WhatsApp integration is working correctly and your message was received successfully. Have a great day!

Best regards,
AI Employee System
"""

    # Create the task
    task = Task(
        content=whatsapp_reply_content,
        priority="normal",
        category="communication",
        approval_status="pending"  # This would go to Pending Approval for human review
    )

    # Save to Pending Approval since it's a communication task
    task_file_path = task_processor.file_manager.create_task_file(task, "pending_approval")
    print(f"[OK] WhatsApp reply task created in Pending Approval: {Path(task_file_path).name}")


if __name__ == "__main__":
    process_whatsapp_confirmation_task()
    create_whatsapp_reply_task()