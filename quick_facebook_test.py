"""
Quick Facebook test - auto types post, you click Post button
"""
import sys
import os
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Force reload .env
from dotenv import load_dotenv
load_dotenv(override=True)

sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.core.logger import Logger
from src.core.file_manager import FileManager
from src.core.facebook_mcp import FacebookMCP

def main():
    print("="*60)
    print("FACEBOOK QUICK TEST")
    print("="*60)
    
    logger = Logger()
    file_manager = FileManager()
    facebook = FacebookMCP(logger, file_manager)
    
    if not facebook.enabled:
        print("[FAIL] Facebook MCP is not enabled")
        print("Make sure Playwright is installed: pip install playwright")
        return 1
    
    # Check credentials
    email = facebook.email
    password = facebook.password
    
    if email and password:
        print(f"\n[OK] Using credentials: {email}")
        print("✓ Will auto-login to Facebook")
    else:
        print("\n[WARNING] No Facebook credentials in .env")
        print("You'll need to login manually")
    
    post_text = "Testing Facebook automation with Playwright! #automation #AI #testing"
    
    print(f"\nPosting: {post_text}")
    print("\nBrowser will open...")
    print("✓ Will auto-login with your credentials")
    print("✓ Post text will be auto-typed")
    print("⚠️  You click 'Post' button manually")
    print("\nPress Enter to start...")
    
    input("\nPress Enter to open Facebook...")
    
    result = facebook.post_to_facebook(post_text)
    
    print(f"\nResult: {result}")
    
    if result.get('status') == 'success':
        print("\n[OK] Post text entered successfully!")
        print("You just need to click the 'Post' button!")
        return 0
    else:
        print(f"\n[FAIL] Failed: {result.get('message')}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
