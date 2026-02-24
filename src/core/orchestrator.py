"""
Main orchestrator for the Personal AI Employee system.
Manages all watchers, coordinates their activities, and handles the overall system workflow.
"""

import os
import time
import threading
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
from dotenv import load_dotenv
import logging

from .gmail_watcher import GmailWatcher
from .filesystem_watcher import FilesystemWatcher
from .facebook_watcher import FacebookWatcher
from .linkedin_watcher import LinkedInWatcher
from .whatsapp_monitor import WhatsAppMonitor
from .whatsapp_mcp import WhatsAppMCP
from .email_mcp import EmailMCP
from .linkedin_mcp import LinkedInMCP
from .facebook_mcp import FacebookMCP
from .odoo_integration import OdooIntegration
from .scheduler import Scheduler
from .briefing_integration import BriefingIntegration
from .task_processor import TaskProcessor
from .file_manager import FileManager
from .logger import Logger


class Orchestrator:
    """
    Main orchestrator that manages all components of the Personal AI Employee system.
    """

    def __init__(self, vault_path: str = None):
        # Load environment variables
        load_dotenv()

        # Set up vault path
        self.vault_path = Path(vault_path) if vault_path else Path(os.getenv('VAULT_PATH', '.'))

        # Initialize system components
        self.task_processor = TaskProcessor()
        self.file_manager = FileManager()
        self.logger = Logger(self.file_manager)

        # Setup logging first (before components that use logger_obj)
        self.setup_logging()

        # Initialize watchers
        self.watchers = []
        self.watcher_threads = []
        self._initialize_watchers()

        # Initialize MCP modules
        self.email_mcp = EmailMCP(self.logger, self.file_manager)
        self.linkedin_mcp = LinkedInMCP(self.logger, self.file_manager)
        self.facebook_mcp = FacebookMCP(self.logger, self.file_manager)
        self.whatsapp_monitor = WhatsAppMonitor(self.logger, self.file_manager)
        self.whatsapp_mcp = WhatsAppMCP(self.logger, self.file_manager)

        # Initialize integrations
        self.odoo_integration = OdooIntegration(self.logger, self.file_manager)
        self.briefing_integration = BriefingIntegration(self.logger, self.file_manager)

        # Initialize scheduler
        self.scheduler = Scheduler(str(self.vault_path))

        # System state
        self.is_running = False

    def setup_logging(self):
        """Set up logging for the orchestrator"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.vault_path / 'logs' / 'orchestrator.log'),
                logging.StreamHandler()
            ]
        )
        self.logger_obj = logging.getLogger(self.__class__.__name__)

    def _initialize_watchers(self):
        """Initialize all watchers with error handling."""
        # Gmail Watcher
        try:
            if os.getenv('GMAIL_ACCESS_TOKEN'):
                gmail_watcher = GmailWatcher(str(self.vault_path))
                self.watchers.append(('Gmail Watcher', gmail_watcher))
                self.logger_obj.info("Gmail Watcher initialized")
        except Exception as e:
            self.logger_obj.warning(f"Could not initialize Gmail Watcher: {e}")

        # File System Watcher
        try:
            filesystem_watcher = FilesystemWatcher(str(self.vault_path))
            self.watchers.append(('File System Watcher', filesystem_watcher))
            self.logger_obj.info("File System Watcher initialized")
        except Exception as e:
            self.logger_obj.warning(f"Could not initialize File System Watcher: {e}")

        # Facebook Watcher
        try:
            if os.getenv('FACEBOOK_ACCESS_TOKEN'):
                facebook_watcher = FacebookWatcher(str(self.vault_path))
                self.watchers.append(('Facebook Watcher', facebook_watcher))
                self.logger_obj.info("Facebook Watcher initialized")
        except Exception as e:
            self.logger_obj.warning(f"Could not initialize Facebook Watcher: {e}")

        # LinkedIn Watcher
        try:
            if os.getenv('LINKEDIN_ACCESS_TOKEN'):
                linkedin_watcher = LinkedInWatcher(str(self.vault_path))
                self.watchers.append(('LinkedIn Watcher', linkedin_watcher))
                self.logger_obj.info("LinkedIn Watcher initialized")
        except Exception as e:
            self.logger_obj.warning(f"Could not initialize LinkedIn Watcher: {e}")

    def start_watchers(self):
        """Start all watchers in separate threads."""
        for name, watcher in self.watchers:
            thread = threading.Thread(
                target=self._run_watcher,
                args=(name, watcher),
                daemon=True,
                name=name
            )
            thread.start()
            self.watcher_threads.append((name, thread))
            self.logger_obj.info(f"Started {name}")

    def _run_watcher(self, name: str, watcher):
        """Run a single watcher in a thread with error handling."""
        try:
            self.logger_obj.info(f"{name} starting...")
            watcher.run()
        except Exception as e:
            self.logger_obj.error(f"{name} encountered an error: {e}")

    def process_tasks_periodically(self):
        """Process tasks in Needs_Action and Pending_Approval folders periodically."""
        while self.is_running:
            try:
                # Process tasks in Needs_Action
                needs_action_count = len(self.file_manager.list_tasks_in_folder("needs_action"))
                if needs_action_count > 0:
                    self.logger_obj.info(f"Processing {needs_action_count} task(s) in Needs_Action")
                    result = self.task_processor.process_tasks_in_folder("needs_action")
                    self.logger_obj.info(f"Processed {result['processed_count']} tasks in Needs_Action")

                # Process tasks in Pending_Approval
                pending_approval_count = len(self.file_manager.list_tasks_in_folder("pending_approval"))
                if pending_approval_count > 0:
                    self.logger_obj.info(f"Processing {pending_approval_count} task(s) in Pending_Approval")
                    result = self.task_processor.process_tasks_in_folder("pending_approval")
                    self.logger_obj.info(f"Processed {result['processed_count']} tasks in Pending_Approval")

                # Process tasks in Approved folder
                approved_count = len(self.file_manager.list_tasks_in_folder("approved"))
                if approved_count > 0:
                    self.logger_obj.info(f"Processing {approved_count} task(s) in Approved")
                    result = self.task_processor.process_tasks_in_folder("approved")
                    self.logger_obj.info(f"Processed {result['processed_count']} tasks in Approved")

            except Exception as e:
                self.logger_obj.error(f"Error processing tasks: {e}")

            # Wait before next processing cycle
            time.sleep(30)  # Process tasks every 30 seconds

    def start_task_processor(self):
        """Start the task processor in a separate thread."""
        thread = threading.Thread(
            target=self.process_tasks_periodically,
            daemon=True,
            name="TaskProcessor"
        )
        thread.start()
        self.logger_obj.info("Started Task Processor")

    def start_scheduler(self):
        """Start the scheduler in a separate thread."""
        self.scheduler.start()
        self.logger_obj.info("Started Scheduler")

    def start_briefing_scheduler(self):
        """Start the briefing scheduler in a separate thread."""
        self.briefing_integration.start_scheduler()
        self.logger_obj.info("Started Briefing Scheduler")

    def run(self):
        """Run the orchestrator main loop."""
        self.logger_obj.info("Starting Personal AI Employee Orchestrator...")
        self.is_running = True

        # Start all watchers
        self.start_watchers()

        # Start task processor
        self.start_task_processor()

        # Start scheduler
        self.start_scheduler()

        # Start briefing scheduler
        self.start_briefing_scheduler()

        # Main loop - keep the orchestrator running
        try:
            while self.is_running:
                # Check system status periodically
                status = self.task_processor.get_system_status()
                self.logger_obj.info(f"System Status - Needs Action: {status['folders']['needs_action']}, "
                                    f"Pending Approval: {status['folders']['pending_approval']}, "
                                    f"Approved: {status['folders']['approved']}, "
                                    f"Done: {status['folders']['done']}")

                time.sleep(60)  # Log status every minute

        except KeyboardInterrupt:
            self.logger_obj.info("Received interrupt signal")
        except Exception as e:
            self.logger_obj.error(f"Orchestrator error: {e}")
        finally:
            self.stop()

    def stop(self):
        """Stop the orchestrator and all components."""
        self.logger_obj.info("Stopping Personal AI Employee Orchestrator...")
        self.is_running = False

        # Stop briefing scheduler
        self.briefing_integration.stop_scheduler()

        # Stop scheduler
        self.scheduler.stop()

        # Wait for all threads to finish (with a timeout)
        for name, thread in self.watcher_threads:
            if thread.is_alive():
                self.logger_obj.info(f"Waiting for {name} to stop...")
                thread.join(timeout=5)  # Wait up to 5 seconds

        self.logger_obj.info("Personal AI Employee Orchestrator stopped")

    def get_system_status(self) -> Dict[str, Any]:
        """Get the overall system status."""
        status = self.task_processor.get_system_status()
        status['watchers'] = len(self.watchers)
        status['active_watcher_threads'] = sum(1 for _, thread in self.watcher_threads if thread.is_alive())
        status['is_running'] = self.is_running
        status['scheduler_status'] = 'running' if hasattr(self.scheduler, 'is_running') and self.scheduler.is_running else 'stopped'
        status['briefing_scheduler_status'] = 'running' if hasattr(self.briefing_integration, 'is_running') and self.briefing_integration.is_running else 'stopped'
        status['odoo_connected'] = self.odoo_integration.check_connection() if self.odoo_integration else False
        return status


def main():
    """Main function to run the orchestrator."""
    import sys

    # Use vault path from command line argument or environment variable
    vault_path = sys.argv[1] if len(sys.argv) > 1 else os.getenv('VAULT_PATH', '.')

    # Create and run the orchestrator
    orchestrator = Orchestrator(vault_path)
    orchestrator.run()


if __name__ == "__main__":
    main()