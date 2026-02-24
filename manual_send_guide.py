"""
Final script to properly send a message to 03198130598
"""
import webbrowser
import time

def send_final_message():
    # Open WhatsApp Web directly without pre-filling
    url = "https://web.whatsapp.com"

    print("Opening WhatsApp Web...")
    print("URL:", url)
    print("Please follow these steps after the page loads:")
    print("1. Make sure you're logged in (scan QR code if needed)")
    print("2. Search for the number 03198130598")
    print("3. Click on the contact to open chat")
    print("4. Type your message in the text box")
    print("5. Press Enter or click the send button (paper plane icon)")

    webbrowser.open(url)

    print("\nAfter opening WhatsApp Web, please manually:")
    print("- Search for 03198130598")
    print("- Open the chat")
    print("- Type your message")
    print("- Send it by pressing Enter or clicking the paper plane")

if __name__ == "__main__":
    send_final_message()