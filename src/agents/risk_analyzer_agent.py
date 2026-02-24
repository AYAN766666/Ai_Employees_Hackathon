"""
Risk Analyzer Agent
Responsible for assessing risk level and determining approval requirements based on constitution
"""
from typing import Dict, Any, Tuple
from datetime import datetime

from src.models.task import Task
from src.models.agent import Agent
from src.core.constitution_enforcer import ConstitutionEnforcer, RiskLevel
from src.core.logger import Logger
from src.utils.helpers import is_financial_task, is_external_communication, calculate_risk_level
from src.config.settings import settings
from src.core.ai_service import ai_service


class RiskAnalyzerAgent:
    """
    Agent responsible for assessing risk level and determining approval requirements
    """
    def __init__(self, logger: Logger = None, constitution_enforcer: ConstitutionEnforcer = None):
        self.agent = Agent(
            name="risk_analyzer",
            function="Risk assessment and approval determination"
        )
        self.logger = logger or Logger()
        self.constitution_enforcer = constitution_enforcer or ConstitutionEnforcer()
        self.settings = settings

    def analyze_risk(self, task: Task) -> Tuple[str, bool, str]:
        """
        Analyze risk level and determine if approval is required
        Returns: (risk_level, approval_required, reason)
        """
        try:
            # Update agent execution time
            self.agent.execute()

            # Try to use AI for risk analysis first
            risk_result = ai_service.analyze_risk_with_ai(
                task.content,
                task.priority,
                task.category
            )

            # Use AI analysis if successful, otherwise fall back to rule-based
            if risk_result and 'risk_level' in risk_result and 'approval_required' in risk_result:
                risk_level = risk_result['risk_level']
                approval_required = risk_result['approval_required']
                reason = risk_result['recommendation']

                # Log AI risk analysis
                self.logger.log_action(
                    task_id=task.task_id,
                    agent_name=self.agent.name,
                    priority=task.priority,
                    risk_level=risk_level,
                    action_taken=f"AI risk assessment completed: {risk_level} risk, approval {'required' if approval_required else 'not required'}",
                    approval_status="required" if approval_required else "not_required",
                    execution_status=task.execution_status
                )
            else:
                # Fallback to rule-based analysis
                # Calculate risk level based on priority, category, and content
                risk_level = calculate_risk_level(task.priority, task.category, task.content)

                # Determine if approval is required based on constitution rules
                approval_required = self.constitution_enforcer.enforce_approval_requirement(task)

                # Generate reason for the decision
                reason = self._generate_risk_reason(task, risk_level, approval_required)

                # Log the risk analysis
                self.logger.log_action(
                    task_id=task.task_id,
                    agent_name=self.agent.name,
                    priority=task.priority,
                    risk_level=risk_level,
                    action_taken=f"Rule-based risk assessment completed: {risk_level} risk, approval {'required' if approval_required else 'not required'}",
                    approval_status="required" if approval_required else "not_required",
                    execution_status=task.execution_status
                )

            # Update task with risk information
            task.risk_level = risk_level
            task.approval_status = "required" if approval_required else "not_required"
            task.updated_at = datetime.now()

            return risk_level, approval_required, reason
        except Exception as e:
            self.logger.log_action(
                task_id=task.task_id,
                agent_name=self.agent.name,
                priority="P1",
                risk_level="high",
                action_taken=f"Error during risk analysis: {str(e)}",
                approval_status=task.approval_status,
                execution_status="failed",
                error_code="RISK_ANALYSIS_ERROR"
            )
            # Return default values in case of error
            return "medium", True, f"Error during analysis, defaulting to approval required: {str(e)}"

    def _generate_risk_reason(self, task: Task, risk_level: str, approval_required: bool) -> str:
        """
        Generate a reason for the risk assessment and approval decision
        """
        reasons = []

        # Add priority-based reason
        if task.priority == "P1":
            reasons.append("Critical priority task")
        elif task.priority == "P2":
            reasons.append("High priority task")

        # Add category-based reason
        if task.category == "financial":
            reasons.append("Financial category task")
        elif task.category == "communication":
            reasons.append("Communication category task")

        # Add content-based reasons
        if is_financial_task(task.content):
            reasons.append("Contains financial references")

        if is_external_communication(task.content):
            reasons.append("Involves external communication")

        # Add approval-specific reasons
        if approval_required:
            reasons.append("Approval required per constitution rules")

        if risk_level == "high":
            reasons.append("High risk assessment")
        elif risk_level == "medium":
            reasons.append("Medium risk assessment")

        return "; ".join(reasons) if reasons else "Default risk assessment based on content analysis"

    def get_risk_assessment(self, task: Task) -> Dict[str, Any]:
        """
        Get detailed risk assessment information for a task
        """
        risk_level, approval_required, reason = self.analyze_risk(task)

        return {
            "task_id": task.task_id,
            "risk_level": risk_level,
            "approval_required": approval_required,
            "reason": reason,
            "priority": task.priority,
            "category": task.category,
            "content_preview": task.content[:100] + "..." if len(task.content) > 100 else task.content
        }

    def quick_risk_check(self, content: str, priority: str = "P3", category: str = "admin") -> Dict[str, Any]:
        """
        Perform a quick risk check without creating a full task object
        """
        # Create a temporary task with provided parameters
        temp_task = Task(
            content=content,
            priority=priority,
            category=category,
            risk_level="low",  # Will be overwritten
            task_id="temp"
        )

        risk_level, approval_required, reason = self.analyze_risk(temp_task)

        return {
            "risk_level": risk_level,
            "approval_required": approval_required,
            "reason": reason,
            "content": content
        }

    def get_agent_info(self) -> Agent:
        """
        Get information about this agent
        """
        return self.agent