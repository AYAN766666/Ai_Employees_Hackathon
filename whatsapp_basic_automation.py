"""
Basic WhatsApp Web automation script generated as a starting point
"""
from playwright.sync_api import sync_playwright
import time

def main():
    with sync_playwright() as p:
        # Launch browser in non-headless mode so you can see what's happening
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        # Navigate to WhatsApp Web
        page.goto("https://web.whatsapp.com")
        print("Please scan the QR code with your phone to log in to WhatsApp Web")
        print("Waiting for login... (this may take up to 30 seconds)")

        # Wait for user to log in (look for the chat list)
        try:
            page.wait_for_selector('div[data-testid="chat-list"]', timeout=30000)
            print("Login successful!")

            # Here you would add your automation code
            # For example, to send a message to a specific contact:

            # 1. Search for the contact
            # search_box = page.locator('div[data-testid="cell-search"] input')
            # search_box.fill("Contact Name")
            # page.wait_for_selector('text="Contact Name"')
            # page.click('text="Contact Name"')  # Select the contact

            # 2. Type and send the message
            # message_box = page.locator('div[contenteditable="true"][data-tab="10"]')
            # message_box.fill("Your message here")
            # page.keyboard.press("Enter")

            print("Automation would continue here...")

        except Exception as e:
            print(f"Error during automation: {str(e)}")

        # Keep browser open for a few seconds so you can see the result
        time.sleep(5)
        browser.close()

if __name__ == "__main__":
    main()
