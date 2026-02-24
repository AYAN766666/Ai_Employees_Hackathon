"""
Script to send WhatsApp message to a specific number using Playwright
"""
from whatsapp_automation import send_whatsapp_message
import sys

def send_to_aayan():
    """
    Send a message to Aayan's number (03198130598)
    """
    # Format the number with country code (assuming Pakistan number)
    # Remove the leading 0 for international format
    number = "923198130598"  # +92 319 8130598

    if len(sys.argv) > 1:
        message = " ".join(sys.argv[1:])  # Join all arguments after script name as message
    else:
        print("Usage: python send_to_aayan.py \"Your message here\"")
        print("Or run the main automation script directly:")
        print("python whatsapp_automation.py")
        return

    print(f"Sending message to: {number}")
    print(f"Message: {message}")

    try:
        send_whatsapp_message(number, message, wait_for_login=True)
    except KeyboardInterrupt:
        print("\nOperation interrupted by user.")
    except Exception as e:
        print(f"An error occurred: {str(e)}")

if __name__ == "__main__":
    send_to_aayan()