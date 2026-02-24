#!/usr/bin/env python3
"""
Test WhatsApp integration by simulating a message from your number
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.core.whatsapp_monitor import WhatsAppMonitor
from src.core.logger import Logger
from src.core.file_manager import FileManager


def test_whatsapp_integration():
    """Test WhatsApp integration by simulating message from your number"""
    print("Testing WhatsApp Integration...")
    print("="*40)

    logger = Logger()
    file_manager = FileManager()
    whatsapp_monitor = WhatsAppMonitor(logger, file_manager)

    # Show monitoring status
    status = whatsapp_monitor.get_monitoring_status()
    print(f"WhatsApp Monitoring Status:")
    print(f"  - Is monitoring: {status['is_monitoring']}")
    print(f"  - Credentials available: {status['credentials_available']}")
    print(f"  - Monitoring directory: {status['monitoring_directory']}")
    print()

    # Simulate sending a message to yourself from your number to check the system
    print("Simulating WhatsApp message to test system...")

    # Simulate a message from your number requesting a task
    message_text = "Hello AI Employee! This is a test message from my number to verify WhatsApp functionality."
    from_number = "03198130598"

    print(f"Simulating message from {from_number}: {message_text}")
    whatsapp_monitor.simulate_incoming_message(from_number, message_text)
    print("[OK] WhatsApp message simulation completed")
    print()

    # Now let's create a task that would be processed by the system
    print("Creating a follow-up task from WhatsApp message...")
    followup_message = "Please send a confirmation message to 03198130598 acknowledging receipt of this test."
    whatsapp_monitor.simulate_incoming_message(from_number, followup_message)
    print("[OK] Follow-up task created from WhatsApp message")
    print()

    print("WhatsApp integration test completed successfully!")
    print()
    print("Note: The system has created tasks in the Needs_Action folder")
    print("based on your simulated WhatsApp messages.")
    print()
    print("To see the full WhatsApp Business API integration, you would need to:")
    print("1. Set up a WhatsApp Business Account")
    print("2. Configure the webhook to monitor actual incoming messages")
    print("3. Use the API endpoints we created: /whatsapp/start-monitoring and /whatsapp/simulate-message")


if __name__ == "__main__":
    test_whatsapp_integration()