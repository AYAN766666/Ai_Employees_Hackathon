"""
ExecutiveBriefing entity model following the specification from data-model.md
"""
from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
import uuid


class ExecutiveBriefing(BaseModel):
    """
    Report containing summary of system activities, tasks, and recommendations
    """
    briefing_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = Field(default_factory=datetime.now)
    period: str = Field(..., description="Time period covered (daily, weekly, monthly)")
    total_tasks: int = Field(..., description="Total number of tasks processed")
    completed_tasks: int = Field(..., description="Number of completed tasks")
    pending_tasks: int = Field(..., description="Number of pending tasks")
    risk_incidents: int = Field(..., description="Number of risk incidents detected")
    tasks_by_priority: Dict[str, int] = Field(..., description="Count of tasks by priority level")
    tasks_by_category: Dict[str, int] = Field(..., description="Count of tasks by category")
    recommendations: List[str] = Field(..., description="Strategic recommendations for improvement")
    kpi_metrics: Dict[str, Any] = Field(..., description="Key performance indicators")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

    @classmethod
    def validate_period(cls, period: str) -> bool:
        """Validate that period is one of daily, weekly, monthly"""
        return period in ["daily", "weekly", "monthly"]

    @classmethod
    def validate_counts(cls, total_tasks: int, completed_tasks: int, pending_tasks: int, risk_incidents: int) -> bool:
        """Validate that counts are non-negative"""
        return all(count >= 0 for count in [total_tasks, completed_tasks, pending_tasks, risk_incidents])