"""
Automated Facebook test - no input needed
Auto-opens, auto-login, auto-types post
"""
import sys
import os
from pathlib import Path

# Force reload .env
from dotenv import load_dotenv
load_dotenv(override=True)

sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.core.logger import Logger
from src.core.file_manager import FileManager
from src.core.facebook_mcp import FacebookMCP

def main():
    print("="*60)
    print("FACEBOOK AUTO TEST - No Input Needed")
    print("="*60)
    
    logger = Logger()
    file_manager = FileManager()
    facebook = FacebookMCP(logger, file_manager)
    
    if not facebook.enabled:
        print("[FAIL] Facebook MCP is not enabled")
        return 1
    
    print(f"\nUsing credentials: {facebook.email}")
    
    post_text = "Testing Facebook automation with Playwright! #automation #AI #testing"
    
    print(f"\nPost text: {post_text}")
    print("\nBrowser will open in 3 seconds...")
    print("- Will auto-login with aayanu52@gmail.com / HelloWorld")
    print("- Will auto-click post composer")
    print("- Will auto-type post text")
    print("- You just click 'Post' button manually")
    
    import time
    time.sleep(3)
    
    result = facebook.post_to_facebook(post_text)
    
    print(f"\n{'='*60}")
    print(f"RESULT: {result.get('status')}")
    print(f"Message: {result.get('message')}")
    print(f"{'='*60}\n")
    
    if result.get('status') == 'success':
        print("[OK] Facebook test completed successfully!")
        return 0
    else:
        print(f"[FAIL] Facebook test failed: {result.get('message')}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
