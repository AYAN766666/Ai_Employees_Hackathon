#!/usr/bin/env python3
"""
Complete Project Test Script - Test ALL Features
Tests: WhatsApp, Email, LinkedIn, Facebook, Odoo
"""
import os
import sys
import time
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from src.core.logger import Logger
from src.core.file_manager import FileManager
from src.core.email_mcp import EmailMCP
from src.core.linkedin_mcp import LinkedInMCP
from src.core.facebook_mcp import FacebookMCP
from src.core.odoo_integration import OdooIntegration
from src.core.whatsapp_monitor import WhatsAppMonitor

def print_header(text):
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")

def test_email():
    print_header("TEST 1: EMAIL MCP")
    try:
        fm = FileManager()
        logger = Logger(fm)
        email_mcp = EmailMCP(logger, fm)
        
        print(f"Email MCP Enabled: {email_mcp.enabled}")
        
        if email_mcp.enabled:
            # Test send email
            result = email_mcp.send_email(
                to="aayanu52@gmail.com",
                subject="Test from AI Employee",
                body="This is a test email from your AI Employee system."
            )
            print(f"Email Result: {result}")
        else:
            print("Email MCP is disabled - check .env configuration")
            
    except Exception as e:
        print(f"Email Test FAILED: {e}")

def test_linkedin():
    print_header("TEST 2: LINKEDIN MCP (Playwright)")
    try:
        fm = FileManager()
        logger = Logger(fm)
        linkedin = LinkedInMCP(logger, fm)
        
        print(f"LinkedIn Enabled: {linkedin.enabled}")
        print(f"LinkedIn Email: {linkedin.email if linkedin.email else 'Not set'}")
        
        if linkedin.enabled:
            # Create approval file instead of auto-posting
            test_post = "Testing LinkedIn integration from AI Employee #AI #Automation"
            file_path = linkedin.create_approval_file(test_post)
            print(f"LinkedIn Approval File Created: {file_path}")
            print("To post: Move file to Approved folder")
        else:
            print("LinkedIn MCP is disabled")
            
    except Exception as e:
        print(f"LinkedIn Test FAILED: {e}")

def test_facebook():
    print_header("TEST 3: FACEBOOK MCP (Playwright)")
    try:
        fm = FileManager()
        logger = Logger(fm)
        facebook = FacebookMCP(logger, fm)
        
        print(f"Facebook Enabled: {facebook.enabled}")
        print(f"Facebook Email: {facebook.email if facebook.email else 'Not set'}")
        
        if facebook.enabled:
            # Create approval file instead of auto-posting
            test_post = "Testing Facebook integration from AI Employee #AI #Automation"
            file_path = facebook.create_approval_file(test_post)
            print(f"Facebook Approval File Created: {file_path}")
            print("To post: Move file to Approved folder")
        else:
            print("Facebook MCP is disabled")
            
    except Exception as e:
        print(f"Facebook Test FAILED: {e}")

def test_odoo():
    print_header("TEST 4: ODOO INTEGRATION")
    try:
        fm = FileManager()
        logger = Logger(fm)
        odoo = OdooIntegration(logger, fm)
        
        print(f"Odoo Enabled: {odoo.enabled}")
        print(f"Odoo URL: {odoo.url}")
        
        if odoo.enabled:
            # Test create partner
            result = odoo.create_partner(
                name="Test Partner",
                email="test@example.com",
                phone="+1234567890"
            )
            print(f"Odoo Result: {result}")
        else:
            print("Odoo is disabled - server not running or credentials missing")
            
    except Exception as e:
        print(f"Odoo Test FAILED: {e}")

def test_whatsapp():
    print_header("TEST 5: WHATSAPP MONITOR")
    try:
        fm = FileManager()
        logger = Logger(fm)
        whatsapp = WhatsAppMonitor(logger, fm)
        
        print(f"WhatsApp Monitor Dir: {whatsapp.whatsapp_monitor_dir}")
        print(f"WhatsApp Token: {'Set' if whatsapp.whatsapp_token else 'Not set'}")
        
        # Check if monitor directory exists
        if whatsapp.whatsapp_monitor_dir.exists():
            print(f"Monitor Directory: EXISTS")
            files = list(whatsapp.whatsapp_monitor_dir.glob("*"))
            print(f"Files in Monitor: {len(files)}")
            for f in files:
                print(f"  - {f.name}")
        else:
            print(f"Monitor Directory: NOT FOUND")
            
    except Exception as e:
        print(f"WhatsApp Test FAILED: {e}")

def test_system_status():
    print_header("TEST 6: SYSTEM STATUS")
    try:
        from src.core.task_processor import TaskProcessor
        
        tp = TaskProcessor()
        status = tp.get_system_status()
        
        print(f"Total Tasks: {sum(status['folders'].values())}")
        print(f"Needs Action: {status['folders']['needs_action']}")
        print(f"Done: {status['folders']['done']}")
        print(f"Compliance: {status['compliance']['overall_compliance']}")
        
    except Exception as e:
        print(f"System Status Test FAILED: {e}")

def main():
    print("\n" + "="*60)
    print("  PERSONAL AI EMPLOYEE - COMPLETE TEST SUITE")
    print("="*60)
    print("  Testing: WhatsApp, Email, LinkedIn, Facebook, Odoo")
    print("="*60 + "\n")
    
    print("NOTE: LinkedIn/Facebook will create approval files")
    print("      Move files to Approved folder to trigger browser posting\n")
    
    # Run all tests
    test_email()
    time.sleep(2)
    
    test_linkedin()
    time.sleep(2)
    
    test_facebook()
    time.sleep(2)
    
    test_odoo()
    time.sleep(2)
    
    test_whatsapp()
    time.sleep(2)
    
    test_system_status()
    
    print_header("TEST COMPLETE")
    print("Check the output above for results.")
    print("\nTo test LinkedIn/Facebook posting:")
    print("1. Check Pending_Approval folder")
    print("2. Move approval file to Approved folder")
    print("3. Browser will open and post automatically")

if __name__ == "__main__":
    main()
