"""
Non-interactive test script - tests all services automatically
"""

import os
import sys
import io
from dotenv import load_dotenv

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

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
    
    # Test direct email sending - send to self for testing
    test_email = email_mcp.gmail_address
    subject = f"Test Email from AI Employee - Auto Test"
    body = f"This is a test email to verify the email sending functionality is working correctly.\n\nTimestamp: {os.path.getmtime(__file__):.0f}"
    
    print(f"\n   Sending test email to: {test_email}")
    result = email_mcp._send_email_direct(
        to=test_email,
        subject=subject,
        body=body
    )
    
    if result.get("status") == "success":
        print("✓✓✓ EMAIL SENT SUCCESSFULLY! ✓✓✓")
        print(f"   Message: {result.get('message')}")
        return True
    else:
        print("❌ EMAIL SENDING FAILED!")
        print(f"   Error: {result.get('message')}")
        return False


def test_linkedin():
    """Test LinkedIn posting functionality - headless check only"""
    print("\n" + "="*60)
    print("TESTING LINKEDIN SERVICE")
    print("="*60)
    
    logger = Logger()
    file_manager = FileManager()
    linkedin_mcp = LinkedInMCP(logger, file_manager)
    
    if not linkedin_mcp.enabled:
        print("❌ LinkedIn MCP is DISABLED")
        return False
    
    print("✓ LinkedIn MCP is enabled")
    
    if linkedin_mcp.email:
        print(f"   Auto-login configured: {linkedin_mcp.email}")
    else:
        print("   No auto-login credentials")
    
    # Just check initialization, don't actually post (would require browser)
    print("\n   ✓ LinkedIn MCP initialized successfully")
    print("   ✓ Ready to post (requires browser for full test)")
    return True


def test_facebook():
    """Test Facebook posting functionality - headless check only"""
    print("\n" + "="*60)
    print("TESTING FACEBOOK SERVICE")
    print("="*60)
    
    logger = Logger()
    file_manager = FileManager()
    facebook_mcp = FacebookMCP(logger, file_manager)
    
    if not facebook_mcp.enabled:
        print("❌ Facebook MCP is DISABLED")
        return False
    
    print("✓ Facebook MCP is enabled")
    
    if facebook_mcp.email:
        print(f"   Auto-login configured: {facebook_mcp.email}")
    else:
        print("   No auto-login credentials")
    
    # Just check initialization
    print("\n   ✓ Facebook MCP initialized successfully")
    print("   ✓ Ready to post (requires browser for full test)")
    return True


def test_whatsapp():
    """Test WhatsApp messaging functionality - headless check only"""
    print("\n" + "="*60)
    print("TESTING WHATSAPP SERVICE")
    print("="*60)
    
    logger = Logger()
    file_manager = FileManager()
    whatsapp_mcp = WhatsAppMCP(logger, file_manager)
    
    if not whatsapp_mcp.enabled:
        print("❌ WhatsApp MCP is DISABLED")
        return False
    
    print("✓ WhatsApp MCP is enabled")
    
    default_number = os.getenv("WHATSAPP_DEFAULT_NUMBER", "923198130598")
    print(f"   Default number: {default_number}")
    
    # Just check initialization
    print("\n   ✓ WhatsApp MCP initialized successfully")
    print("   ✓ Ready to send messages (requires browser for full test)")
    return True


def test_execution_agent():
    """Test that execution agent can import and use MCP modules"""
    print("\n" + "="*60)
    print("TESTING EXECUTION AGENT INTEGRATION")
    print("="*60)
    
    try:
        from src.agents.execution_agent import ExecutionAgent
        from src.models.task import Task
        
        print("✓ ExecutionAgent imported successfully")
        
        # Create a test task for email
        email_task_content = """---
type: approval_request
action: send_email
to: test@example.com
subject: Test Subject
---

This is a test email body.
"""
        
        task = Task(content=email_task_content, category="email")
        agent = ExecutionAgent()
        
        # Check if the agent can detect the action type
        action_type = agent._determine_task_action_type(task)
        
        if action_type == "send_email":
            print("✓ Email task detection: WORKING")
        else:
            print(f"❌ Email task detection: FAILED (got {action_type})")
            return False
        
        # Test LinkedIn task detection
        linkedin_task_content = """---
type: approval_request
action: linkedin_post
visibility: PUBLIC
---

Test LinkedIn post content
"""
        
        linkedin_task = Task(content=linkedin_task_content, category="linkedin")
        action_type = agent._determine_task_action_type(linkedin_task)
        
        if action_type == "linkedin_post":
            print("✓ LinkedIn task detection: WORKING")
        else:
            print(f"❌ LinkedIn task detection: FAILED (got {action_type})")
            return False
        
        # Test Facebook task detection
        facebook_task_content = """---
type: approval_request
action: facebook_post
---

Test Facebook post content
"""
        
        facebook_task = Task(content=facebook_task_content, category="facebook")
        action_type = agent._determine_task_action_type(facebook_task)
        
        if action_type == "facebook_post":
            print("✓ Facebook task detection: WORKING")
        else:
            print(f"❌ Facebook task detection: FAILED (got {action_type})")
            return False
        
        # Test WhatsApp task detection
        whatsapp_task_content = """---
type: approval_request
action: send_whatsapp
to: 923198130598
---

Test WhatsApp message
"""
        
        whatsapp_task = Task(content=whatsapp_task_content, category="whatsapp")
        action_type = agent._determine_task_action_type(whatsapp_task)
        
        if action_type == "send_whatsapp":
            print("✓ WhatsApp task detection: WORKING")
        else:
            print(f"❌ WhatsApp task detection: FAILED (got {action_type})")
            return False
        
        print("\n✓✓✓ EXECUTION AGENT INTEGRATION: ALL TESTS PASSED ✓✓✓")
        return True
        
    except Exception as e:
        print(f"❌ Execution Agent test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests automatically"""
    print("\n" + "="*70)
    print(" " * 15 + "AUTOMATED SERVICE TEST SUITE")
    print("="*70)
    print(f"Timestamp: {os.path.getmtime(__file__):.0f}")
    print("="*70)
    
    results = {}
    
    # Test 1: Email
    results["Email"] = test_email()
    
    # Test 2: Execution Agent Integration
    results["ExecutionAgent"] = test_execution_agent()
    
    # Test 3: LinkedIn (initialization only)
    results["LinkedIn"] = test_linkedin()
    
    # Test 4: Facebook (initialization only)
    results["Facebook"] = test_facebook()
    
    # Test 5: WhatsApp (initialization only)
    results["WhatsApp"] = test_whatsapp()
    
    # Print summary
    print("\n" + "="*70)
    print(" " * 25 + "TEST SUMMARY")
    print("="*70)
    
    passed = 0
    failed = 0
    
    for service, result in results.items():
        if result:
            status = "✓ PASSED"
            passed += 1
        else:
            status = "❌ FAILED"
            failed += 1
        print(f"{service:20} {status}")
    
    print("="*70)
    print(f"Total: {passed} passed, {failed} failed")
    print("="*70)
    
    if failed == 0:
        print("\n🎉 ALL TESTS PASSED! System is ready to use! 🎉\n")
        return 0
    else:
        print(f"\n⚠️  {failed} test(s) failed. Check the errors above.\n")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
