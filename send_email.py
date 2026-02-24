"""
Quick Email Sender - AI Employee System
Usage: python send_email.py [to] [subject] [body]
Example: python send_email.py aayanu52@gmail.com "Test Subject" "Test body message"
"""

import sys
import os
import io

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.core.logger import Logger
from src.core.file_manager import FileManager
from src.core.email_mcp import EmailMCP

def send_email(to, subject, body):
    """Send email and return result"""
    logger = Logger()
    file_manager = FileManager()
    email_mcp = EmailMCP(logger, file_manager)
    
    if not email_mcp.enabled:
        return {'status': 'error', 'message': 'Email MCP not enabled. Check .env file'}
    
    result = email_mcp._send_email_direct(to=to, subject=subject, body=body)
    return result

def main():
    print("\n" + "="*60)
    print(" " * 18 + "QUICK EMAIL SENDER")
    print("="*60)
    
    # Check arguments
    if len(sys.argv) < 4:
        print("\nUsage: python send_email.py [to] [subject] [body]")
        print("\nExample:")
        print('  python send_email.py aayanu52@gmail.com "Test Subject" "Hello from AI Employee"')
        print("\nOr just run without arguments for interactive mode:")
        print('  python send_email.py')
        print("="*60 + "\n")
        return 1
    
    # Get arguments
    to = sys.argv[1]
    subject = sys.argv[2]
    body = ' '.join(sys.argv[3:])
    
    print(f"\nTo: {to}")
    print(f"Subject: {subject}")
    print(f"Body: {body[:50]}...")
    print("\nSending email...")
    
    # Send
    result = send_email(to, subject, body)
    
    # Show result
    print("\n" + "="*60)
    if result.get('status') == 'success':
        print("[OK] EMAIL SENT SUCCESSFULLY!")
        print(f"  Message: {result.get('message')}")
    else:
        print("[FAIL] EMAIL SENDING FAILED!")
        print(f"  Error: {result.get('message')}")
    print("="*60 + "\n")
    
    return 0 if result.get('status') == 'success' else 1

if __name__ == "__main__":
    sys.exit(main())
