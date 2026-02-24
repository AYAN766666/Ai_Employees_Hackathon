#!/usr/bin/env python3
"""
Quick non-interactive test of all services
"""

import sys
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from dotenv import load_dotenv
load_dotenv()

from src.core.logger import Logger
from src.core.file_manager import FileManager
from src.core.email_mcp import EmailMCP
from src.core.linkedin_mcp import LinkedInMCP
from src.core.whatsapp_mcp import WhatsAppMCP
from src.core.odoo_integration import OdooIntegration


def print_header(text):
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70 + "\n")


def test_email_send():
    """Send a test email"""
    print_header("TEST 1: EMAIL - Send Test")
    
    logger = Logger()
    file_manager = FileManager()
    email = EmailMCP(logger, file_manager)
    
    if not email.enabled:
        print("❌ Email not enabled - check GMAIL credentials in .env\n")
        return False
    
    to_email = "aayanu52@gmail.com"
    subject = f"AI Employee Test - {datetime.now().strftime('%H:%M')}"
    body = f"""Test email from AI Employee system.

Sent at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

If you received this, email is working!

Best regards,
AI Employee"""
    
    print(f"To: {to_email}")
    print(f"Subject: {subject}")
    
    result = email.send_email(to_email, subject, body)
    
    print(f"Status: {result.get('status')}")
    print(f"Message: {result.get('message')}\n")
    
    return result.get('status') in ['success', 'pending_approval']


def test_linkedin():
    """Post to LinkedIn"""
    print_header("TEST 2: LINKEDIN - Post Update")
    
    logger = Logger()
    file_manager = FileManager()
    linkedin = LinkedInMCP(logger, file_manager)
    
    if not linkedin.enabled:
        print("❌ LinkedIn not enabled\n")
        return False
    
    post = f"AI Employee System Test - {datetime.now().strftime('%Y-%m-%d %H:%M')} 🚀\n\nTesting automated posting with Playwright! #AI #Automation"
    
    print(f"Post: {post}\n")
    print("⚠️  Browser will open...\n")
    
    result = linkedin.post_to_linkedin(post)
    
    print(f"Status: {result.get('status')}")
    print(f"Message: {result.get('message')}\n")
    
    return result.get('status') == 'success'


def test_whatsapp():
    """Send WhatsApp message"""
    print_header("TEST 3: WHATSAPP - Send Message")
    
    logger = Logger()
    file_manager = FileManager()
    whatsapp = WhatsAppMCP(logger, file_manager)
    
    if not whatsapp.enabled:
        print("❌ WhatsApp not enabled\n")
        return False
    
    number = "03198130598"
    message = f"""AI Employee Test Message 🤖

Sent at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

If you received this, WhatsApp automation is working! ✅

From: Your AI Employee System"""
    
    print(f"To: {number}")
    print(f"Message: {message}\n")
    print("⚠️  Browser will open with WhatsApp Web...\n")
    
    result = whatsapp.send_whatsapp_message(number, message, wait_for_login=True)
    
    print(f"Status: {result.get('status')}")
    print(f"Message: {result.get('message')}\n")
    
    return result.get('status') == 'success'


def test_odoo():
    """Test Odoo"""
    print_header("TEST 4: ODOO - Connection Test")
    
    logger = Logger()
    file_manager = FileManager()
    odoo = OdooIntegration(logger, file_manager)
    
    if not odoo.enabled:
        print("❌ Odoo not enabled - check credentials in .env\n")
        return False
    
    print(f"URL: {odoo.url}")
    print(f"DB: {odoo.db}")
    print(f"User: {odoo.username}\n")
    
    connected = odoo.check_connection()
    
    if connected:
        print("✓ Connected to Odoo!\n")
        return True
    else:
        print("❌ Cannot connect to Odoo")
        print("💡 Start Odoo: python odoo_launcher.py\n")
        return False


def main():
    print_header("REAL-WORLD TEST - All Services")
    
    results = {}
    
    # Test each service
    try:
        results['Email'] = test_email_send()
    except Exception as e:
        print(f"❌ Email error: {e}\n")
        results['Email'] = False
    
    try:
        results['LinkedIn'] = test_linkedin()
    except Exception as e:
        print(f"❌ LinkedIn error: {e}\n")
        results['LinkedIn'] = False
    
    try:
        results['WhatsApp'] = test_whatsapp()
    except Exception as e:
        print(f"❌ WhatsApp error: {e}\n")
        results['WhatsApp'] = False
    
    try:
        results['Odoo'] = test_odoo()
    except Exception as e:
        print(f"❌ Odoo error: {e}\n")
        results['Odoo'] = False
    
    # Summary
    print_header("RESULTS")
    
    for service, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{service:15} {status}")
    
    passed = sum(results.values())
    total = len(results)
    
    print(f"\nTotal: {passed}/{total} passed\n")
    
    if passed == total:
        print("🎉 ALL TESTS PASSED!\n")
    else:
        print("⚠️  Some tests failed\n")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
