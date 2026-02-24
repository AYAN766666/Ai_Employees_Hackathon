"""
Updated WhatsApp Web automation script with better selectors
"""
import time
import asyncio
from playwright.sync_api import sync_playwright
from datetime import datetime
import os
import sys

def send_whatsapp_message(number, message, wait_for_login=True):
    """
    Send a WhatsApp message to the specified number using WhatsApp Web
    Updated with better selectors for current WhatsApp Web interface
    """
    with sync_playwright() as p:
        # Launch browser
        browser = p.chromium.launch(headless=False)  # Keep headless=False to see the browser
        page = browser.new_page()

        # Navigate to WhatsApp Web
        print("Opening WhatsApp Web...")
        page.goto('https://web.whatsapp.com')

        if wait_for_login:
            print("Please make sure you're logged in to WhatsApp Web...")
            print("Waiting for WhatsApp to load...")

            # Wait for WhatsApp to be ready (looking for the main chat area)
            try:
                # Wait for the main chat area to load - using multiple possible selectors
                selectors = [
                    'div[data-testid="conversation-panel-body"]',
                    'div[role="textbox"][contenteditable="true"]',
                    'div[tabindex="-1"][role="textbox"]',
                    'footer',
                    'div[data-testid="conversation-compose"]'
                ]

                element_found = False
                for selector in selectors:
                    try:
                        page.wait_for_selector(selector, timeout=30000)
                        print(f"Found WhatsApp interface using selector: {selector}")
                        element_found = True
                        break
                    except:
                        continue

                if not element_found:
                    print("Could not confirm WhatsApp is loaded, attempting to continue...")

            except Exception as e:
                print(f"Error waiting for WhatsApp to load: {str(e)}")

        # Wait a bit for WhatsApp to load completely
        time.sleep(8)

        # Navigate to the chat using the direct URL
        # Format: https://web.whatsapp.com/send?phone=NUMBER&text=MESSAGE
        whatsapp_url = f"https://web.whatsapp.com/send?phone={number}&text={message.replace(' ', '%20')}"

        print(f"Navigating to chat for number: {number}")
        page.goto(whatsapp_url)

        # Wait for the message box to appear
        try:
            # Wait for the chat to load - using multiple possible selectors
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
                    print(f"Found message box using selector: {selector}")
                    break
                except:
                    continue

            if not message_box:
                raise Exception("Could not find message box")

            # Sometimes we need to handle the popup that appears when clicking the URL
            try:
                # Click the "Send Anyway" or "Proceed" button if it appears
                proceed_selectors = [
                    'text="Send Anyway"',
                    'text="Go to Web"',
                    'text="Visit website"',
                    'button:has-text("Continue to Chat")'
                ]

                for selector in proceed_selectors:
                    try:
                        proceed_button = page.wait_for_selector(selector, timeout=8000)
                        proceed_button.click()
                        print("Clicked proceed button")

                        # Wait again for the message box after clicking proceed
                        for selector2 in chat_selectors:
                            try:
                                message_box = page.wait_for_selector(selector2, timeout=5000)
                                print(f"Found message box after proceeding using selector: {selector2}")
                                break
                            except:
                                continue
                        break
                    except:
                        continue

            except:
                # If no popup appears, that's fine, continue with the existing message_box
                pass

            # Make sure the message box is focused
            message_box.click()
            time.sleep(1)

            # Check if there's existing text and clear it if needed
            existing_text = message_box.text_content()
            if existing_text.strip() != message.strip():
                # Clear the message box
                message_box.click()
                page.keyboard.press("Control+A")  # Select all
                page.keyboard.press("Backspace")  # Delete selected
                time.sleep(0.5)

                # Type the message
                print("Typing message...")
                message_box.fill(message)
                time.sleep(1)

            # Press Enter to send the message
            print("Sending message...")
            page.keyboard.press("Enter")

            print(f"Message sent successfully to {number}")
            print(f"Message: {message}")
            print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

            # Keep the browser open for a while so you can see the result
            time.sleep(5)

        except Exception as e:
            print(f"Error sending message via URL: {str(e)}")
            print("Trying alternative approach...")

            # Alternative approach: Search for the contact first
            try:
                # Wait for the search box to be available
                search_selectors = [
                    'div[tabindex="-1"][contenteditable="true"]',
                    'div[role="textbox"][contenteditable="true"]',
                    'div[aria-label="Search"]'
                ]

                search_box = None
                for selector in search_selectors:
                    try:
                        search_box = page.wait_for_selector(selector, timeout=10000)
                        print(f"Found search box using selector: {selector}")
                        break
                    except:
                        continue

                if not search_box:
                    raise Exception("Could not find search box")

                # Fill the search box with the number
                search_box.fill(number.replace('+', '').replace('-', ''))
                time.sleep(2)

                # Look for the contact in the search results
                # Try different selectors for the contact
                contact_selectors = [
                    f'text="0{number[2:]}"',
                    f'text="{number[2:]}"',
                    f'text="92{number[2:]}"',
                    f'text="{number}"',
                    f'text=/"^0{number[2:]}$/"',
                    f'text=/"^{number[2:]}$/"'
                ]

                contact = None
                for selector in contact_selectors:
                    try:
                        contact = page.wait_for_selector(selector, timeout=5000)
                        if contact:
                            print(f"Found contact using selector: {selector}")
                            break
                    except:
                        continue

                if contact:
                    contact.click()
                    # Wait for chat to open
                    time.sleep(5)

                    # Find the message box and send the message
                    message_box = None
                    for selector in chat_selectors:
                        try:
                            message_box = page.wait_for_selector(selector, timeout=5000)
                            print(f"Found message box in chat using selector: {selector}")
                            break
                        except:
                            continue

                    if message_box:
                        message_box.click()

                        # Clear and type the new message
                        page.keyboard.press("Control+A")  # Select all
                        page.keyboard.press("Backspace")  # Delete selected
                        time.sleep(0.5)

                        message_box.fill(message)
                        time.sleep(1)
                        page.keyboard.press("Enter")

                        print(f"Message sent successfully to {number}")
                        print(f"Message: {message}")
                        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                    else:
                        print("Could not find message box in chat.")
                        raise e
                else:
                    print("Could not find the contact in search results.")
                    raise e

            except Exception as e2:
                print(f"Alternative approach also failed: {str(e2)}")
                print("Note: You may need to manually handle the chat interface if automation fails.")

        # Keep the browser open for a while so the user can see the result
        print("Keeping browser open for 10 seconds...")
        time.sleep(10)

        # Close the browser
        browser.close()

def main():
    # Get phone number and message from command line arguments or user input
    if len(sys.argv) > 2:
        number = sys.argv[1]
        message = sys.argv[2]
    else:
        number = input("Enter phone number with country code (e.g., 923198130598): ")
        message = input("Enter message to send: ")

    # Ensure the number starts with the country code and doesn't have +
    if number.startswith('+'):
        number = number[1:]

    # Validate number format (basic validation)
    if not number.isdigit() or len(number) < 10:
        print("Invalid phone number format. Please enter a valid number with country code.")
        return

    print(f"Preparing to send message to: {number}")
    print(f"Message: {message}")

    # Confirm before sending
    confirm = input("Press Enter to proceed or type 'cancel' to abort: ")
    if confirm.lower() == 'cancel':
        print("Operation cancelled.")
        return

    try:
        send_whatsapp_message(number, message, wait_for_login=True)
    except Exception as e:
        print(f"An error occurred: {str(e)}")

if __name__ == "__main__":
    main()