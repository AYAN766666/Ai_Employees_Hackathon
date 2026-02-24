"""
Facebook browser test - just opens Facebook
"""
import sys
from playwright.sync_api import sync_playwright

def main():
    print("="*60)
    print("FACEBOOK BROWSER TEST")
    print("="*60)
    
    print("\nOpening browser...")
    print("Will navigate to Facebook...")
    print("Watch your screen!\n")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=500)
        page = browser.new_page()
        
        print("Navigating to Facebook...")
        page.goto("https://www.facebook.com", timeout=60000)
        
        print("Facebook loaded!")
        print("Check if login form is visible...")
        
        # Check for login fields
        try:
            email_field = page.locator('#email').first
            if email_field.is_visible(timeout=5000):
                print("[OK] Found email field (#email)")
            else:
                print("[FAIL] Email field not visible")
        except:
            print("[FAIL] Could not find #email field")
        
        try:
            pass_field = page.locator('#pass').first
            if pass_field.is_visible(timeout=5000):
                print("[OK] Found password field (#pass)")
            else:
                print("[FAIL] Password field not visible")
        except:
            print("[FAIL] Could not find #pass field")
        
        print("\nBrowser will stay open for 30 seconds...")
        print("Check if Facebook login page is visible")
        
        import time
        time.sleep(30)
        
        browser.close()
        print("\nDone!")
        
        return 0

if __name__ == "__main__":
    sys.exit(main())
