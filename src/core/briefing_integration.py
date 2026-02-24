"""
Briefing Integration module for the Personal AI Employee system.
Handles automatic generation and scheduling of CEO briefings.
"""

import os
import threading
import time
from datetime import datetime, timedelta
from typing import Dict, Any
from pathlib import Path
from dotenv import load_dotenv
import logging

from src.core.logger import Logger
from src.core.file_manager import FileManager
from src.agents.briefing_agent import ExecutiveBriefingAgent


class BriefingIntegration:
    """
    Class to handle briefing generation and integration with the rest of the system.
    """

    def __init__(self, logger: Logger, file_manager: FileManager):
        load_dotenv()
        self.logger = logger
        self.file_manager = file_manager

        # Initialize briefing agent
        self.briefing_agent = ExecutiveBriefingAgent(logger, file_manager)

        # System state
        self.is_running = False
        self.briefing_thread = None
        self.setup_logging()

    def setup_logging(self):
        """Set up logging for the briefing integration"""
        log_dir = self.file_manager.get_folder_path('logs')
        if log_dir:
            logging.basicConfig(
                level=logging.INFO,
                format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                handlers=[
                    logging.FileHandler(log_dir / 'briefing_integration.log'),
                    logging.StreamHandler()
                ]
            )
        self.logger_obj = logging.getLogger(self.__class__.__name__)

    def generate_weekly_briefing(self) -> str:
        """
        Generate the weekly CEO briefing.
        """
        try:
            self.logger_obj.info("Generating weekly CEO briefing...")

            # Generate and save the briefing
            briefing_path = self.briefing_agent.save_briefing_to_file("weekly")

            success_msg = f"Weekly CEO briefing generated successfully: {briefing_path}"
            self.logger.log_action(
                task_id="weekly_briefing",
                agent_name="briefing_integration",
                priority="P2",
                risk_level="low",
                action_taken=success_msg,
                approval_status="n/a",
                execution_status="completed"
            )

            return briefing_path

        except Exception as e:
            error_msg = f"Failed to generate weekly briefing: {str(e)}"
            self.logger.log_action(
                task_id="weekly_briefing",
                agent_name="briefing_integration",
                priority="P1",
                risk_level="high",
                action_taken=error_msg,
                approval_status="n/a",
                execution_status="failed",
                error_code="BRIEFING_GENERATION_ERROR"
            )
            return None

    def generate_daily_briefing(self) -> str:
        """
        Generate a daily briefing with system status.
        """
        try:
            self.logger_obj.info("Generating daily briefing...")

            # Generate and save the briefing
            briefing_path = self.briefing_agent.save_briefing_to_file("daily")

            success_msg = f"Daily briefing generated successfully: {briefing_path}"
            self.logger.log_action(
                task_id="daily_briefing",
                agent_name="briefing_integration",
                priority="P3",
                risk_level="low",
                action_taken=success_msg,
                approval_status="n/a",
                execution_status="completed"
            )

            return briefing_path

        except Exception as e:
            error_msg = f"Failed to generate daily briefing: {str(e)}"
            self.logger.log_action(
                task_id="daily_briefing",
                agent_name="briefing_integration",
                priority="P2",
                risk_level="medium",
                action_taken=error_msg,
                approval_status="n/a",
                execution_status="failed",
                error_code="DAILY_BRIEFING_ERROR"
            )
            return None

    def schedule_briefings(self):
        """
        Run the briefing scheduler in a loop.
        """
        self.logger_obj.info("Starting briefing scheduler...")
        self.is_running = True

        while self.is_running:
            try:
                now = datetime.now()

                # Generate weekly CEO briefing every Monday at 8 AM
                if now.weekday() == 0 and now.hour == 8 and now.minute < 5:  # Monday at 8 AM
                    self.generate_weekly_briefing()
                    # Wait a minute to avoid generating multiple times in the same minute
                    time.sleep(60)

                # Generate daily briefing every day at 9 AM
                elif now.hour == 9 and now.minute < 5:  # Daily at 9 AM
                    self.generate_daily_briefing()
                    # Wait a minute to avoid generating multiple times in the same minute
                    time.sleep(60)

            except Exception as e:
                self.logger_obj.error(f"Error in briefing scheduler: {e}")

            # Check every minute
            time.sleep(60)

    def start_scheduler(self):
        """
        Start the briefing scheduler in a background thread.
        """
        if self.briefing_thread and self.briefing_thread.is_alive():
            self.logger_obj.warning("Briefing scheduler is already running")
            return

        self.briefing_thread = threading.Thread(target=self.schedule_briefings, daemon=True)
        self.briefing_thread.start()
        self.logger_obj.info("Briefing scheduler started in background thread")

    def stop_scheduler(self):
        """
        Stop the briefing scheduler.
        """
        self.logger_obj.info("Stopping briefing scheduler...")
        self.is_running = False
        if self.briefing_thread:
            self.briefing_thread.join(timeout=5)  # Wait up to 5 seconds for graceful shutdown
        self.logger_obj.info("Briefing scheduler stopped")

    def manual_briefing_request(self, period: str = "weekly") -> Dict[str, Any]:
        """
        Manually request a briefing generation (for testing or on-demand use).

        Args:
            period: The period for the briefing ('daily', 'weekly', etc.)

        Returns:
            Dict with the result of the briefing generation
        """
        try:
            if period == "weekly":
                result_path = self.generate_weekly_briefing()
            elif period == "daily":
                result_path = self.generate_daily_briefing()
            else:
                result_path = self.briefing_agent.save_briefing_to_file(period)

            if result_path:
                return {
                    "status": "success",
                    "message": f"{period.title()} briefing generated successfully",
                    "path": result_path
                }
            else:
                return {
                    "status": "error",
                    "message": f"Failed to generate {period} briefing"
                }

        except Exception as e:
            error_msg = f"Failed to manually generate {period} briefing: {str(e)}"
            self.logger.log_action(
                task_id=f"manual_{period}_briefing",
                agent_name="briefing_integration",
                priority="P2",
                risk_level="medium",
                action_taken=error_msg,
                approval_status="n/a",
                execution_status="failed",
                error_code="MANUAL_BRIEFING_ERROR"
            )
            return {
                "status": "error",
                "message": error_msg
            }


def main():
    """
    Main function to test the briefing integration.
    """
    from src.core.logger import Logger
    from src.core.file_manager import FileManager

    logger = Logger()
    file_manager = FileManager()
    briefing_integration = BriefingIntegration(logger, file_manager)

    # Generate a manual weekly briefing for testing
    result = briefing_integration.manual_briefing_request("weekly")
    print(f"Weekly briefing result: {result}")

    # Generate a manual daily briefing for testing
    result = briefing_integration.manual_briefing_request("daily")
    print(f"Daily briefing result: {result}")


if __name__ == "__main__":
    main()