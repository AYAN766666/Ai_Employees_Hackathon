"""
Script to send the latest message to 03198130598
"""
import webbrowser
import urllib.parse

def send_latest_message():
    # Create a new message
    message = "Hello again! This is another message from your AI Employee. I am here to assist you with various tasks. Let me know if you need any specific help with automation, data processing, or task management."

    # URL encode the message
    encoded_message = urllib.parse.quote(message)

    # Open WhatsApp Web with the number and message pre-filled
    url = f"https://web.whatsapp.com/send?phone=923198130598&text={encoded_message}"

    print("Opening WhatsApp Web with the latest message...")
    print("URL:", url)
    print("If prompted, click 'Send Anyway' or 'Go to Web' if you see a warning.")
    print("The message is already filled, you just need to click the send button (the paper plane).")

    webbrowser.open(url)

if __name__ == "__main__":
    send_latest_message()