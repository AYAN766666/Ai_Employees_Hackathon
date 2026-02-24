"""
Fully automated Facebook test - no user interaction needed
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
from src.core.facebook_mcp import FacebookMCP

def main():
    print("\n" + "="*70)
    print(" " * 20 + "FACEBOOK AUTO-POST TEST")
    print("="*70)
    
    logger = Logger()
    file_manager = FileManager()
    facebook_mcp = FacebookMCP(logger, file_manager)
    
    if not facebook_mcp.enabled:
        print("❌ Facebook MCP is DISABLED")
        return 1
    
    print("✓ Facebook MCP enabled")
    print(f"  Email: {facebook_mcp.email}")
    print(f"  Password: {'*' * len(facebook_mcp.password)}")
    
    # Create test post
    test_post = f"Automated test post from AI Employee System - {int(time.time())}\n\n#AI #Automation #Testing #Facebook"
    
    print(f"\n📝 Post content:\n{test_post}")
    print("\n" + "="*70)
    print("Browser will open in 3 seconds...")
    print("="*70)
    time.sleep(3)
    
    # Post to Facebook (will open browser and try to auto-post)
    print("\n🚀 Starting Facebook post automation...\n")
    
    result = facebook_mcp.post_to_facebook(text=test_post)
    
    print("\n" + "="*70)
    print("RESULT:")
    print("="*70)
    print(f"Status: {result.get('status')}")
    print(f"Message: {result.get('message')}")
    print("="*70)
    
    if result.get("status") == "success":
        print("\n✓✓✓ FACEBOOK TEST COMPLETED ✓✓✓\n")
        return 0
    else:
        print("\n❌ FACEBOOK TEST FAILED\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())
