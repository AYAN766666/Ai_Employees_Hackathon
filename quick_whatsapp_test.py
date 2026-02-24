"""
Quick WhatsApp test - sends a message to your number
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.core.logger import Logger
from src.core.file_manager import FileManager
from src.core.whatsapp_mcp import WhatsAppMCP

def main():
    print("="*60)
    print("WHATSAPP QUICK TEST")
    print("="*60)
    
    logger = Logger()
    file_manager = FileManager()
    whatsapp = WhatsAppMCP(logger, file_manager)
    
    if not whatsapp.enabled:
        print("[FAIL] WhatsApp MCP is not enabled")
        print("Make sure Playwright is installed: pip install playwright")
        return 1
    
    # Your number
    number = "03198130598"
    message = "Test message from AI Employee - WhatsApp integration working!"
    
    print(f"\nSending to: {number}")
    print(f"Message: {message}")
    print("\nBrowser will open...")
    print("If not logged in, scan QR code with WhatsApp mobile app")
    
    input("\nPress Enter to send...")
    
    result = whatsapp.send_whatsapp_message(number, message, wait_for_login=True)
    
    print(f"\nResult: {result}")
    
    if result.get('status') == 'success':
        print("\n[OK] Message sent successfully!")
        return 0
    else:
        print(f"\n[FAIL] Failed: {result.get('message')}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
