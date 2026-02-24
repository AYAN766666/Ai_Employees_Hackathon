"""
Comprehensive test script for all services after fixes
Tests: Email, LinkedIn, Facebook, WhatsApp
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.core.logger import Logger
from src.core.file_manager import FileManager
from src.core.email_mcp import EmailMCP
from src.core.linkedin_mcp import LinkedInMCP
from src.core.facebook_mcp import FacebookMCP
from src.core.whatsapp_mcp import WhatsAppMCP


def test_email():
    """Test email sending functionality"""
    print("\n" + "="*60)
    print("TESTING EMAIL SERVICE")
    print("="*60)
    
    logger = Logger()
    file_manager = FileManager()
    email_mcp = EmailMCP(logger, file_manager)
    
    if not email_mcp.enabled:
        print("❌ Email MCP is DISABLED")
        print("   Check GMAIL_ADDRESS and GMAIL_APP_PASSWORD in .env")
        return False
    
    print("✓ Email MCP is enabled")
    print(f"   Gmail: {email_mcp.gmail_address}")
    
    # Test direct email sending
    test_email = email_mcp.gmail_address  # Send to self for testing
    subject = "Test Email from AI Employee System"
    body = "This is a test email to verify the email sending functionality is working correctly."
    
    print(f"\n   Sending test email to: {test_email}")
    result = email_mcp._send_email_direct(
        to=test_email,
        subject=subject,
        body=body
    )
    
    if result.get("status") == "success":
        print("✓ Email sent successfully!")
        print(f"   Message: {result.get('message')}")
        return True
    else:
        print("❌ Email sending failed!")
        print(f"   Error: {result.get('message')}")
        return False


def test_linkedin():
    """Test LinkedIn posting functionality"""
    print("\n" + "="*60)
    print("TESTING LINKEDIN SERVICE")
    print("="*60)
    
    logger = Logger()
    file_manager = FileManager()
    linkedin_mcp = LinkedInMCP(logger, file_manager)
    
    if not linkedin_mcp.enabled:
        print("❌ LinkedIn MCP is DISABLED")
        print("   Playwright not available")
        return False
    
    print("✓ LinkedIn MCP is enabled")
    
    if linkedin_mcp.email:
        print(f"   Auto-login configured: {linkedin_mcp.email}")
    else:
        print("   No auto-login credentials - manual login required")
    
    # Test post creation (will open browser)
    test_post = f"Test post from AI Employee System - {os.path.getmtime(__file__):.0f}"
    
    print(f"\n   Creating test post: '{test_post}'")
    print("   ⚠️  Browser will open - you can watch the automation")
    
    result = linkedin_mcp.post_to_linkedin(text=test_post)
    
    print(f"\n   Result: {result.get('status')}")
    print(f"   Message: {result.get('message')}")
    
    if result.get("status") == "success":
        print("✓ LinkedIn test completed!")
        return True
    else:
        print("❌ LinkedIn test failed!")
        return False


def test_facebook():
    """Test Facebook posting functionality"""
    print("\n" + "="*60)
    print("TESTING FACEBOOK SERVICE")
    print("="*60)
    
    logger = Logger()
    file_manager = FileManager()
    facebook_mcp = FacebookMCP(logger, file_manager)
    
    if not facebook_mcp.enabled:
        print("❌ Facebook MCP is DISABLED")
        print("   Playwright not available")
        return False
    
    print("✓ Facebook MCP is enabled")
    
    if facebook_mcp.email:
        print(f"   Auto-login configured: {facebook_mcp.email}")
    else:
        print("   No auto-login credentials - manual login required")
    
    # Test post creation (will open browser)
    test_post = f"Test post from AI Employee System - {os.path.getmtime(__file__):.0f}"
    
    print(f"\n   Creating test post: '{test_post}'")
    print("   ⚠️  Browser will open - you can watch the automation")
    
    result = facebook_mcp.post_to_facebook(text=test_post)
    
    print(f"\n   Result: {result.get('status')}")
    print(f"   Message: {result.get('message')}")
    
    if result.get("status") == "success":
        print("✓ Facebook test completed!")
        return True
    else:
        print("❌ Facebook test failed!")
        return False


def test_whatsapp():
    """Test WhatsApp messaging functionality"""
    print("\n" + "="*60)
    print("TESTING WHATSAPP SERVICE")
    print("="*60)
    
    logger = Logger()
    file_manager = FileManager()
    whatsapp_mcp = WhatsAppMCP(logger, file_manager)
    
    if not whatsapp_mcp.enabled:
        print("❌ WhatsApp MCP is DISABLED")
        print("   Playwright not available")
        return False
    
    print("✓ WhatsApp MCP is enabled")
    
    default_number = os.getenv("WHATSAPP_DEFAULT_NUMBER", "923198130598")
    print(f"   Default number: {default_number}")
    
    # Test message sending (will open browser)
    test_message = f"Test message from AI Employee System - {os.path.getmtime(__file__):.0f}"
    
    print(f"\n   Sending test message to: {default_number}")
    print("   ⚠️  Browser will open - you can watch the automation")
    
    result = whatsapp_mcp.send_whatsapp_message(
        number=default_number,
        message=test_message,
        wait_for_login=True
    )
    
    print(f"\n   Result: {result.get('status')}")
    print(f"   Message: {result.get('message')}")
    
    if result.get("status") == "success":
        print("✓ WhatsApp test completed!")
        return True
    else:
        print("❌ WhatsApp test failed!")
        return False


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("COMPREHENSIVE SERVICE TEST AFTER FIXES")
    print("="*60)
    
    results = {
        "Email": None,
        "LinkedIn": None,
        "Facebook": None,
        "WhatsApp": None
    }
    
    # Ask user which tests to run
    print("\nWhich services would you like to test?")
    print("1. Email only")
    print("2. LinkedIn only")
    print("3. Facebook only")
    print("4. WhatsApp only")
    print("5. All services")
    print("6. Social Media only (LinkedIn + Facebook)")
    
    choice = input("\nEnter choice (1-6): ").strip()
    
    if choice == "1" or choice == "5":
        results["Email"] = test_email()
    
    if choice == "2" or choice == "5" or choice == "6":
        results["LinkedIn"] = test_linkedin()
    
    if choice == "3" or choice == "5" or choice == "6":
        results["Facebook"] = test_facebook()
    
    if choice == "4" or choice == "5":
        results["WhatsApp"] = test_whatsapp()
    
    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for service, result in results.items():
        if result is None:
            status = "⚪ Not tested"
        elif result:
            status = "✓ PASSED"
        else:
            status = "❌ FAILED"
        print(f"{service:15} {status}")
    
    print("\n" + "="*60)
    print("All tests completed!")
    print("="*60)


if __name__ == "__main__":
    main()
