#!/usr/bin/env python3
"""
Test script to verify WhatsApp monitoring functionality
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.core.whatsapp_monitor import WhatsAppMonitor
from src.core.logger import Logger
from src.core.file_manager import FileManager


def test_whatsapp_monitoring():
    """Test the WhatsApp monitoring functionality"""
    print("Testing WhatsApp monitoring...")

    logger = Logger()
    file_manager = FileManager()
    whatsapp_monitor = WhatsAppMonitor(logger, file_manager)

    # Show monitoring status
    status = whatsapp_monitor.get_monitoring_status()
    print(f"Is monitoring: {status['is_monitoring']}")
    print(f"Credentials available: {status['credentials_available']}")
    print(f"Monitoring directory: {status['monitoring_directory']}")
    print()

    # Simulate incoming messages
    print("Simulating WhatsApp messages...")

    # Simulate a message that should create a task
    print("Simulating: 'Please schedule a meeting tomorrow'")
    whatsapp_monitor.simulate_incoming_message("+1234567890", "Please schedule a meeting tomorrow")
    print("OK Simulated message 1")

    print("Simulating: 'Call John asap'")
    whatsapp_monitor.simulate_incoming_message("+1234567891", "Call John asap")
    print("OK Simulated message 2")

    print("Simulating: 'What's the status on the project?'")
    whatsapp_monitor.simulate_incoming_message("+1234567892", "What's the status on the project?")
    print("OK Simulated message 3")

    print("\nWhatsApp monitoring test completed!")
    print("Check the Needs_Action folder for new tasks created from WhatsApp messages.")


if __name__ == "__main__":
    test_whatsapp_monitoring()