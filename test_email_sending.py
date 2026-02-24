#!/usr/bin/env python3
"""
Test script to specifically test email sending from approved folder
"""
import sys
from pathlib import Path
import json
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.core.task_processor import TaskProcessor
from src.models.task import Task


def test_approved_email_task():
    """Test processing an email task that's already approved"""
    print("Testing approved email task processing...")

    task_processor = TaskProcessor()

    # Create an email task that simulates being approved (for testing purposes
    # we'll create it directly with approved status in the Approved folder)
    email_content = """---
type: approval_request
action: send_email
to: test@example.com
subject: "Test Approved Email"
attachment: ""
status: pending
---

# Email Approval Request

## Details
- **To**: test@example.com
- **Subject**: Test Approved Email
- **Attachment**: None

## Content
This is a test email that has already been approved.

Best regards,
AI Employee
"""

    # Create and save the task directly to the Approved folder
    task = Task(
        content=email_content,
        priority="normal",
        category="email",
        approval_status="approved",  # Already approved
        execution_status="pending",
        folder_path="/Approved"
    )

    # Save to Approved folder (this is where approved email tasks would be)
    task_file_path = task_processor.file_manager.create_task_file(task, "approved")
    print(f"Created approved email task: {task_file_path}")

    # Now run the main process to process all folders, including Approved
    print("\nProcessing all tasks...")
    system_status = task_processor.get_system_status()
    print(f"Approved tasks before processing: {system_status['folders']['approved']}")

    # Process tasks in approved folder specifically
    result = task_processor.process_tasks_in_folder("approved")
    print(f"Processed {result['processed_count']} tasks from approved folder")

    # Check system status after
    system_status_after = task_processor.get_system_status()
    print(f"Approved tasks after processing: {system_status_after['folders']['approved']}")
    print(f"Done tasks after processing: {system_status_after['folders']['done']}")

    print("\nTest completed!")


if __name__ == "__main__":
    test_approved_email_task()