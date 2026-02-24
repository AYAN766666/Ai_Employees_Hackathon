"""
Logging system that follows the constitution requirements for logging
"""
from datetime import datetime
import json
from typing import Dict, Any, Optional
from pathlib import Path

from src.models.log_entry import LogEntry
from src.core.file_manager import FileManager


class Logger:
    """
    Logging system that ensures all actions are logged with required fields as per constitution
    """
    def __init__(self, file_manager: FileManager = None):
        self.file_manager = file_manager or FileManager()
        self.log_entries = []

    def log_action(
        self,
        task_id: str,
        agent_name: str,
        priority: str,
        risk_level: str,
        action_taken: str,
        approval_status: str,
        execution_status: str,
        error_code: Optional[str] = None
    ) -> LogEntry:
        """
        Create and save a log entry with all required fields from constitution
        """
        log_entry = LogEntry(
            task_id=task_id,
            agent_name=agent_name,
            priority=priority,
            risk_level=risk_level,
            action_taken=action_taken,
            approval_status=approval_status,
            execution_status=execution_status,
            error_code=error_code
        )

        # Add to in-memory list
        self.log_entries.append(log_entry)

        # Save to file system
        log_data = {
            "log_id": log_entry.log_id,
            "timestamp": log_entry.timestamp.isoformat(),
            "task_id": log_entry.task_id,
            "agent_name": log_entry.agent_name,
            "priority": log_entry.priority,
            "risk_level": log_entry.risk_level,
            "action_taken": log_entry.action_taken,
            "approval_status": log_entry.approval_status,
            "execution_status": log_entry.execution_status,
            "error_code": log_entry.error_code
        }

        # Create unique filename for each log
        filename = f"log_{log_entry.timestamp.strftime('%Y%m%d_%H%M%S')}_{log_entry.log_id[:8]}.json"
        filepath = self.file_manager.create_log_entry(log_data, filename)

        print(f"Logged action: {action_taken} for task {task_id} by {agent_name}")
        return log_entry

    def get_logs_by_task(self, task_id: str) -> list:
        """
        Retrieve all logs for a specific task
        """
        matching_logs = []
        for log_entry in self.log_entries:
            if log_entry.task_id == task_id:
                matching_logs.append(log_entry)
        return matching_logs

    def get_recent_logs(self, limit: int = 50) -> list:
        """
        Retrieve the most recent logs up to the specified limit
        """
        # Sort logs by timestamp in descending order and return up to limit
        sorted_logs = sorted(self.log_entries, key=lambda x: x.timestamp, reverse=True)
        return sorted_logs[:limit]

    def validate_log_entry(self, log_entry: LogEntry) -> bool:
        """
        Validate that a log entry has all required fields per constitution
        """
        required_fields = [
            log_entry.timestamp,
            log_entry.task_id,
            log_entry.agent_name,
            log_entry.priority,
            log_entry.risk_level,
            log_entry.action_taken,
            log_entry.approval_status,
            log_entry.execution_status
        ]

        # Check if all required fields have values
        for field in required_fields:
            if field is None:
                return False

        # Validate specific fields according to constitution requirements
        if not LogEntry.validate_priority(log_entry.priority):
            return False
        if not LogEntry.validate_risk_level(log_entry.risk_level):
            return False
        if not LogEntry.validate_approval_status(log_entry.approval_status):
            return False
        if not LogEntry.validate_execution_status(log_entry.execution_status):
            return False

        return True

    def get_logs_by_agent(self, agent_name: str) -> list:
        """
        Retrieve all logs for a specific agent
        """
        matching_logs = []
        for log_entry in self.log_entries:
            if log_entry.agent_name == agent_name:
                matching_logs.append(log_entry)
        return matching_logs

    def get_logs_by_date_range(self, start_date: datetime, end_date: datetime) -> list:
        """
        Retrieve logs within a specific date range
        """
        matching_logs = []
        for log_entry in self.log_entries:
            if start_date <= log_entry.timestamp <= end_date:
                matching_logs.append(log_entry)
        return matching_logs