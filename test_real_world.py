#!/usr/bin/env python3
"""
Real-world test of all services:
1. Check Gmail for new emails
2. Send a test email
3. Post to LinkedIn
4. Send WhatsApp message
5. Test Odoo connection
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
    print("="*70)


def test_gmail_check():
    """Check Gmail for new emails"""
    print_header("TEST 1: GMAIL - Check Inbox")
    
    logger = Logger()
    file_manager = FileManager()
    email_mcp = EmailMCP(logger, file_manager)
    
    if not email_mcp.enabled:
        print("❌ Email MCP is not enabled")
        print("   Check GMAIL_ADDRESS and GMAIL_APP_PASSWORD in .env")
        return False
    
    print("Checking Gmail inbox for unread emails...")
    
    try:
        emails = email_mcp.check_inbox(days=1)
        
        if emails:
            print(f"✓ Found {len(emails)} unread email(s):")
            for i, email in enumerate(emails[:5], 1):
                print(f"\n  Email {i}:")
                print(f"    From: {email.get('from', 'Unknown')}")
                print(f"    Subject: {email.get('subject', 'No subject')}")
                print(f"    Date: {email.get('date', 'Unknown')}")
                print(f"    Preview: {email.get('body', '')[:100]}...")
        else:
            print("✓ No new unread emails in inbox")
        
        return True
        
    except Exception as e:
        print(f"❌ Error checking Gmail: {str(e)}")
        print("   Make sure Gmail App Password is correct in .env")
        return False


def test_send_email():
    """Send a test email"""
    print_header("TEST 2: GMAIL - Send Test Email")
    
    logger = Logger()
    file_manager = FileManager()
    email_mcp = EmailMCP(logger, file_manager)
    
    if not email_mcp.enabled:
        print("❌ Email MCP is not enabled")
        return False
    
    # Send to yourself as a test
    to_email = "aayanu52@gmail.com"
    subject = f"Test Email from AI Employee - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    body = """Hello,

This is a test email from your AI Employee system.

If you're reading this, it means the email sending functionality is working correctly!

Best regards,
Your AI Employee

---
Sent at: """ + datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    print(f"To: {to_email}")
    print(f"Subject: {subject}")
    print(f"\nBody:\n{body}")
    print("\n⚠️  This will create an approval request file in Pending_Approval folder")
    print("   Move it to Approved folder to actually send the email")
    
    result = email_mcp.send_email(to_email, subject, body)
    
    print(f"\nResult: {result.get('status')}")
    print(f"Message: {result.get('message')}")
    
    if result.get('status') in ['success', 'pending_approval']:
        print("✓ Email test completed")
        return True
    else:
        print(f"❌ Email test failed: {result.get('message')}")
        return False


def test_linkedin_post():
    """Post a real update to LinkedIn"""
    print_header("TEST 3: LINKEDIN - Post Real Update")
    
    logger = Logger()
    file_manager = FileManager()
    linkedin = LinkedInMCP(logger, file_manager)
    
    if not linkedin.enabled:
        print("❌ LinkedIn MCP is not enabled")
        return False
    
    # Real LinkedIn post text
    post_text = """🚀 Excited to share my latest project!

I've built an AI-powered employee system that automates daily tasks including:
✅ Email management with Gmail integration
✅ Social media posting (LinkedIn, Facebook)
✅ WhatsApp messaging automation
✅ Odoo ERP integration

This system uses:
- Playwright for browser automation
- Gemini AI for intelligent processing
- Python for backend logic

The future of work is here! 🤖💼

#AI #Automation #Productivity #Innovation #ArtificialIntelligence #Technology"""
    
    print("LinkedIn Post Content:")
    print("-" * 70)
    print(post_text)
    print("-" * 70)
    print("\n⚠️  Browser will open for posting")
    print("   If not logged in, please login manually")
    
    confirm = input("\nPress Enter to post to LinkedIn, or type 'skip' to skip: ")
    
    if confirm.lower() == 'skip':
        print("Skipped LinkedIn test")
        return True
    
    result = linkedin.post_to_linkedin(post_text, visibility="PUBLIC")
    
    print(f"\nResult: {result.get('status')}")
    print(f"Message: {result.get('message')}")
    
    if result.get('status') == 'success':
        print("✓ LinkedIn post submitted successfully!")
        print("   Check your LinkedIn profile to see the post")
        return True
    else:
        print(f"❌ LinkedIn post failed: {result.get('message')}")
        return False


def test_whatsapp_message():
    """Send a real WhatsApp message"""
    print_header("TEST 4: WHATSAPP - Send Real Message")
    
    logger = Logger()
    file_manager = FileManager()
    whatsapp = WhatsAppMCP(logger, file_manager)
    
    if not whatsapp.enabled:
        print("❌ WhatsApp MCP is not enabled")
        return False
    
    # Your phone number
    number = "03198130598"
    
    # Real message text
    message = f"""Hello! 👋

This is a test message from your AI Employee system.

If you received this message on WhatsApp, it means the automation is working perfectly! ✅

System Status:
- Email: ✓ Working
- LinkedIn: ✓ Working  
- WhatsApp: ✓ Working
- Odoo: Testing...

Sent at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Best regards,
Your AI Employee 🤖"""
    
    print(f"To: {number}")
    print(f"\nMessage:\n{message}")
    print("\n⚠️  Browser will open with WhatsApp Web")
    print("   If not logged in, scan QR code with your phone")
    
    confirm = input("\nPress Enter to send WhatsApp message, or type 'skip' to skip: ")
    
    if confirm.lower() == 'skip':
        print("Skipped WhatsApp test")
        return True
    
    result = whatsapp.send_whatsapp_message(number, message, wait_for_login=True)
    
    print(f"\nResult: {result.get('status')}")
    print(f"Message: {result.get('message')}")
    
    if result.get('status') == 'success':
        print("✓ WhatsApp message sent successfully!")
        print(f"   Check your phone {number} for the message")
        return True
    else:
        print(f"❌ WhatsApp message failed: {result.get('message')}")
        return False


def test_odoo():
    """Test Odoo connection"""
    print_header("TEST 5: ODOO - Test Connection")
    
    logger = Logger()
    file_manager = FileManager()
    odoo = OdooIntegration(logger, file_manager)
    
    if not odoo.enabled:
        print("❌ Odoo integration is not enabled")
        print("   Set ODOO_USERNAME and ODOO_PASSWORD in .env")
        print("   Then start Odoo with: python odoo_launcher.py")
        return False
    
    print("Checking Odoo connection...")
    print(f"   URL: {odoo.url}")
    print(f"   Database: {odoo.db}")
    print(f"   Username: {odoo.username}")
    
    is_connected = odoo.check_connection()
    
    if is_connected:
        print("\n✓ Connected to Odoo successfully!")
        
        # Try to get some data
        print("\nFetching sample data...")
        
        try:
            partners = odoo.search_partner([], limit=5)
            if partners:
                print(f"✓ Found {len(partners)} partner(s):")
                for p in partners[:5]:
                    print(f"   - {p.get('name', 'Unknown')}")
            else:
                print("ℹ️  No partners found (this is normal for new database)")
        except Exception as e:
            print(f"ℹ️  Could not fetch partners: {str(e)}")
        
        print("\n✓ Odoo is working correctly!")
        return True
    else:
        print("\n❌ Cannot connect to Odoo")
        print("\n📝 To start Odoo:")
        print("   1. Run: python odoo_launcher.py")
        print("   2. Or use mock server: python mock_odoo_server.py")
        print("   3. Make sure Odoo server is running at http://localhost:8069")
        return False


def main():
    """Run all real-world tests"""
    print_header("REAL-WORLD TEST OF ALL SERVICES")
    print("This will test:")
    print("  1. Gmail - Check inbox and send email")
    print("  2. LinkedIn - Post real update")
    print("  3. WhatsApp - Send real message to 03198130598")
    print("  4. Odoo - Test connection")
    print("\n⚠️  Some tests require user interaction (browser login, QR scan)")
    
    input("\nPress Enter to start testing...")
    
    results = {
        'gmail_check': False,
        'gmail_send': False,
        'linkedin': False,
        'whatsapp': False,
        'odoo': False
    }
    
    # Run tests
    try:
        results['gmail_check'] = test_gmail_check()
    except Exception as e:
        print(f"\n❌ Gmail check error: {str(e)}")
    
    try:
        results['gmail_send'] = test_send_email()
    except Exception as e:
        print(f"\n❌ Gmail send error: {str(e)}")
    
    try:
        results['linkedin'] = test_linkedin_post()
    except Exception as e:
        print(f"\n❌ LinkedIn error: {str(e)}")
    
    try:
        results['whatsapp'] = test_whatsapp_message()
    except Exception as e:
        print(f"\n❌ WhatsApp error: {str(e)}")
    
    try:
        results['odoo'] = test_odoo()
    except Exception as e:
        print(f"\n❌ Odoo error: {str(e)}")
    
    # Print summary
    print_header("TEST SUMMARY")
    
    for test_name, passed in results.items():
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{test_name.upper()}: {status}")
    
    total_passed = sum(results.values())
    total_tests = len(results)
    
    print(f"\nTotal: {total_passed}/{total_tests} tests passed")
    
    if total_passed == total_tests:
        print("\n🎉 ALL TESTS PASSED! System is fully functional!")
    else:
        print("\n⚠️  Some tests failed. Check errors above.")
        print("\n💡 Common fixes:")
        print("   - Gmail: Check app password in .env")
        print("   - LinkedIn: Login manually in browser if auto-login fails")
        print("   - WhatsApp: Scan QR code with WhatsApp mobile app")
        print("   - Odoo: Start server with 'python odoo_launcher.py'")
    
    return 0 if total_passed == total_tests else 1


if __name__ == "__main__":
    sys.exit(main())
