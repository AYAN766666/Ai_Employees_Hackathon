"""
Agent entity model following the specification from data-model.md
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
import uuid


class Agent(BaseModel):
    """
    Specialized component that performs specific function in the multi-agent architecture
    """
    agent_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str = Field(..., description="Name of the agent (classifier, planner, risk_analyzer, execution, briefing)")
    function: str = Field(..., description="Primary function of the agent")
    status: str = Field(default="active", description="Current status (active, inactive, error)")
    last_executed: Optional[datetime] = Field(default=None, description="Timestamp of last execution")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

    def execute(self):
        """Update the last executed timestamp"""
        self.last_executed = datetime.now()

    @classmethod
    def validate_name(cls, name: str) -> bool:
        """Validate that name is one of classifier, planner, risk_analyzer, execution, briefing"""
        return name in ["classifier", "planner", "risk_analyzer", "execution", "briefing"]

    @classmethod
    def validate_status(cls, status: str) -> bool:
        """Validate that status is one of active, inactive, error"""
        return status in ["active", "inactive", "error"]