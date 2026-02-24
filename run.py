#!/usr/bin/env python3
"""
Simple script to run the Personal AI Employee project.
Provides an easy way to start the system with different options.
"""
import sys
import os
import subprocess
from pathlib import Path

def display_menu():
    """Display the main menu."""
    print("\n" + "="*60)
    print("           PERSONAL AI EMPLOYEE - GOLD BUILD")
    print("="*60)
    print("Project Status: [COMPLETED] - All 4 Phases Implemented")
    print("Current Phase: [GOLD BUILD] - PRODUCTION READY")
    print("Architecture: 4-Layer (Watchers, Brain, MCP Servers, Memory)")
    print("AI Implementation: Gemini Pro")
    print("="*60)
    print("1. Launch with Professional UI (Recommended)")
    print("2. Launch in Headless Mode")
    print("3. Generate Configuration File")
    print("4. View Project Status Report")
    print("5. Check System Dependencies")
    print("6. Exit")
    print("="*60)

def check_dependencies():
    """Check if required dependencies are installed."""
    print("\nChecking dependencies...")

    required_deps = [
        ("rich", "rich"),
        ("inquirer", "inquirer"),
        ("python-dotenv", "dotenv"),
        ("google-generativeai", "google.generativeai"),
        ("watchdog", "watchdog"),
        ("flask", "flask"),
        ("pyyaml", "yaml"),
        ("openai", "openai")
    ]

    missing_deps = []
    for package, import_name in required_deps:
        try:
            if import_name == "dotenv":
                import_name = "dotenv"
            __import__(import_name)
            print(f"  [OK] {package}")
        except ImportError:
            missing_deps.append(package)
            print(f"  [FAIL] {package}")

    if missing_deps:
        print(f"\n[FAIL] Missing dependencies: {', '.join(missing_deps)}")
        print("Please run: pip install -r requirements.txt")
        return False

    print("\n[OK] All dependencies are installed!")
    return True

def create_directories():
    """Create required directories if they don't exist."""
    required_dirs = [
        'logs',
        'Needs_Action',
        'Pending_Approval',
        'Approved',
        'Done',
        'Scheduled',
        'Briefings',
        'Inbox',
        'Plans'
    ]

    for directory in required_dirs:
        Path(directory).mkdir(exist_ok=True)

    print(f"[OK] Created {len(required_dirs)} required directories")

def main():
    """Main function to run the menu."""
    while True:
        display_menu()

        try:
            choice = input("\nEnter your choice (1-6): ").strip()

            if choice == "1":
                print("\n[LAUNCH] Launching Personal AI Employee with Professional UI...")
                print("This will start the system with a rich dashboard interface.")
                print("Press Ctrl+C to stop the system.\n")

                # Create required directories first
                create_directories()

                # Import and run the enhanced UI
                from launch import launch_with_ui
                launch_with_ui()

            elif choice == "2":
                print("\n[LAUNCH] Launching Personal AI Employee in Headless Mode...")
                print("This will start the system in background mode.")
                print("Press Ctrl+C to stop the system.\n")

                # Create required directories first
                create_directories()

                # Import and run the main system
                from main import PersonalAIEmployee
                ai_employee = PersonalAIEmployee()
                ai_employee.run()

            elif choice == "3":
                print("\n[CONFIG] Generating Configuration File...")
                from config import create_env_example
                create_env_example()
                print("\n[OK] Configuration example created as .env.example")
                print("Please copy it to .env and customize for your setup.")
                print("Then run the system again with proper API keys.")
                input("\nPress Enter to continue...")

            elif choice == "4":
                print("\n[REPORT] Project Status Report:")
                print("-" * 30)

                try:
                    with open("PROJECT_STATUS_REPORT.md", "r", encoding="utf-8") as f:
                        content = f.read()
                        print(content)
                except FileNotFoundError:
                    print("Project status report not found.")
                input("\nPress Enter to continue...")

            elif choice == "5":
                print("\n[CHECK] Checking System Dependencies...")
                check_dependencies()
                input("\nPress Enter to continue...")

            elif choice == "6":
                print("\n[EXIT] Thank you for using Personal AI Employee System!")
                print("Exiting...")
                break

            else:
                print("\n[ERROR] Invalid choice. Please enter a number between 1-6.")
                input("Press Enter to continue...")

        except KeyboardInterrupt:
            print("\n\n[INTERRUPT] Operation interrupted by user.")
            break
        except Exception as e:
            print(f"\n[ERROR] An error occurred: {str(e)}")
            input("Press Enter to continue...")

if __name__ == "__main__":
    main()
