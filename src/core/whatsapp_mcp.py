"""
WhatsApp MCP (Model Context Protocol) - Playwright Browser Automation
Sends WhatsApp messages using browser automation (no API token needed)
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


class WhatsAppMCP:
    def __init__(self, logger: Logger, file_manager: FileManager):
        load_dotenv()
        self.logger = logger
        self.file_manager = file_manager

        # WhatsApp doesn't need credentials for browser automation
        # Phone number can be passed in methods
        self.default_number = os.getenv("WHATSAPP_DEFAULT_NUMBER")

        # Check if Playwright is available
        if not PLAYWRIGHT_AVAILABLE:
            self.enabled = False
            self.logger.log_action(
                task_id="whatsapp_init",
                agent_name="whatsapp_mcp",
                priority="P4",
                risk_level="low",
                action_taken="WhatsApp MCP disabled - Playwright not installed",
                approval_status="n/a",
                execution_status="disabled"
            )
        else:
            self.enabled = True
            self.logger.log_action(
                task_id="whatsapp_init",
                agent_name="whatsapp_mcp",
                priority="P3",
                risk_level="low",
                action_taken="WhatsApp MCP enabled - browser automation ready",
                approval_status="n/a",
                execution_status="enabled"
            )

    def send_whatsapp_message(self, number: str, message: str, wait_for_login: bool = True) -> Dict[str, Any]:
        """
        Send a WhatsApp message using browser automation
        
        Args:
            number (str): Phone number including country code (e.g., '923198130598')
            message (str): Message content
            wait_for_login (bool): Whether to wait for manual QR code login
            
        Returns:
            Dict with status and message
        """
        if not self.enabled:
            return {
                "status": "disabled",
                "message": "WhatsApp MCP is disabled - Playwright not available"
            }

        # Clean the number (remove + and any non-digit characters except for leading country code)
        clean_number = number.replace('+', '').replace('-', '').replace(' ', '').replace('(', '').replace(')', '')
        
        # For Pakistan numbers starting with 0, convert to international format
        if clean_number.startswith('0') and len(clean_number) == 11:
            clean_number = '92' + clean_number[1:]  # Convert 0319... to 92319...

        try:
            with sync_playwright() as p:
                # Launch browser
                browser = p.chromium.launch(headless=False, slow_mo=500)
                page = browser.new_page()

                # Navigate to WhatsApp Web
                print("[WHATSAPP] Opening WhatsApp Web...")
                page.goto('https://web.whatsapp.com', timeout=60000)

                if wait_for_login:
                    print("[WHATSAPP] Waiting for login/QR scan...")
                    
                    # Wait for WhatsApp to be ready
                    try:
                        # Multiple selectors to check if WhatsApp is loaded
                        selectors = [
                            'div[data-testid="conversation-panel-body"]',
                            'div[role="textbox"][contenteditable="true"]',
                            'footer',
                            'div[data-testid="conversation-compose"]'
                        ]

                        element_found = False
                        for selector in selectors:
                            try:
                                page.wait_for_selector(selector, timeout=30000)
                                print(f"[WHATSAPP] WhatsApp interface loaded")
                                element_found = True
                                break
                            except:
                                continue

                        if not element_found:
                            print("[WHATSAPP] Could not confirm WhatsApp is loaded, attempting to continue...")

                    except Exception as e:
                        print(f"[WHATSAPP] Error waiting for WhatsApp to load: {str(e)}")

                # Wait for WhatsApp to load completely
                time.sleep(5)

                # Navigate to the chat using direct URL
                encoded_message = message.replace(' ', '%20').replace('\n', '%0A')
                whatsapp_url = f"https://web.whatsapp.com/send?phone={clean_number}&text={encoded_message}"

                print(f"[WHATSAPP] Navigating to chat for number: {clean_number}")
                page.goto(whatsapp_url, timeout=60000)

                # Wait for the message box to appear
                try:
                    # Multiple selectors for message box
                    chat_selectors = [
                        'div[aria-label="Type a message"]',
                        'div[contenteditable="true"][data-tab="10"]',
                        'div[role="textbox"][contenteditable="true"]',
                        'footer div[contenteditable="true"]'
                    ]

                    message_box = None
                    for selector in chat_selectors:
                        try:
                            message_box = page.wait_for_selector(selector, timeout=15000)
                            print(f"[WHATSAPP] Found message box")
                            break
                        except:
                            continue

                    if not message_box:
                        raise Exception("Could not find message box")

                    # Handle any popup that might appear
                    try:
                        proceed_selectors = [
                            'text="Send Anyway"',
                            'text="Go to Web"',
                            'text="Visit website"',
                            'button:has-text("Continue to Chat")'
                        ]

                        for selector in proceed_selectors:
                            try:
                                proceed_button = page.wait_for_selector(selector, timeout=5000)
                                proceed_button.click()
                                print("[WHATSAPP] Clicked proceed button")
                                time.sleep(2)
                                break
                            except:
                                continue
                    except:
                        pass

                    # Clear any existing text and type the message
                    message_box.click()
                    time.sleep(1)
                    
                    # Select all and delete
                    page.keyboard.press("Control+A")
                    page.keyboard.press("Backspace")
                    time.sleep(0.5)

                    # Type the message
                    print("[WHATSAPP] Typing message...")
                    message_box.fill(message)
                    time.sleep(1)

                    # Press Enter to send
                    print("[WHATSAPP] Sending message...")
                    page.keyboard.press("Enter")
                    time.sleep(2)

                    print(f"[WHATSAPP] Message sent successfully to {clean_number}")

                    # Log the action
                    self.logger.log_action(
                        task_id=f"whatsapp_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                        agent_name="whatsapp_mcp",
                        priority="P2",
                        risk_level="low",
                        action_taken=f"Sent WhatsApp message to {clean_number}: {message[:100]}...",
                        approval_status="approved",
                        execution_status="completed"
                    )

                    # Keep browser open briefly to see result
                    time.sleep(3)
                    browser.close()

                    return {
                        "status": "success",
                        "message": f"Message sent to {clean_number}",
                        "method": "browser_automation",
                        "number": clean_number
                    }

                except Exception as e:
                    error_msg = f"Error sending message: {str(e)}"
                    print(f"[WHATSAPP] {error_msg}")
                    print("[WHATSAPP] Trying alternative approach...")
                    
                    # Alternative: Try to search for contact
                    try:
                        search_box = page.wait_for_selector('div[tabindex="-1"][contenteditable="true"]', timeout=10000)
                        search_box.fill(clean_number)
                        time.sleep(3)
                        
                        # Try to find and click contact
                        time.sleep(2)
                        page.keyboard.press("Enter")
                        time.sleep(3)
                        
                        # Try to send message again
                        for selector in chat_selectors:
                            try:
                                message_box = page.wait_for_selector(selector, timeout=5000)
                                message_box.click()
                                page.keyboard.press("Control+A")
                                page.keyboard.press("Backspace")
                                message_box.fill(message)
                                page.keyboard.press("Enter")
                                
                                print(f"[WHATSAPP] Message sent via alternative method")
                                browser.close()
                                
                                return {
                                    "status": "success",
                                    "message": f"Message sent to {clean_number} (alternative method)",
                                    "method": "browser_automation_search"
                                }
                            except:
                                continue
                                
                    except Exception as e2:
                        print(f"[WHATSAPP] Alternative approach failed: {str(e2)}")
                        browser.close()
                        
                        self.logger.log_action(
                            task_id=f"whatsapp_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                            agent_name="whatsapp_mcp",
                            priority="P2",
                            risk_level="medium",
                            action_taken=error_msg,
                            approval_status="approved",
                            execution_status="failed"
                        )
                        
                        return {
                            "status": "error",
                            "message": error_msg
                        }

        except Exception as e:
            error_msg = f"WhatsApp sending failed: {str(e)}"
            print(f"[WHATSAPP] {error_msg}")

            self.logger.log_action(
                task_id=f"whatsapp_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                agent_name="whatsapp_mcp",
                priority="P2",
                risk_level="medium",
                action_taken=error_msg,
                approval_status="approved",
                execution_status="failed"
            )

            return {
                "status": "error",
                "message": error_msg
            }

    def create_approval_file(self, number: str, message: str, task_id: str = None) -> str:
        """
        Create an approval request file for WhatsApp message
        """
        if not task_id:
            task_id = f"whatsapp_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        approval_content = f"""---
type: approval_request
action: send_whatsapp
platform: WhatsApp
status: pending
created_at: {datetime.now().isoformat()}
recipient: {number}
---

# WhatsApp Message Approval Request

## Recipient
**Phone Number**: {number}

## Message Content

{message}

## Instructions
To approve and send this WhatsApp message:
1. Review the content above
2. Move this file to the `/Approved` folder
3. The system will automatically send via WhatsApp Web browser automation

**Note:** A browser window will open for sending the message.
"""

        file_path = self.file_manager.create_approval_file(
            approval_content,
            task_id,
            file_type="whatsapp_approval"
        )

        return file_path
