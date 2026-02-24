"""
Simple WhatsApp Web opener to help send message to 03198130598
"""
import webbrowser
import time
from playwright.sync_api import sync_playwright

def open_whatsapp_web():
    with sync_playwright() as p:
        # Launch browser
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        # Navigate to WhatsApp Web
        print("Opening WhatsApp Web...")
        page.goto('https://web.whatsapp.com')

        print("WhatsApp Web is now open in your browser.")
        print("Please make sure you are logged in.")
        print("This window will stay open so you can manually send your message.")

        # Keep the browser open indefinitely
        try:
            while True:
                time.sleep(10)
        except KeyboardInterrupt:
            print("\nClosing browser...")
            browser.close()

if __name__ == "__main__":
    print("Opening WhatsApp Web in a new browser window...")
    print("Please log in if you haven't already, then manually send your message.")
    open_whatsapp_web()