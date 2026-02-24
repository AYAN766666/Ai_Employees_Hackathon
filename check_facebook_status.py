"""
Quick Facebook status check - no browser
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
    print("FACEBOOK STATUS CHECK")
    print("="*60)
    
    logger = Logger()
    file_manager = FileManager()
    facebook = FacebookMCP(logger, file_manager)
    
    print(f"\nFacebook MCP Status:")
    print(f"  Enabled: {facebook.enabled}")
    print(f"  Email: {facebook.email}")
    print(f"  Password: {'*' * len(facebook.password) if facebook.password else 'Not set'}")
    
    if facebook.email == "aayanu52@gmail.com":
        print("\n[OK] Credentials configured correctly!")
        print("\nTo test Facebook posting, run:")
        print("  python quick_facebook_test.py")
        print("\nThis will:")
        print("  1. Open browser to Facebook")
        print("  2. Auto-login with aayanu52@gmail.com")
        print("  3. Auto-type post text")
        print("  4. You click 'Post' button manually")
        return 0
    else:
        print(f"\n[FAIL] Email is {facebook.email}, expected aayanu52@gmail.com")
        return 1

if __name__ == "__main__":
    sys.exit(main())
