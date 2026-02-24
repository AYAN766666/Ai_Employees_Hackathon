"""
Helper script to generate WhatsApp Web automation code using Playwright's codegen
"""
import subprocess
import sys
import os

def run_playwright_codegen():
    """
    Run Playwright's codegen tool for WhatsApp Web
    This will open WhatsApp Web and record your interactions to generate Python code
    """
    print("Starting Playwright Codegen for WhatsApp Web...")
    print("This will open WhatsApp Web and record your interactions.")
    print("After login, perform the actions you want to automate (e.g., sending a message).")
    print("The tool will generate Python code for these actions.")
    print("\nImportant: Make sure you have already logged in to WhatsApp Web on your browser before starting.")

    try:
        # Run playwright codegen for WhatsApp Web
        cmd = [
            sys.executable, "-m", "playwright", "codegen",
            "https://web.whatsapp.com",
            "--output", "whatsapp_code_gen.py"
        ]

        print(f"Running command: {' '.join(cmd)}")
        subprocess.run(cmd, check=True)

        print("\nCode generation completed!")
        print("The generated code has been saved to 'whatsapp_code_gen.py'")
        print("Review the code and customize it as needed.")

    except subprocess.CalledProcessError as e:
        print(f"Error running Playwright codegen: {e}")
    except FileNotFoundError:
        print("Playwright is not installed or not in PATH. Please make sure you installed Playwright correctly.")
    except Exception as e:
        print(f"An error occurred: {str(e)}")

def create_basic_automation_script():
    """
    Create a basic automation script that can be used as a starting point
    """
    script_content = '''"""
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
'''

    with open("whatsapp_basic_automation.py", "w", encoding="utf-8") as f:
        f.write(script_content)

    print("Basic automation script created: whatsapp_basic_automation.py")
    print("You can customize this script further based on your needs.")

if __name__ == "__main__":
    print("WhatsApp Codegen Helper")
    print("1. Generate code with Playwright codegen")
    print("2. Create basic automation script")
    print("3. Both")

    choice = input("Select an option (1/2/3): ").strip()

    if choice == "1":
        run_playwright_codegen()
    elif choice == "2":
        create_basic_automation_script()
    elif choice == "3":
        create_basic_automation_script()
        print("\n" + "="*50 + "\n")
        run_playwright_codegen()
    else:
        print("Invalid choice. Creating basic automation script...")
        create_basic_automation_script()