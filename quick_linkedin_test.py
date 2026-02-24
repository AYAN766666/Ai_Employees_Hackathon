"""
Quick LinkedIn test - posts a status update
"""
import sys
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.core.logger import Logger
from src.core.file_manager import FileManager
from src.core.linkedin_mcp import LinkedInMCP

def main():
    print("="*60)
    print("LINKEDIN QUICK TEST")
    print("="*60)
    
    logger = Logger()
    file_manager = FileManager()
    linkedin = LinkedInMCP(logger, file_manager)
    
    if not linkedin.enabled:
        print("[FAIL] LinkedIn MCP is not enabled")
        print("Make sure Playwright is installed: pip install playwright")
        return 1
    
    # Check credentials
    email = linkedin.email
    password = linkedin.password
    
    if email and password:
        print(f"\n[OK] Using credentials: {email}")
    else:
        print("\n[WARNING] No LinkedIn credentials in .env")
        print("Browser will open - you'll need to login manually")
    
    post_text = "Testing LinkedIn automation with Playwright! #automation #AI #testing"
    
    print(f"\nPosting: {post_text}")
    print("\nBrowser will open...")
    print("✓ Will auto-login with your credentials")
    print("✓ Will auto-type the post text")
    print("⚠️  You just need to click 'Post' button manually")
    print("\nPress Enter to start...")
    
    input("\nPress Enter to post...")
    
    result = linkedin.post_to_linkedin(post_text, visibility="PUBLIC")
    
    print(f"\nResult: {result}")
    
    if result.get('status') == 'success':
        print("\n[OK] Post submitted successfully!")
        return 0
    else:
        print(f"\n[FAIL] Failed: {result.get('message')}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
