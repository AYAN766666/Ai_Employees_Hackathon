"""
Script to help send WhatsApp message to your number
"""
import os
import webbrowser

def main():
    print("WhatsApp Automation Setup")
    print("=" * 40)
    print()
    print("Before running the automation, please:")
    print("1. Open your browser and go to https://web.whatsapp.com")
    print("2. Scan the QR code using your phone")
    print("3. Log in to WhatsApp Web successfully")
    print("4. Come back here and press Enter to continue")
    print()
    input("Press Enter when you have logged in to WhatsApp Web in your browser...")

    # Now run the message sending
    print()
    print("Sending test message to 923198130598...")
    os.system('python send_to_aayan.py "Hello! This is a test message from your AI Employee. If you receive this, the automation is working correctly."')

if __name__ == "__main__":
    main()