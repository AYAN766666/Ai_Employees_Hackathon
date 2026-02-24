"""
LogEntry entity model following the specification from data-model.md
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
import uuid


class LogEntry(BaseModel):
    """
    Record of system action containing comprehensive information for audit and governance
    """
    log_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.now)
    task_id: str = Field(..., description="Reference to the task being processed")
    agent_name: str = Field(..., description="Name of the agent that performed the action")
    priority: str = Field(..., description="Priority of the task at time of logging")
    risk_level: str = Field(..., description="Risk level of the task at time of logging")
    action_taken: str = Field(..., description="Description of the action taken")
    approval_status: str = Field(..., description="Current approval status")
    execution_status: str = Field(..., description="Current execution status")
    error_code: Optional[str] = Field(default=None, description="Error code if action resulted in error")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

    @classmethod
    def validate_priority(cls, priority: str) -> bool:
        """Validate that priority is one of P1, P2, P3, P4"""
        return priority in ["P1", "P2", "P3", "P4"]

    @classmethod
    def validate_risk_level(cls, risk_level: str) -> bool:
        """Validate that risk level is one of low, medium, high"""
        return risk_level in ["low", "medium", "high"]

    @classmethod
    def validate_approval_status(cls, approval_status: str) -> bool:
        """Validate that approval status is one of pending, approved, rejected"""
        return approval_status in ["pending", "approved", "rejected"]

    @classmethod
    def validate_execution_status(cls, execution_status: str) -> bool:
        """Validate that execution status is one of pending, in_progress, completed, failed"""
        return execution_status in ["pending", "in_progress", "completed", "failed"]