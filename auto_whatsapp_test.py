"""
Automated WhatsApp test - sends message without user input
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.core.logger import Logger
from src.core.file_manager import FileManager
from src.core.whatsapp_mcp import WhatsAppMCP

def main():
    print("="*60)
    print("WHATSAPP AUTO TEST - Sending to 03198130598")
    print("="*60)
    
    logger = Logger()
    file_manager = FileManager()
    whatsapp = WhatsAppMCP(logger, file_manager)
    
    if not whatsapp.enabled:
        print("[FAIL] WhatsApp MCP is not enabled")
        return 1
    
    # Your number
    number = "03198130598"
    message = "Automated test from AI Employee system! If you get this, WhatsApp is working."
    
    print(f"\nSending to: {number}")
    print(f"Message: {message}")
    print("\nBrowser will open...")
    print("If QR code appears, scan with your phone")
    print("Waiting 60 seconds for login...\n")
    
    result = whatsapp.send_whatsapp_message(number, message, wait_for_login=True)
    
    print(f"\n{'='*60}")
    print(f"RESULT: {result.get('status')}")
    print(f"Message: {result.get('message')}")
    print(f"{'='*60}\n")
    
    if result.get('status') == 'success':
        print("[OK] Message sent successfully!")
        print("Check your phone for the WhatsApp message!")
        return 0
    else:
        print(f"[FAIL] Failed: {result.get('message')}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
