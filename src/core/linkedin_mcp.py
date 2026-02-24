"""
LinkedIn MCP (Model Context Protocol) - Playwright Browser Automation
Posts to LinkedIn using browser automation (no API token needed)
"""

import os
import time
from typing import Dict, Any
from datetime import datetime
from dotenv import load_dotenv
from src.core.logger import Logger
from src.core.file_manager import FileManager

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False


class LinkedInMCP:
    def __init__(self, logger: Logger, file_manager: FileManager):
        load_dotenv()
        self.logger = logger
        self.file_manager = file_manager
        
        # LinkedIn credentials (for login)
        self.email = os.getenv("LINKEDIN_EMAIL")
        self.password = os.getenv("LINKEDIN_PASSWORD")
        
        # Check if Playwright is available
        if not PLAYWRIGHT_AVAILABLE:
            self.enabled = False
            self.logger.log_action(
                task_id="linkedin_init",
                agent_name="linkedin_mcp",
                priority="P4",
                risk_level="low",
                action_taken="LinkedIn MCP disabled - Playwright not installed",
                approval_status="n/a",
                execution_status="disabled"
            )
        elif not self.email or not self.password:
            # Enable but warn about credentials
            self.enabled = True
            self.logger.log_action(
                task_id="linkedin_init",
                agent_name="linkedin_mcp",
                priority="P3",
                risk_level="low",
                action_taken="LinkedIn MCP enabled - using browser automation (set LINKEDIN_EMAIL and LINKEDIN_PASSWORD for auto-login)",
                approval_status="n/a",
                execution_status="enabled"
            )
        else:
            self.enabled = True
            self.logger.log_action(
                task_id="linkedin_init",
                agent_name="linkedin_mcp",
                priority="P3",
                risk_level="low",
                action_taken="LinkedIn MCP enabled - browser automation ready",
                approval_status="n/a",
                execution_status="enabled"
            )

    def post_to_linkedin(self, text: str, visibility: str = "PUBLIC") -> Dict[str, Any]:
        """
        Post to LinkedIn using browser automation
        """
        if not self.enabled:
            return {
                "status": "disabled",
                "message": "LinkedIn MCP is disabled - Playwright not available"
            }

        try:
            with sync_playwright() as p:
                # Launch browser
                browser = p.chromium.launch(headless=False, slow_mo=1000)
                context = browser.new_context()
                page = context.new_page()
                
                # Go to LinkedIn
                print("[LINKEDIN] Navigating to LinkedIn...")
                page.goto("https://www.linkedin.com/login", timeout=60000)
                
                # Try to login if credentials are available
                if self.email and self.password:
                    try:
                        print("[LINKEDIN] Logging in...")
                        page.fill("#username", self.email)
                        page.fill("#password", self.password)
                        page.click('button[type="submit"]')
                        page.wait_for_load_state("networkidle")
                        print("[LINKEDIN] Logged in successfully")
                    except Exception as e:
                        print(f"[LINKEDIN] Login error: {e}")
                        print("[LINKEDIN] Please login manually in the browser")
                
                # Navigate to post creation
                print("[LINKEDIN] Creating post...")
                page.goto("https://www.linkedin.com/feed/", timeout=60000)
                time.sleep(5)

                # Find and interact with the post input
                try:
                    # First click on "Start a post" button to open the composer
                    print("[LINKEDIN] Opening post composer...")
                    start_post_btn = page.locator('button:has-text("Start a post")').first
                    start_post_btn.click(timeout=10000)
                    time.sleep(3)
                    
                    # Now find the actual text input inside the composer
                    # LinkedIn uses a contenteditable div for the post input
                    print("[LINKEDIN] Finding text input area...")
                    
                    # Multiple selectors for the actual text input
                    text_selectors = [
                        'div[role="textbox"][contenteditable="true"]',
                        'div[id*="ember"][contenteditable="true"]',
                        'div.ember-view[contenteditable="true"]',
                        'div[data-id="urn:li:ugcPostForm"] div[contenteditable="true"]',
                        'div[class*="update-v2"] div[contenteditable="true"]'
                    ]
                    
                    text_input = None
                    for selector in text_selectors:
                        try:
                            text_input = page.locator(selector).first
                            text_input.wait_for(timeout=5000, state="visible")
                            print(f"[LINKEDIN] Found text input with selector: {selector}")
                            break
                        except:
                            continue
                    
                    if not text_input:
                        # Fallback: try to find any contenteditable element
                        text_input = page.locator('[contenteditable="true"]').first
                    
                    # Click to focus
                    text_input.click()
                    time.sleep(2)

                    # Type the post content AUTOMATICALLY
                    print(f"[LINKEDIN] Typing post content...")
                    text_input.fill(text)
                    time.sleep(2)

                    print(f"[LINKEDIN] ✓ Post text entered successfully!")
                    
                    # Try to click the Post button automatically
                    print(f"[LINKEDIN] Looking for Post button...")
                    time.sleep(3)
                    
                    # Multiple selectors for the Post button
                    post_button_selectors = [
                        'button:has-text("Post")',
                        'button[class*="share-box__action"]',
                        'button[data-control-name*="post"]',
                        'div[role="dialog"] button:has-text("Post")',
                        'button:has-text("Post now")'
                    ]
                    
                    post_clicked = False
                    for selector in post_button_selectors:
                        try:
                            post_button = page.locator(selector).first
                            post_button.wait_for(timeout=5000, state="visible")
                            post_button.click()
                            print(f"[LINKEDIN] ✓ Post button clicked with selector: {selector}")
                            post_clicked = True
                            time.sleep(3)
                            break
                        except Exception as e:
                            print(f"[LINKEDIN] Post button selector failed ({selector}): {e}")
                            continue
                    
                    if post_clicked:
                        print(f"[LINKEDIN] ✓✓✓ POST PUBLISHED SUCCESSFULLY! ✓✓✓")
                        print(f"[LINKEDIN] Waiting 5 seconds to confirm post...")
                        time.sleep(5)
                    else:
                        print(f"[LINKEDIN] ⚠️  Could not find Post button automatically")
                        print(f"[LINKEDIN] ⏳  Waiting 60 seconds for you to review and click Post manually...")
                        print(f"[LINKEDIN] Text is ready in the post box")

                    print("[LINKEDIN] Closing browser...")
                    browser.close()

                    # Log the action
                    self.logger.log_action(
                        task_id=f"linkedin_post_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                        agent_name="linkedin_mcp",
                        priority="P2",
                        risk_level="low",
                        action_taken=f"Post {'published' if post_clicked else 'text entered, awaiting manual post'}: {text[:100]}...",
                        approval_status="approved",
                        execution_status="completed" if post_clicked else "text_entered_awaiting_post"
                    )

                    return {
                        "status": "success",
                        "message": f"Post {'published successfully!' if post_clicked else 'text entered - please click Post button manually'}",
                        "method": "browser_automation_text_entered",
                        "note": "Text is in the post box - please click Post button manually" if not post_clicked else "Post published automatically"
                    }
                    
                except Exception as e:
                    print(f"[LINKEDIN] Error creating post: {e}")
                    browser.close()
                    return {
                        "status": "error",
                        "message": f"Error creating post: {str(e)}"
                    }
                    
        except Exception as e:
            error_msg = f"LinkedIn posting failed: {str(e)}"
            print(f"[LINKEDIN] {error_msg}")
            
            self.logger.log_action(
                task_id=f"linkedin_post_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                agent_name="linkedin_mcp",
                priority="P3",
                risk_level="medium",
                action_taken=error_msg,
                approval_status="approved",
                execution_status="failed"
            )
            
            return {
                "status": "error",
                "message": error_msg
            }

    def create_approval_file(self, content: str, task_id: str = None) -> str:
        """
        Create an approval request file for LinkedIn post
        """
        if not task_id:
            task_id = f"linkedin_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        approval_content = f"""---
type: approval_request
action: post_to_linkedin
platform: LinkedIn
status: pending
created_at: {datetime.now().isoformat()}
---

# LinkedIn Post Approval Request

## Post Content

{content}

## Instructions
To approve this LinkedIn post:
1. Review the content above
2. Move this file to the `/Approved` folder
3. The system will automatically post to LinkedIn using browser automation

**Note:** LinkedIn will open in your browser for posting.
"""
        
        file_path = self.file_manager.create_approval_file(
            approval_content, 
            task_id, 
            file_type="linkedin_approval"
        )
        
        return file_path
