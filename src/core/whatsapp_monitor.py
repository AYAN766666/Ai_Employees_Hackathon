"""
WhatsApp monitoring module to detect messages and create tasks
"""
import os
import time
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path
import re
import json

from src.models.task import Task
from src.models.log_entry import LogEntry
from src.core.logger import Logger
from src.core.file_manager import FileManager
from src.config.settings import settings
from src.utils.helpers import sanitize_input


class WhatsAppMonitor:
    """
    WhatsApp monitoring module that detects messages and creates tasks
    This implementation uses file-based monitoring as a simulation
    since actual WhatsApp API integration would require official WhatsApp Business API
    """
    def __init__(self, logger: Logger = None, file_manager: FileManager = None):
        self.logger = logger or Logger()
        self.file_manager = file_manager or FileManager()
        self.is_monitoring = False
        self.monitoring_interval = 30  # seconds between checks
        self.whatsapp_monitor_dir = self.file_manager.root_path / "WhatsApp_Monitor"

        # Create monitoring directory if it doesn't exist
        self.whatsapp_monitor_dir.mkdir(exist_ok=True)

        # Initialize monitored sources
        self.sources = {
            "whatsapp_file": self.whatsapp_monitor_dir / "incoming_messages.txt",
            "test_messages": []
        }

        # Get WhatsApp credentials if available
        self.whatsapp_token = os.getenv("WHATSAPP_TOKEN")
        self.whatsapp_phone_number_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID")

    def start_monitoring(self):
        """
        Start monitoring for WhatsApp messages
        """
        self.is_monitoring = True
        print(f"WhatsApp monitoring started. Checking every {self.monitoring_interval} seconds.")

        while self.is_monitoring:
            try:
                self.check_for_new_messages()
                time.sleep(self.monitoring_interval)
            except KeyboardInterrupt:
                print("\nStopping WhatsApp monitoring...")
                self.stop_monitoring()
                break
            except Exception as e:
                self.logger.log_action(
                    task_id="whatsapp_monitor",
                    agent_name="whatsapp_monitor",
                    priority="P1",
                    risk_level="high",
                    action_taken=f"Error during WhatsApp monitoring: {str(e)}",
                    approval_status="n/a",
                    execution_status="failed",
                    error_code="WHATSAPP_MONITOR_ERROR"
                )
                time.sleep(self.monitoring_interval)

    def stop_monitoring(self):
        """
        Stop monitoring for WhatsApp messages
        """
        self.is_monitoring = False
        print("WhatsApp monitoring stopped.")

    def check_for_new_messages(self):
        """
        Check for new messages in the monitored source
        """
        # For simulation, we'll check a local file for new messages
        # In a real implementation, this would use WhatsApp Business API
        new_messages = self._get_new_messages_from_file()

        for message in new_messages:
            self._process_message(message)

    def _get_new_messages_from_file(self) -> List[Dict[str, Any]]:
        """
        Read messages from a file (simulation of WhatsApp API)
        """
        messages = []
        file_path = self.sources["whatsapp_file"]

        if file_path.exists():
            try:
                # Read the file and convert each line to a message object
                with open(file_path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()

                for line in lines:
                    line = line.strip()
                    if line:
                        # Parse the line as JSON if it's valid JSON
                        try:
                            message_data = json.loads(line)
                            messages.append(message_data)
                        except json.JSONDecodeError:
                            # If it's not JSON, treat the whole line as message content
                            messages.append({
                                "id": f"msg_{int(time.time())}",
                                "from": "unknown",
                                "timestamp": datetime.now().isoformat(),
                                "text": line,
                                "type": "text"
                            })

                # Clear the file after reading (in a real system, you'd track which messages you've processed)
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write("")

            except Exception as e:
                self.logger.log_action(
                    task_id="whatsapp_monitor",
                    agent_name="whatsapp_monitor",
                    priority="P2",
                    risk_level="medium",
                    action_taken=f"Error reading WhatsApp messages file: {str(e)}",
                    approval_status="n/a",
                    execution_status="failed"
                )

        return messages

    def _process_message(self, message: Dict[str, Any]):
        """
        Process a single WhatsApp message and create a task if needed
        """
        message_id = message.get('id', f"msg_{int(time.time())}")
        sender = message.get('from', 'unknown')
        text = message.get('text', message.get('body', ''))
        timestamp = message.get('timestamp', datetime.now().isoformat())

        # Log that we received a message
        self.logger.log_action(
            task_id=message_id,
            agent_name="whatsapp_monitor",
            priority="P3",
            risk_level="low",
            action_taken=f"Received WhatsApp message from {sender}: {text[:50]}{'...' if len(text) > 50 else ''}",
            approval_status="n/a",
            execution_status="received"
        )

        # Determine if this message should create a task
        task_info = self._analyze_message_for_task(text)

        if task_info:
            # Create a new task based on the message
            self._create_task_from_message(message, task_info)

    def _analyze_message_for_task(self, text: str) -> Optional[Dict[str, Any]]:
        """
        Analyze message text to determine if it should create a task and what kind of task
        """
        text_lower = text.lower()

        # Define patterns that indicate a task should be created
        task_patterns = {
            'urgent_task': [
                r'urgent', r'asap', r'as\s+soon\s+as\s+possible', r'now',
                r'important', r'critical', r'high\s+priority'
            ],
            'schedule_task': [
                r'schedule', r'book', r'meeting', r'appointment', r'setup', r'plan'
            ],
            'follow_up': [
                r'follow\s+up', r'check', r'look\s+into', r'research', r'find\s+out'
            ],
            'reminder': [
                r'reminder', r'remember', r'don\'t\s+forget', r'call', r'contact'
            ],
            'email_request': [
                r'email', r'send', r'mail', r'write', r'compose'
            ]
        }

        # Analyze the message
        task_type = None
        confidence = 0

        for task_type_key, patterns in task_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    # Simple confidence calculation based on pattern matches
                    confidence += 1
                    if not task_type:
                        task_type = task_type_key

        if task_type:
            # Determine priority based on content
            priority = "high" if task_type == "urgent_task" else "normal"

            return {
                "type": task_type,
                "priority": priority,
                "confidence": confidence,
                "original_text": text
            }

        return None

    def _create_task_from_message(self, message: Dict[str, Any], task_info: Dict[str, Any]):
        """
        Create a task from the WhatsApp message
        """
        sender = message.get('from', 'unknown')
        text = message.get('text', message.get('body', ''))
        timestamp = message.get('timestamp', datetime.now().isoformat())
        message_id = message.get('id', f"msg_{int(time.time())}")

        # Create task content
        task_content = f"""WhatsApp Message from {sender} received at {timestamp}:

{text}

---

## Message Analysis
- Type: {task_info['type']}
- Priority: {task_info['priority']}
- Confidence: {task_info['confidence']}/5

## Instructions
Process this WhatsApp request appropriately based on the message content.
"""

        # Create a Task object
        task = Task(
            content=task_content,
            priority=task_info['priority'],
            category="whatsapp_message",
            source="whatsapp",
            metadata={
                "whatsapp_message_id": message_id,
                "sender": sender,
                "original_text": text,
                "analysis": task_info
            }
        )

        # Save the task to the Needs_Action folder
        task_file_path = self.file_manager.create_task_file(task, "needs_action")

        # Log the task creation
        self.logger.log_action(
            task_id=task.task_id,
            agent_name="whatsapp_monitor",
            priority=task_info['priority'],
            risk_level="low",
            action_taken=f"Created task from WhatsApp message: {text[:50]}{'...' if len(text) > 50 else ''}",
            approval_status="n/a",
            execution_status="task_created"
        )

        print(f"Created task from WhatsApp message: {task.task_id}")

    def simulate_incoming_message(self, from_number: str, message_text: str):
        """
        Simulate an incoming WhatsApp message (for testing purposes)
        """
        message = {
            "id": f"sim_{int(time.time())}",
            "from": from_number,
            "timestamp": datetime.now().isoformat(),
            "text": message_text,
            "type": "text"
        }

        # Append the message to the monitoring file
        file_path = self.sources["whatsapp_file"]
        with open(file_path, 'a', encoding='utf-8') as f:
            f.write(json.dumps(message) + "\n")

        self._process_message(message)

    def get_monitoring_status(self) -> Dict[str, Any]:
        """
        Get the current status of WhatsApp monitoring
        """
        return {
            "is_monitoring": self.is_monitoring,
            "monitoring_interval": self.monitoring_interval,
            "monitoring_directory": str(self.whatsapp_monitor_dir),
            "last_check": datetime.now().isoformat(),
            "credentials_available": bool(self.whatsapp_token and self.whatsapp_phone_number_id)
        }


# For direct usage
def simulate_whatsapp_message(from_number: str, message_text: str):
    """
    Direct function to simulate a WhatsApp message for testing
    """
    logger = Logger()
    file_manager = FileManager()
    monitor = WhatsAppMonitor(logger, file_manager)

    monitor.simulate_incoming_message(from_number, message_text)