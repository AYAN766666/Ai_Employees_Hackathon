#!/usr/bin/env python3
"""
Test script to send email using the configured Gmail credentials
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.core.email_mcp import EmailMCP
from src.core.logger import Logger
from src.core.file_manager import FileManager


def test_email_sending():
    """Test sending an email with the configured credentials"""
    print("Testing email sending functionality...")
    print()

    logger = Logger()
    file_manager = FileManager()
    email_mcp = EmailMCP(logger, file_manager)

    # Check if credentials are available
    if not email_mcp.check_credentials():
        print("[ERROR] Gmail credentials not found or incomplete in .env file")
        print(f"   Current email: {email_mcp.sender_email}")
        print(f"   Password available: {'Yes' if email_mcp.sender_password else 'No'}")
        return False
    else:
        print(f"[OK] Gmail credentials found for: {email_mcp.sender_email}")
        print()

    # Test sending an email to the same address
    print(f"Sending test email to: {email_mcp.sender_email}")
    result = email_mcp.send_email(
        to=email_mcp.sender_email,
        subject="Test Email from AI Employee System",
        body="This is a test email sent from the AI Employee system to verify email functionality.\n\n"
             "If you're receiving this, the email functionality is working correctly.\n\n"
             "Best regards,\nAI Employee System"
    )

    if result["status"] == "success":
        print(f"[OK] Email sent successfully!")
        print(f"   Recipient: {result['recipient']}")
        print(f"   Subject: {result['subject']}")
        print(f"   Timestamp: {result['timestamp']}")
        return True
    else:
        print(f"[ERROR] Email sending failed!")
        print(f"   Error: {result['message']}")
        return False


def create_email_approval_task():
    """Create an email approval task that will be processed by the system"""
    print("\nCreating email approval task...")

    from src.models.task import Task

    email_content = """---
type: approval_request
action: send_email
to: aayanu52@gmail.com
subject: Automated Email Task from AI Employee
status: pending
created_at: 2026-02-17T11:00:00
---

# Email Approval Request

## Details
- **To**: aayanu52@gmail.com
- **Subject**: Automated Email Task from AI Employee
- **Attachment**: None

## Content
Hello,

This is an automated email sent by the AI Employee system to test the email functionality.

The system is working properly and can send emails with the approval workflow.

Best regards,
AI Employee System
"""

    # Create and save the task in Pending Approval folder
    task = Task(
        content=email_content,
        priority="normal",
        category="email_approval",
        approval_status="approved",  # Setting to approved to test direct sending
        execution_status="pending"
    )

    file_manager = FileManager()
    task_file_path = file_manager.create_task_file(task, "approved")
    print(f"[OK] Email task created in Approved folder: {Path(task_file_path).name}")

    return task.task_id


if __name__ == "__main__":
    print("Email Functionality Test")
    print("=" * 30)

    success = test_email_sending()

    if success:
        print("\n[OK] Email functionality is working correctly!")
    else:
        print("\n[WARN] Email functionality needs to be configured properly.")
        print("   Please check your GMAIL_ADDRESS and GMAIL_APP_PASSWORD in the .env file.")
        print("   Note: For Gmail, you need to use an App Password, not your regular password.")
        print("   Enable 2FA on your Google account and generate an App Password.")

    # Also create an email task for the system to process
    task_id = create_email_approval_task()

    print(f"\nEmail test completed!")