"""
Fully automated WhatsApp test - no user interaction needed
Opens browser, waits for login, and sends message
"""

import os
import sys
import io
import time
from dotenv import load_dotenv

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

load_dotenv()

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.core.logger import Logger
from src.core.file_manager import FileManager
from src.core.whatsapp_mcp import WhatsAppMCP

def main():
    print("\n" + "="*70)
    print(" " * 20 + "WHATSAPP AUTO-SEND TEST")
    print("="*70)
    
    logger = Logger()
    file_manager = FileManager()
    whatsapp_mcp = WhatsAppMCP(logger, file_manager)
    
    if not whatsapp_mcp.enabled:
        print("❌ WhatsApp MCP is DISABLED")
        return 1
    
    default_number = os.getenv("WHATSAPP_DEFAULT_NUMBER", "923198130598")
    
    print("✓ WhatsApp MCP enabled")
    print(f"  Default Number: {default_number}")
    
    # Create test message
    test_message = f"Automated test message from AI Employee System - {int(time.time())}"
    
    print(f"\n📝 Message content:\n{test_message}")
    print(f"\n📱 Sending to: {default_number}")
    print("\n" + "="*70)
    print("Browser will open in 3 seconds...")
    print("="*70)
    time.sleep(3)
    
    # Send WhatsApp message (will open browser)
    print("\n🚀 Starting WhatsApp message automation...\n")
    
    result = whatsapp_mcp.send_whatsapp_message(
        number=default_number,
        message=test_message,
        wait_for_login=True
    )
    
    print("\n" + "="*70)
    print("RESULT:")
    print("="*70)
    print(f"Status: {result.get('status')}")
    print(f"Message: {result.get('message')}")
    print("="*70)
    
    if result.get("status") == "success":
        print("\n✓✓✓ WHATSAPP TEST COMPLETED ✓✓✓\n")
        return 0
    else:
        print("\n❌ WHATSAPP TEST FAILED\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())
