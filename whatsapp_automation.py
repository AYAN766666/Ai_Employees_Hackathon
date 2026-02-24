"""
WhatsApp Web automation script using Playwright to send messages
This script will be separate from the main system and only used for direct automation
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

    Args:
        number (str): Phone number including country code (e.g., '923198130598')
        message (str): Message content
        wait_for_login (bool): Whether to wait for manual QR code login
    """
    with sync_playwright() as p:
        # Launch browser
        browser = p.chromium.launch(headless=False)  # Keep headless=False to see the browser
        page = browser.new_page()

        # Navigate to WhatsApp Web
        print("Opening WhatsApp Web...")
        page.goto('https://web.whatsapp.com')

        if wait_for_login:
            print("Please scan the QR code to log in to WhatsApp Web...")
            print("Waiting for login...")

            # Wait for the chat list to appear which indicates successful login
            try:
                page.wait_for_selector('div[data-testid="default-user"]', timeout=30000)
                print("Login detected!")
            except:
                # If the selector doesn't work, wait for any chat to appear
                try:
                    page.wait_for_selector('div[data-testid="conversation"]', timeout=30000)
                    print("Login detected!")
                except:
                    print("Attempting to continue without waiting for login...")

        # Give a short delay to ensure everything is loaded
        time.sleep(3)

        # Wait a bit for WhatsApp to load completely
        time.sleep(5)

        # Navigate to the chat using the direct URL
        # Format: https://web.whatsapp.com/send?phone=NUMBER&text=MESSAGE
        whatsapp_url = f"https://web.whatsapp.com/send?phone={number}&text={message.replace(' ', '%20')}"

        print(f"Navigating to chat for number: {number}")
        page.goto(whatsapp_url)

        # Wait for the message box to appear
        try:
            # Wait for the chat to load (increased timeout)
            page.wait_for_selector('div[data-testid="conversation-panel-body"]', timeout=25000)

            # Wait for the message input box specifically
            message_box = page.wait_for_selector('div[contenteditable="true"][data-tab="10"]', timeout=15000)

            # Sometimes we need to handle the popup that appears when clicking the URL
            try:
                # Click the "Send Anyway" or "Proceed" button if it appears
                proceed_button = page.wait_for_selector('text="Send Anyway" || text="Go to Web" || text="Visit website"', timeout=8000)
                proceed_button.click()

                # Wait again for the message box after clicking proceed
                message_box = page.wait_for_selector('div[contenteditable="true"][data-tab="10"]', timeout=10000)

            except:
                # If no popup appears, that's fine, continue with the existing message_box
                pass

            # Make sure the message box is focused and clear any existing text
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
                search_box = page.wait_for_selector('div[tabindex="-1"][contenteditable="true"]', timeout=5000)

                # Fill the search box with the number
                search_box.fill(number.replace('+', '').replace('-', ''))
                time.sleep(2)

                # Look for the contact in the search results
                # Try different selectors for the contact
                contact = None
                selectors_to_try = [
                    f'text="0{number[2:]}"',
                    f'text="{number[2:]}"',
                    f'text="92{number[2:]}"',
                    f'text="{number}"'
                ]

                for selector in selectors_to_try:
                    try:
                        contact = page.wait_for_selector(selector, timeout=3000)
                        if contact:
                            break
                    except:
                        continue

                if contact:
                    contact.click()
                    # Wait for chat to open
                    time.sleep(3)

                    # Find the message box and send the message
                    message_box = page.wait_for_selector('div[contenteditable="true"][data-tab="10"]', timeout=5000)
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