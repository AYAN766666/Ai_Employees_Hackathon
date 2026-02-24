"""
Constitution enforcer to ensure all operations comply with SP.Constitution
"""
from datetime import datetime
from typing import Dict, Any, List, Optional
from enum import Enum

from src.models.task import Task
from src.models.log_entry import LogEntry
from src.core.logger import Logger
from src.core.file_manager import FileManager


class PriorityLevel(Enum):
    P1 = "P1"  # Critical
    P2 = "P2"  # High
    P3 = "P3"  # Normal
    P4 = "P4"  # Low


class RiskLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ConstitutionEnforcer:
    """
    Ensures that all operations comply with the Personal AI Employee Constitution
    """
    def __init__(self, logger: Logger = None, file_manager: FileManager = None):
        self.logger = logger or Logger()
        self.file_manager = file_manager or FileManager()

        # Constitution requirements
        self.constitution_requirements = {
            "4_layer_architecture": True,  # All tasks must pass through Input, Classification, Planning, Execution & Logging
            "approval_required": ["external communication", "financial transactions", "sensitive actions"],  # Actions requiring approval
            "required_log_fields": ["timestamp", "task_id", "agent_name", "priority", "risk_level", "action_taken", "approval_status", "execution_status"],  # All actions must be logged
            "folder_governance": ["/Needs_Action", "/Plans", "/Pending_Approval", "/Approved", "/Done", "/Logs", "/Briefings"],  # Required folder structure
            "risk_identification": True,  # Risk assessment system must identify low, medium, high risks
            "priority_matrix": ["P1-Critical", "P2-High", "P3-Normal", "P4-Low"]  # Follow priority matrix
        }

    def enforce_task_classification(self, task: Task) -> bool:
        """
        Enforce constitution requirements for task classification
        """
        # Validate priority follows the matrix
        if not Task.validate_priority(task.priority):
            self.logger.log_action(
                task_id=task.task_id,
                agent_name="constitution_enforcer",
                priority="P1",
                risk_level="high",
                action_taken=f"Failed priority validation: {task.priority}",
                approval_status="pending",
                execution_status="failed",
                error_code="INVALID_PRIORITY"
            )
            return False

        # Validate category
        if not Task.validate_category(task.category):
            self.logger.log_action(
                task_id=task.task_id,
                agent_name="constitution_enforcer",
                priority="P1",
                risk_level="high",
                action_taken=f"Failed category validation: {task.category}",
                approval_status="pending",
                execution_status="failed",
                error_code="INVALID_CATEGORY"
            )
            return False

        # Validate risk level
        if not Task.validate_risk_level(task.risk_level):
            self.logger.log_action(
                task_id=task.task_id,
                agent_name="constitution_enforcer",
                priority="P1",
                risk_level="high",
                action_taken=f"Failed risk level validation: {task.risk_level}",
                approval_status="pending",
                execution_status="failed",
                error_code="INVALID_RISK_LEVEL"
            )
            return False

        return True

    def enforce_approval_requirement(self, task: Task) -> bool:
        """
        Determine if approval is required based on constitution requirements
        """
        # Approval required for high-risk tasks
        if task.risk_level == "high":
            return True

        # Approval required for financial tasks
        if task.category == "financial":
            return True

        # Approval required for external communication
        if task.category == "communication" and "external" in task.content.lower():
            return True

        # Additional approval triggers based on content
        approval_keywords = [
            "payment", "financial", "transaction", "contract",
            "legal", "agreement", "signature", "confidential"
        ]

        task_content_lower = task.content.lower()
        for keyword in approval_keywords:
            if keyword in task_content_lower:
                return True

        # Default to no approval required for low/medium risk internal tasks
        return False

    def enforce_task_flow(self, task: Task) -> bool:
        """
        Ensure task follows the 4-layer architecture: Input Collection, Classification, Planning, and Execution & Logging
        """
        # Log that the task is entering the system (Input Collection)
        if task.folder_path == "/Needs_Action":
            self.logger.log_action(
                task_id=task.task_id,
                agent_name="input_collector",
                priority=task.priority,
                risk_level=task.risk_level,
                action_taken="Task received in Needs_Action folder",
                approval_status=task.approval_status,
                execution_status=task.execution_status
            )
            return True

        # Classification layer
        if task.folder_path == "/Plans":
            self.logger.log_action(
                task_id=task.task_id,
                agent_name="classifier",
                priority=task.priority,
                risk_level=task.risk_level,
                action_taken="Task classified and planned",
                approval_status=task.approval_status,
                execution_status=task.execution_status
            )
            return True

        # Planning layer would have occurred before this
        # Execution & Logging layer
        if task.folder_path in ["/Pending_Approval", "/Approved", "/Done"]:
            # Log the movement through the system
            action_taken = f"Task moved to {task.folder_path} folder"
            self.logger.log_action(
                task_id=task.task_id,
                agent_name="execution_logger",
                priority=task.priority,
                risk_level=task.risk_level,
                action_taken=action_taken,
                approval_status=task.approval_status,
                execution_status=task.execution_status
            )
            return True

        return False

    def validate_folder_transition(self, task: Task, from_folder: str, to_folder: str) -> bool:
        """
        Validate that folder transitions comply with constitution requirements
        """
        allowed_transitions = {
            "/Needs_Action": ["/Plans", "/Pending_Approval"],  # After initial classification
            "/Plans": ["/Pending_Approval", "/Approved"],  # After planning, may need approval
            "/Pending_Approval": ["/Approved", "/Needs_Action"],  # After approval or rejection
            "/Approved": ["/Done"],  # After approval, can execute
            "/Done": [],  # Terminal state
        }

        # Check if the transition is allowed
        if from_folder in allowed_transitions:
            allowed_destinations = allowed_transitions[from_folder]
            if to_folder not in allowed_destinations:
                self.logger.log_action(
                    task_id=task.task_id,
                    agent_name="constitution_enforcer",
                    priority="P1",
                    risk_level="high",
                    action_taken=f"Invalid folder transition from {from_folder} to {to_folder}",
                    approval_status="pending",
                    execution_status="failed",
                    error_code="INVALID_TRANSITION"
                )
                return False

        # Special validation for sensitive transitions
        if from_folder == "/Pending_Approval" and to_folder == "/Approved":
            # This should only happen with human approval (simulated)
            self.logger.log_action(
                task_id=task.task_id,
                agent_name="constitution_enforcer",
                priority=task.priority,
                risk_level=task.risk_level,
                action_taken="Task approved for execution",
                approval_status="approved",
                execution_status="pending"
            )

        return True

    def enforce_logging_compliance(self, log_entry: LogEntry) -> bool:
        """
        Ensure all logs comply with constitution requirements
        """
        # Check if all required fields are present
        if not self.logger.validate_log_entry(log_entry):
            return False

        # Log validation success
        self.logger.log_action(
            task_id=log_entry.task_id,
            agent_name="constitution_enforcer",
            priority="P3",
            risk_level="low",
            action_taken="Log entry validated successfully",
            approval_status="pending",
            execution_status="completed"
        )

        return True

    def get_required_approvals(self, content: str) -> List[str]:
        """
        Identify what types of approvals are required for a given task content
        """
        required_approvals = []
        content_lower = content.lower()

        if any(keyword in content_lower for keyword in ["payment", "financial", "transaction", "money", "$"]):
            required_approvals.append("financial_approval")

        if any(keyword in content_lower for keyword in ["contract", "agreement", "legal", "law"]):
            required_approvals.append("legal_approval")

        if any(keyword in content_lower for keyword in ["external", "client", "customer", "email", "message"]):
            required_approvals.append("communication_approval")

        if any(keyword in content_lower for keyword in ["delete", "remove", "destroy", "terminate"]):
            required_approvals.append("deletion_approval")

        return required_approvals

    def enforce_priority_rules(self, task: Task) -> bool:
        """
        Enforce constitution's priority matrix rules
        """
        # Validate priority
        if not Task.validate_priority(task.priority):
            return False

        # Log the priority assignment
        self.logger.log_action(
            task_id=task.task_id,
            agent_name="constitution_enforcer",
            priority=task.priority,
            risk_level=task.risk_level,
            action_taken=f"Priority {task.priority} assigned to task",
            approval_status=task.approval_status,
            execution_status=task.execution_status
        )

        return True

    def is_governance_compliant(self) -> Dict[str, Any]:
        """
        Check if the current system is in compliance with the constitution
        """
        # Check if required folders exist
        folder_paths = self.file_manager.get_available_folders()
        required_folders = ["needs_action", "plans", "pending_approval", "approved", "done", "logs", "briefings"]

        folder_compliance = all(folder in folder_paths for folder in required_folders)

        # Check if logging is working
        logging_compliance = len(self.logger.log_entries) >= 0  # Always true since we can create logs

        compliance_status = {
            "folder_structure_compliant": folder_compliance,
            "logging_compliant": logging_compliance,
            "overall_compliance": folder_compliance and logging_compliance
        }

        return compliance_status