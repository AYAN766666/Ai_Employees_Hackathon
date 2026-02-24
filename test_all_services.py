"""
Comprehensive test script for WhatsApp, LinkedIn, and Odoo
Tests all three services with Playwright automation
"""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from dotenv import load_dotenv
load_dotenv()

from src.core.logger import Logger
from src.core.file_manager import FileManager
from src.core.whatsapp_mcp import WhatsAppMCP
from src.core.linkedin_mcp import LinkedInMCP
from src.core.odoo_integration import OdooIntegration


def test_whatsapp():
    """Test WhatsApp message sending"""
    print("\n" + "="*60)
    print("TESTING WHATSAPP")
    print("="*60)
    
    logger = Logger()
    file_manager = FileManager()
    whatsapp = WhatsAppMCP(logger, file_manager)
    
    if not whatsapp.enabled:
        print("[FAIL] WhatsApp MCP is not enabled")
        return False
    
    # Test number - your number
    test_number = "03198130598"  # Will be converted to 923198130598
    test_message = "Test message from AI Employee system - WhatsApp MCP test"
    
    print(f"\nSending test message to: {test_number}")
    print(f"Message: {test_message}")
    print("\nBrowser will open - please ensure you're logged into WhatsApp Web")
    
    input("\nPress Enter to send test message...")
    
    result = whatsapp.send_whatsapp_message(test_number, test_message, wait_for_login=True)
    
    print(f"\nResult: {result}")
    
    if result.get('status') == 'success':
        print("[OK] WhatsApp test PASSED")
        return True
    else:
        print(f"[FAIL] WhatsApp test FAILED: {result.get('message')}")
        return False


def test_linkedin():
    """Test LinkedIn posting"""
    print("\n" + "="*60)
    print("TESTING LINKEDIN")
    print("="*60)
    
    logger = Logger()
    file_manager = FileManager()
    linkedin = LinkedInMCP(logger, file_manager)
    
    if not linkedin.enabled:
        print("[FAIL] LinkedIn MCP is not enabled")
        return False
    
    # Check if credentials are available
    email = os.getenv("LINKEDIN_EMAIL")
    password = os.getenv("LINKEDIN_PASSWORD")
    
    if not email or not password:
        print("[WARNING] LinkedIn credentials not found in .env")
        print("Please set LINKEDIN_EMAIL and LINKEDIN_PASSWORD in .env file")
        print("Browser will open - you'll need to login manually")
    else:
        print(f"[OK] LinkedIn credentials found: {email}")
    
    test_post = "Testing LinkedIn post from AI Employee system! #automation #testing"
    
    print(f"\nPosting to LinkedIn: {test_post}")
    print("\nBrowser will open - please login if needed")
    
    input("\nPress Enter to post to LinkedIn...")
    
    result = linkedin.post_to_linkedin(test_post, visibility="PUBLIC")
    
    print(f"\nResult: {result}")
    
    if result.get('status') == 'success':
        print("[OK] LinkedIn test PASSED")
        return True
    else:
        print(f"[FAIL] LinkedIn test FAILED: {result.get('message')}")
        return False


def test_odoo():
    """Test Odoo connection"""
    print("\n" + "="*60)
    print("TESTING ODOO")
    print("="*60)
    
    logger = Logger()
    file_manager = FileManager()
    odoo = OdooIntegration(logger, file_manager)
    
    if not odoo.enabled:
        print("[FAIL] Odoo integration is not enabled")
        print("\nTroubleshooting:")
        print("1. Set ODOO_USERNAME and ODOO_PASSWORD in .env file")
        print("2. Make sure Odoo server is running")
        print("3. Run: python odoo_launcher.py to start Odoo")
        return False
    
    # Check connection
    print("\nChecking Odoo connection...")
    is_connected = odoo.check_connection()
    
    if is_connected:
        print(f"[OK] Odoo connection successful")
        print("[OK] Odoo test PASSED")
        
        # Try to get some data
        print("\nFetching sample data...")
        partners = odoo.search_partner([], limit=5)
        if partners:
            print(f"[OK] Found {len(partners)} partners")
            for partner in partners[:3]:
                print(f"  - {partner.get('name', 'Unknown')}")
        else:
            print("[INFO] No partners found or unable to fetch")
        
        return True
    else:
        print("[FAIL] Odoo connection failed")
        print("\nTroubleshooting:")
        print("1. Make sure Odoo server is running at http://localhost:8069")
        print("2. Check if database 'odoo_db' exists")
        print("3. Verify username/password are correct")
        print("4. Run: python odoo_launcher.py to start Odoo")
        print("5. Or run: python mock_odoo_server.py for testing")
        return False


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("COMPREHENSIVE SYSTEM TEST")
    print("Testing WhatsApp, LinkedIn, and Odoo")
    print("="*60)
    
    results = {
        'whatsapp': False,
        'linkedin': False,
        'odoo': False
    }
    
    # Run tests
    try:
        results['whatsapp'] = test_whatsapp()
    except Exception as e:
        print(f"\n[ERROR] WhatsApp test exception: {str(e)}")
        results['whatsapp'] = False
    
    try:
        results['linkedin'] = test_linkedin()
    except Exception as e:
        print(f"\n[ERROR] LinkedIn test exception: {str(e)}")
        results['linkedin'] = False
    
    try:
        results['odoo'] = test_odoo()
    except Exception as e:
        print(f"\n[ERROR] Odoo test exception: {str(e)}")
        results['odoo'] = False
    
    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for service, passed in results.items():
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{service.upper()}: {status}")
    
    total_passed = sum(results.values())
    total_tests = len(results)
    
    print(f"\nTotal: {total_passed}/{total_tests} tests passed")
    
    if total_passed == total_tests:
        print("\n[OK] ALL TESTS PASSED! System is ready.")
        return 0
    else:
        print("\n[WARNING] Some tests failed. Check the errors above.")
        print("\nCommon fixes:")
        print("- WhatsApp: Make sure you can login to WhatsApp Web manually")
        print("- LinkedIn: Set LINKEDIN_EMAIL and LINKEDIN_PASSWORD in .env")
        print("- Odoo: Run 'python odoo_launcher.py' to start Odoo server")
        return 1


if __name__ == "__main__":
    sys.exit(main())
