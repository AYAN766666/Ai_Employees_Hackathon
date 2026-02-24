#!/usr/bin/env python3
"""
Test script to verify email functionality
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.core.task_processor import TaskProcessor
from src.core.email_mcp import EmailMCP
from src.core.file_manager import FileManager
from src.core.logger import Logger


def test_email_mcp():
    """Test the EmailMCP functionality"""
    print("Testing EmailMCP...")

    logger = Logger()
    file_manager = FileManager()
    email_mcp = EmailMCP(logger, file_manager)

    # Check if credentials are available
    if not email_mcp.check_credentials():
        print("[WARN] Gmail credentials not found in .env file")
        print("   To use email functionality, add these to your .env file:")
        print("   GMAIL_ADDRESS=your_email@gmail.com")
        print("   GMAIL_APP_PASSWORD=your_app_password")
        print()
    else:
        print("[OK] Gmail credentials found")
        print()

    # Test creating an email approval request
    print("Creating email approval request...")
    task_file_path = email_mcp.create_email_approval_request(
        to="test@example.com",
        subject="Test Email Approval",
        body="This is a test email requiring approval before sending."
    )

    print(f"[OK] Email approval request created at: {task_file_path}")
    print()


def test_task_processing():
    """Test the task processing functionality with email tasks"""
    print("Testing task processing...")

    task_processor = TaskProcessor()

    # Show current system status
    status = task_processor.get_system_status()
    print("Current system status:")
    for folder, count in status['folders'].items():
        print(f"  {folder}: {count}")
    print()

    # Process tasks in all folders
    for folder in ['needs_action', 'pending_approval', 'approved']:
        print(f"Processing tasks in {folder} folder...")
        result = task_processor.process_tasks_in_folder(folder)
        print(f"  Processed: {result['processed_count']} tasks")
        print()


def test_email_task_creation():
    """Test creating an actual email task"""
    print("Creating an email task in Pending Approval...")

    task_processor = TaskProcessor()

    # Create a task with email parameters
    from src.models.task import Task

    email_content = """---
type: approval_request
action: send_email
to: client@example.com
subject: "Invoice #123"
attachment: "/Vault/Invoices/invoice_123.pdf"
status: pending
---

# Email Approval Request

## Details
- **To**: client@example.com
- **Subject**: Invoice #123
- **Attachment**: /Vault/Invoices/invoice_123.pdf

## Content
Dear Client,

Please find attached the invoice #123 for your recent service.

Best regards,
AI Employee
"""

    # Create and save the task
    task = Task(
        content=email_content,
        priority="normal",
        category="email_approval",
        approval_status="pending"
    )

    # Save to Pending Approval folder
    task_file_path = task_processor.file_manager.create_task_file(task, "pending_approval")
    print(f"[OK] Email approval request created: {task_file_path}")

    # Process the task
    result = task_processor.process_tasks_in_folder("pending_approval")
    print(f"  Processed: {result['processed_count']} tasks")
    print()


if __name__ == "__main__":
    print("Testing Email and WhatsApp Enhancement Features")
    print("=" * 50)

    test_email_mcp()
    test_email_task_creation()
    test_task_processing()

    print("All tests completed!")