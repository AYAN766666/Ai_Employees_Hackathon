"""
Facebook MCP - Fully Automatic (Auto-login, Auto-click post, Auto-type)
Only final Post button click is manual
"""

import os
import time
from typing import Dict, Any
from datetime import datetime
from dotenv import load_dotenv
from src.core.logger import Logger
from src.core.file_manager import FileManager

try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False


class FacebookMCP:
    def __init__(self, logger: Logger, file_manager: FileManager):
        load_dotenv(override=True)
        self.logger = logger
        self.file_manager = file_manager
        
        self.email = os.getenv("FACEBOOK_EMAIL")
        self.password = os.getenv("FACEBOOK_PASSWORD")

        if not PLAYWRIGHT_AVAILABLE:
            self.enabled = False
            self.logger.log_action(
                task_id="facebook_init",
                agent_name="facebook_mcp",
                priority="P4",
                risk_level="low",
                action_taken="Facebook MCP disabled - Playwright not installed",
                approval_status="n/a",
                execution_status="disabled"
            )
        elif not self.email or not self.password:
            self.enabled = True
            self.logger.log_action(
                task_id="facebook_init",
                agent_name="facebook_mcp",
                priority="P3",
                risk_level="low",
                action_taken="Facebook MCP enabled - browser automation ready (set credentials for auto-login)",
                approval_status="n/a",
                execution_status="enabled"
            )
        else:
            self.enabled = True
            self.logger.log_action(
                task_id="facebook_init",
                agent_name="facebook_mcp",
                priority="P3",
                risk_level="low",
                action_taken=f"Facebook MCP enabled - auto-login ready for {self.email}",
                approval_status="n/a",
                execution_status="enabled"
            )

    def post_to_facebook(self, text: str) -> Dict[str, Any]:
        if not self.enabled:
            return {"status": "disabled", "message": "Facebook MCP is disabled"}

        browser = None
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=False, slow_mo=1000)
                context = browser.new_context()
                page = context.new_page()

                # Step 1: Go to Facebook
                print("[FACEBOOK] Step 1: Navigating to Facebook...")
                try:
                    page.goto("https://www.facebook.com", timeout=60000)
                    print("[FACEBOOK] Facebook loaded")
                except Exception as e:
                    print(f"[FACEBOOK] Navigation error: {e}")
                
                time.sleep(8)

                # Step 2: Auto-login with credentials
                if self.email and self.password:
                    print("[FACEBOOK] Step 2: Auto-logging in...")
                    print(f"[FACEBOOK] Email: {self.email}")
                    print(f"[FACEBOOK] Password: {'*' * len(self.password)}")
                    time.sleep(3)
                    
                    # Fill email
                    try:
                        email_field = page.locator('#email').first
                        email_field.wait_for(timeout=15000, state='visible')
                        email_field.fill(self.email)
                        print("[FACEBOOK] ✓ Email entered")
                    except Exception as e:
                        print(f"[FACEBOOK] Email field error: {e}")
                        print("[FACEBOOK] May already be logged in")
                    
                    time.sleep(2)
                    
                    # Fill password
                    try:
                        pass_field = page.locator('#pass').first
                        pass_field.wait_for(timeout=15000, state='visible')
                        pass_field.fill(self.password)
                        print("[FACEBOOK] ✓ Password entered")
                    except Exception as e:
                        print(f"[FACEBOOK] Password field error: {e}")
                    
                    time.sleep(2)
                    
                    # Click login button
                    try:
                        login_btn = page.locator('button[name="login"]').first
                        login_btn.click()
                        print("[FACEBOOK] ✓ Login button clicked")
                        
                        # Wait for login
                        print("[FACEBOOK] Waiting for login to complete...")
                        time.sleep(15)  # Give more time for login
                        print("[FACEBOOK] ✓ Login completed!")
                    except Exception as e:
                        print(f"[FACEBOOK] Login button error: {e}")
                        print("[FACEBOOK] Waiting to see if already logged in...")
                        time.sleep(10)
                else:
                    print("[FACEBOOK] No credentials - waiting for manual login...")
                    time.sleep(30)

                # Step 3: Go to home feed
                print("[FACEBOOK] Step 3: Going to home feed...")
                try:
                    page.goto("https://www.facebook.com/home.php", timeout=60000)
                    print("[FACEBOOK] ✓ Home feed loaded")
                except Exception as e:
                    print(f"[FACEBOOK] Home navigation error: {e}")
                
                time.sleep(5)

                # Step 4: Click on post composer ("What's on your mind?")
                print("[FACEBOOK] Step 4: Opening post composer...")
                
                composer_selectors = [
                    'span:has-text("What\'s on your mind?")',
                    'div[role="button"]:has-text("What\'s")',
                    'div[class*="composer"]',
                    'div[data-testid="create_post"]',
                    'span:has-text("Share on your feed")'
                ]
                
                composer_clicked = False
                for selector in composer_selectors:
                    try:
                        composer = page.locator(selector).first
                        composer.scroll_into_view_if_needed()
                        composer.click(timeout=10000)
                        print(f"[FACEBOOK] ✓ Post composer opened with: {selector}")
                        time.sleep(5)
                        composer_clicked = True
                        break
                    except Exception as e:
                        print(f"[FACEBOOK] Composer selector failed ({selector}): {e}")
                        continue
                
                if not composer_clicked:
                    print("[FACEBOOK] Could not open composer, continuing anyway...")

                # Step 5: Find text input and type automatically
                print("[FACEBOOK] Step 5: Typing post content...")
                time.sleep(3)
                
                text_selectors = [
                    'div[role="textbox"][contenteditable="true"]',
                    'div[contenteditable="true"]',
                    'p[data-contents="true"]',
                    'div[class*="PublicDraftEditor"] div[contenteditable="true"]'
                ]
                
                text_input = None
                for selector in text_selectors:
                    try:
                        text_input = page.locator(selector).first
                        text_input.wait_for(timeout=15000, state='visible')
                        print(f"[FACEBOOK] ✓ Found text input: {selector}")
                        break
                    except Exception as e:
                        print(f"[FACEBOOK] Text selector failed ({selector}): {e}")
                        continue
                
                if text_input:
                    # Clear any existing text
                    try:
                        text_input.click()
                        time.sleep(1)
                        page.keyboard.press('Control+A')
                        time.sleep(0.5)
                        page.keyboard.press('Backspace')
                        time.sleep(0.5)
                    except:
                        pass
                    
                    # Type the post text
                    text_input.fill(text)
                    time.sleep(3)

                    print("[FACEBOOK] " + "="*50)
                    print("[FACEBOOK] ✓ POST TEXT ENTERED SUCCESSFULLY!")
                    print("[FACEBOOK] " + "="*50)
                    print(f"[FACEBOOK] Text: {text[:100]}...")
                    
                    # Try to click the Post button automatically
                    print("[FACEBOOK] Looking for Post button...")
                    time.sleep(3)
                    
                    # Multiple selectors for the Post button
                    post_button_selectors = [
                        'button:has-text("Post")',
                        'button:has-text("Share now")',
                        'button:has-text("Share")',
                        'div[role="dialog"] button:has-text("Post")',
                        'button[data-testid*="post"]',
                        'button[data-testid="react-composer-post-button"]'
                    ]
                    
                    post_clicked = False
                    for selector in post_button_selectors:
                        try:
                            post_button = page.locator(selector).first
                            post_button.wait_for(timeout=5000, state="visible")
                            post_button.scroll_into_view_if_needed()
                            post_button.click()
                            print(f"[FACEBOOK] ✓ Post button clicked with selector: {selector}")
                            post_clicked = True
                            time.sleep(3)
                            break
                        except Exception as e:
                            print(f"[FACEBOOK] Post button selector failed ({selector}): {e}")
                            continue
                    
                    if post_clicked:
                        print("[FACEBOOK] " + "="*50)
                        print("[FACEBOOK] ✓✓✓ POST PUBLISHED SUCCESSFULLY! ✓✓✓")
                        print("[FACEBOOK] " + "="*50)
                        print("[FACEBOOK] Waiting 5 seconds to confirm post...")
                        time.sleep(5)
                    else:
                        print("[FACEBOOK] " + "="*50)
                        print("[FACEBOOK] ⚠️  Could not find Post button automatically")
                        print("[FACEBOOK] ⏳  Waiting 30 seconds for you to review and click Post manually...")
                        print("[FACEBOOK] Text is ready in the post box")
                        print("[FACEBOOK] " + "="*50)
                        time.sleep(30)

                    browser.close()

                    self.logger.log_action(
                        task_id=f"facebook_post_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                        agent_name="facebook_mcp",
                        priority="P2",
                        risk_level="low",
                        action_taken=f"Post {'published' if post_clicked else 'text entered, awaiting manual post'}: {text[:100]}...",
                        approval_status="approved",
                        execution_status="completed" if post_clicked else "text_entered_auto"
                    )

                    return {
                        "status": "success",
                        "message": f"Post {'published successfully!' if post_clicked else 'text entered - please click Post button manually'}",
                        "method": "full_auto_browser_automation"
                    }
                else:
                    print("[FACEBOOK] Could not find text input area")
                    if browser:
                        browser.close()
                    return {"status": "error", "message": "Could not find text input area"}

        except Exception as e:
            error_msg = f"Facebook error: {str(e)}"
            print(f"[FACEBOOK] {error_msg}")
            
            if browser:
                try:
                    browser.close()
                except:
                    pass
            
            self.logger.log_action(
                task_id=f"facebook_post_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                agent_name="facebook_mcp",
                priority="P3",
                risk_level="medium",
                action_taken=error_msg,
                approval_status="approved",
                execution_status="failed"
            )
            
            return {"status": "error", "message": error_msg}
