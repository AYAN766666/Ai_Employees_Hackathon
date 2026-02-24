"""
Fully automated LinkedIn test - no user interaction needed
Opens browser, logs in, types post, and tries to auto-click Post button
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
from src.core.linkedin_mcp import LinkedInMCP

def main():
    print("\n" + "="*70)
    print(" " * 20 + "LINKEDIN AUTO-POST TEST")
    print("="*70)
    
    logger = Logger()
    file_manager = FileManager()
    linkedin_mcp = LinkedInMCP(logger, file_manager)
    
    if not linkedin_mcp.enabled:
        print("❌ LinkedIn MCP is DISABLED")
        return 1
    
    print("✓ LinkedIn MCP enabled")
    print(f"  Email: {linkedin_mcp.email}")
    print(f"  Password: {'*' * len(linkedin_mcp.password)}")
    
    # Create test post
    test_post = f"Automated test post from AI Employee System - {int(time.time())}\n\n#AI #Automation #Testing #LinkedIn"
    
    print(f"\n📝 Post content:\n{test_post}")
    print("\n" + "="*70)
    print("Browser will open in 3 seconds...")
    print("="*70)
    time.sleep(3)
    
    # Post to LinkedIn (will open browser and try to auto-post)
    print("\n🚀 Starting LinkedIn post automation...\n")
    
    result = linkedin_mcp.post_to_linkedin(text=test_post, visibility="PUBLIC")
    
    print("\n" + "="*70)
    print("RESULT:")
    print("="*70)
    print(f"Status: {result.get('status')}")
    print(f"Message: {result.get('message')}")
    print("="*70)
    
    if result.get("status") == "success":
        print("\n✓✓✓ LINKEDIN TEST COMPLETED ✓✓✓\n")
        return 0
    else:
        print("\n❌ LINKEDIN TEST FAILED\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())
