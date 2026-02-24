"""
Watchdog process for the Personal AI Employee system.
Monitors and restarts critical processes to ensure system reliability.
"""

import os
import time
import subprocess
import threading
from datetime import datetime
from pathlib import Path
import logging
import signal
import sys
from dotenv import load_dotenv


class Watchdog:
    """
    Watchdog process that monitors and restarts critical system components.
    """

    def __init__(self, vault_path: str = None):
        # Load environment variables
        load_dotenv()

        # Set up vault path
        self.vault_path = Path(vault_path) if vault_path else Path(os.getenv('VAULT_PATH', '.'))

        # Define critical processes to monitor
        self.processes = {
            'orchestrator': {
                'cmd': ['python', 'src/core/orchestrator.py'],
                'restart_cmd': ['python', 'src/core/orchestrator.py'],
                'working_dir': os.getcwd(),
                'status_file': self.vault_path / 'logs' / 'orchestrator_status.txt',
                'restart_count': 0,
                'max_restarts': 5,
                'last_restart': None
            }
        }

        # Process tracking
        self.process_handles = {}
        self.is_running = False
        self.setup_logging()

    def setup_logging(self):
        """Set up logging for the watchdog"""
        log_dir = self.vault_path / 'logs'
        log_dir.mkdir(exist_ok=True)

        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_dir / 'watchdog.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(self.__class__.__name__)

    def start_process(self, name: str, details: dict):
        """Start a monitored process."""
        try:
            # Change to working directory
            original_cwd = os.getcwd()
            os.chdir(details['working_dir'])

            # Start the process
            process = subprocess.Popen(
                details['cmd'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            # Restore original working directory
            os.chdir(original_cwd)

            self.process_handles[name] = {
                'process': process,
                'details': details,
                'start_time': datetime.now()
            }

            self.logger.info(f"Started process '{name}' with PID {process.pid}")
            return True

        except Exception as e:
            self.logger.error(f"Failed to start process '{name}': {e}")
            return False

    def check_process_health(self, name: str, handle: dict):
        """Check if a process is still running."""
        process = handle['process']
        return process.poll() is None  # Returns None if process is still running

    def restart_process(self, name: str):
        """Restart a failed process."""
        if name not in self.processes:
            return False

        details = self.processes[name]

        # Check restart limits
        if details['restart_count'] >= details['max_restarts']:
            self.logger.error(f"Process '{name}' has exceeded max restarts ({details['max_restarts']})")
            return False

        # Check if we should respect rate limiting
        if details['last_restart']:
            time_since_last = datetime.now() - details['last_restart']
            if time_since_last.total_seconds() < 60:  # Don't restart more than once per minute
                self.logger.warning(f"Rate limiting restart for process '{name}'")
                return False

        self.logger.info(f"Restarting process '{name}'")

        try:
            # Start the process again
            if self.start_process(name, details):
                details['restart_count'] += 1
                details['last_restart'] = datetime.now()
                return True
            else:
                return False
        except Exception as e:
            self.logger.error(f"Failed to restart process '{name}': {e}")
            return False

    def monitor_processes(self):
        """Monitor all processes and restart failed ones."""
        while self.is_running:
            try:
                for name, handle in self.process_handles.items():
                    if not self.check_process_health(name, handle):
                        self.logger.warning(f"Process '{name}' has stopped")

                        # Try to restart the process
                        if self.restart_process(name):
                            self.logger.info(f"Successfully restarted process '{name}'")
                        else:
                            self.logger.error(f"Failed to restart process '{name}'")

                            # Remove the dead process from tracking
                            if name in self.process_handles:
                                del self.process_handles[name]

            except Exception as e:
                self.logger.error(f"Error in process monitoring: {e}")

            # Wait before next check
            time.sleep(10)

    def start(self):
        """Start the watchdog and all monitored processes."""
        self.logger.info("Starting Watchdog...")
        self.is_running = True

        # Start all processes
        for name, details in self.processes.items():
            if not self.start_process(name, details):
                self.logger.error(f"Failed to start process '{name}'")

        # Start monitoring thread
        monitor_thread = threading.Thread(target=self.monitor_processes, daemon=True)
        monitor_thread.start()

        # Main loop
        try:
            while self.is_running:
                # Log system status
                active_processes = len([name for name, handle in self.process_handles.items()
                                      if self.check_process_health(name, handle)])
                self.logger.info(f"Watchdog status: {active_processes}/{len(self.processes)} processes running")

                time.sleep(30)  # Log status every 30 seconds

        except KeyboardInterrupt:
            self.logger.info("Received interrupt signal")
        except Exception as e:
            self.logger.error(f"Watchdog error: {e}")
        finally:
            self.stop()

    def stop(self):
        """Stop the watchdog and all monitored processes."""
        self.logger.info("Stopping Watchdog...")
        self.is_running = False

        # Terminate all monitored processes
        for name, handle in self.process_handles.items():
            try:
                process = handle['process']
                if process.poll() is None:  # Process is still running
                    self.logger.info(f"Terminating process '{name}' (PID: {process.pid})")
                    process.terminate()

                    # Wait for process to terminate gracefully
                    try:
                        process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        self.logger.warning(f"Force killing process '{name}' (PID: {process.pid})")
                        process.kill()
            except Exception as e:
                self.logger.error(f"Error stopping process '{name}': {e}")

        self.logger.info("Watchdog stopped")


def signal_handler(signum, frame):
    """Handle termination signals."""
    global watchdog_instance
    if watchdog_instance:
        watchdog_instance.stop()
    sys.exit(0)


# Global reference for signal handler
watchdog_instance = None


def main():
    """Main function to run the watchdog."""
    global watchdog_instance

    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # Create and start the watchdog
    watchdog_instance = Watchdog()

    try:
        watchdog_instance.start()
    except KeyboardInterrupt:
        watchdog_instance.stop()


if __name__ == "__main__":
    main()