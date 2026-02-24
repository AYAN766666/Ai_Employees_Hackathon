"""
Main entry point for the Personal AI Employee system.
Uses Gemini AI for intelligent processing.
"""

import os
import sys
import signal
import threading
import time
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from config import Config, get_active_config
from src.core.orchestrator import Orchestrator
from src.core.watchdog import Watchdog
from terminal_ui import TerminalUI


class PersonalAIEmployee:
    """
    Main class for the Personal AI Employee system.
    Uses Gemini AI for intelligent processing.
    """

    def __init__(self, memory_efficient=False):
        self.config = get_active_config()
        self.memory_efficient = memory_efficient
        print(f"Initializing Personal AI Employee with Gemini AI implementation")
        if memory_efficient:
            print("Running in memory-efficient mode")

        # Create necessary directories
        self._setup_directories()

        # Initialize components
        self.orchestrator = None
        self.watchdog = None
        self.ui = TerminalUI()

        # Setup signal handling
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

        self.running = False

    def _setup_directories(self):
        """Create necessary directories if they don't exist."""
        directories = [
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

        for directory in directories:
            Path(directory).mkdir(exist_ok=True)

    def _signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully."""
        print(f"\nReceived signal {signum}. Shutting down gracefully...")
        self.shutdown()
        sys.exit(0)

    def initialize_components(self):
        """Initialize system components."""
        print("Initializing system components...")

        # Initialize orchestrator
        try:
            self.orchestrator = Orchestrator(self.config["vault_path"])
            print("[OK] Orchestrator initialized")
        except Exception as e:
            print(f"[FAIL] Failed to initialize orchestrator: {e}")
            return False

        # Initialize watchdog
        try:
            self.watchdog = Watchdog(self.config["vault_path"])
            print("[OK] Watchdog initialized")
        except Exception as e:
            print(f"[FAIL] Failed to initialize watchdog: {e}")
            return False

        return True

    def start_system(self):
        """Start the AI Employee system."""
        print("Starting Personal AI Employee system...")

        if not self.initialize_components():
            print("Failed to initialize components. Exiting.")
            return False

        # Start watchdog first
        if self.watchdog:
            self.watchdog.start()
            print("[OK] Watchdog started")

        # Start orchestrator
        if self.orchestrator:
            # Run orchestrator in a separate thread
            self.orchestrator_thread = threading.Thread(
                target=self.orchestrator.run,
                daemon=True,
                name="Orchestrator"
            )
            self.orchestrator_thread.start()
            print("[OK] Orchestrator started")

        self.running = True
        print(f"\n💼 Personal AI Employee is now running!")
        print(f"   AI Implementation: Gemini")
        print(f"   Vault Path: {self.config['vault_path']}")
        print(f"   Memory Efficient Mode: {self.memory_efficient}")
        print(f"   Features Enabled: {sum(1 for v in self.config['features'].values() if v)}")
        print("\nSystem is running. Press Ctrl+C to stop.")

        return True

    def run_ui(self):
        """Run the terminal UI."""
        try:
            self.ui.run()
        except KeyboardInterrupt:
            print("\nShutting down UI...")
        except Exception as e:
            print(f"Error in UI: {e}")

    def run(self):
        """Run the main system."""
        # Check if we should run in UI mode or headless mode
        if len(sys.argv) > 1 and sys.argv[1] == "--ui":
            # Run with UI
            if self.start_system():
                self.run_ui()
        else:
            # Run headless
            if self.start_system():
                try:
                    # Keep the main thread alive
                    while self.running:
                        time.sleep(1)
                except KeyboardInterrupt:
                    print("\nReceived interrupt signal...")
                    self.shutdown()

    def shutdown(self):
        """Shutdown the system gracefully."""
        print("\nShutting down Personal AI Employee system...")

        self.running = False

        # Stop orchestrator
        if self.orchestrator:
            # Note: In a real implementation, orchestrator should have a stop method
            print("[OK] Orchestrator shutdown initiated")

        # Stop watchdog
        if self.watchdog:
            self.watchdog.stop()
            print("[OK] Watchdog stopped")

        print("Personal AI Employee system shutdown complete.")


def main():
    """Main function to run the Personal AI Employee."""
    # Check if we should generate configuration
    if len(sys.argv) > 1 and sys.argv[1] == "--config":
        from config import create_env_example
        create_env_example()
        print("Configuration example created as .env.example")
        print("Please copy it to .env and customize for your setup.")
        return

    # Check for memory efficient flag
    memory_efficient = "--memory-efficient" in sys.argv or "--me" in sys.argv

    # Create the AI Employee instance and run
    ai_employee = PersonalAIEmployee(memory_efficient=memory_efficient)
    ai_employee.run()


if __name__ == "__main__":
    main()
