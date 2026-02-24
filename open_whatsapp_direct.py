"""
Direct URL opener for WhatsApp message to 03198130598
"""
import webbrowser
import urllib.parse

def open_whatsapp_message():
    # URL encode the message
    message = "Hello! This is an automated message from your AI Employee."
    encoded_message = urllib.parse.quote(message)

    # Open WhatsApp Web with the number and message pre-filled
    url = f"https://web.whatsapp.com/send?phone=923198130598&text={encoded_message}"

    print("Opening WhatsApp Web with pre-filled message...")
    print("URL:", url)
    print("If prompted, click 'Send Anyway' or 'Go to Web' if you see a warning.")
    print("The message is already filled, you just need to click the send button (the paper plane).")

    webbrowser.open(url)

if __name__ == "__main__":
    open_whatsapp_message()