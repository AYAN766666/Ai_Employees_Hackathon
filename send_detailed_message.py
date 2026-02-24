"""
Script to send a detailed message to 03198130598
"""
import webbrowser
import urllib.parse

def send_detailed_message():
    # Create a detailed message
    message = """Hello! This is your AI Employee sending a detailed message.

I am an automated assistant designed to help with various tasks including:
- WhatsApp messaging automation
- Email processing
- Task management
- Data processing

I have successfully integrated with WhatsApp Web and can send messages automatically.
This message confirms that the automation is working properly.

If you need any specific tasks to be performed, please let me know.
I am here to assist you with your daily activities.

Best regards,
Your AI Employee"""

    # URL encode the message
    encoded_message = urllib.parse.quote(message)

    # Open WhatsApp Web with the number and message pre-filled
    url = f"https://web.whatsapp.com/send?phone=923198130598&text={encoded_message}"

    print("Opening WhatsApp Web with detailed message...")
    print("URL:", url)
    print("If prompted, click 'Send Anyway' or 'Go to Web' if you see a warning.")
    print("The detailed message is already filled, you just need to click the send button (the paper plane).")

    webbrowser.open(url)

if __name__ == "__main__":
    send_detailed_message()