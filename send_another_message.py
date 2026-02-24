"""
Script to send another message to 03198130598
"""
import webbrowser
import urllib.parse

def send_another_message():
    # Create another message
    message = "Hello! This is another test message from your AI Employee. The WhatsApp automation is working perfectly and can send multiple messages as needed. Let me know if you need any specific tasks performed."

    # URL encode the message
    encoded_message = urllib.parse.quote(message)

    # Open WhatsApp Web with the number and message pre-filled
    url = f"https://web.whatsapp.com/send?phone=923198130598&text={encoded_message}"

    print("Opening WhatsApp Web with another message...")
    print("URL:", url)
    print("If prompted, click 'Send Anyway' or 'Go to Web' if you see a warning.")
    print("The message is already filled, you just need to click the send button (the paper plane).")

    webbrowser.open(url)

if __name__ == "__main__":
    send_another_message()