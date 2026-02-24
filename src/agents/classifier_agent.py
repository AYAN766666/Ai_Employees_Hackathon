"""
Task Classifier Agent
Responsible for classifying tasks by priority and category based on the constitution requirements
"""
from typing import Dict, Any, Optional
from datetime import datetime

from src.models.task import Task
from src.models.agent import Agent
from src.core.constitution_enforcer import ConstitutionEnforcer, PriorityLevel
from src.core.logger import Logger
from src.utils.helpers import extract_priority, extract_categories
from src.config.settings import settings
from src.core.ai_service import ai_service


class TaskClassifierAgent:
    """
    Agent responsible for classifying tasks by priority and category
    """
    def __init__(self, logger: Logger = None, constitution_enforcer: ConstitutionEnforcer = None):
        self.agent = Agent(
            name="classifier",
            function="Task classification and priority assignment"
        )
        self.logger = logger or Logger()
        self.constitution_enforcer = constitution_enforcer or ConstitutionEnforcer()
        self.settings = settings

    def classify_task(self, task: Task) -> Task:
        """
        Classify a task by priority and category
        """
        try:
            # Update agent execution time
            self.agent.execute()

            # Try to use AI for classification first
            classification_result = ai_service.classify_task_with_ai(task.content)

            # Use AI classification if successful, otherwise fall back to rule-based
            if classification_result and 'priority' in classification_result and 'category' in classification_result:
                task.priority = classification_result['priority']
                task.category = classification_result['category']

                # Log AI classification
                self.logger.log_action(
                    task_id=task.task_id,
                    agent_name=self.agent.name,
                    priority=task.priority,
                    risk_level=task.risk_level,
                    action_taken=f"AI classified task as {task.priority} priority, {task.category} category: {classification_result['reasoning']}",
                    approval_status=task.approval_status,
                    execution_status=task.execution_status
                )
            else:
                # Fallback to rule-based classification
                # Extract priority from content if available
                extracted_priority = extract_priority(task.content)
                if extracted_priority:
                    task.priority = extracted_priority
                else:
                    # Use constitution enforcer to assign default priority
                    task.priority = self._determine_priority(task)

                # Extract category from content
                categories = extract_categories(task.content)
                if categories:
                    task.category = categories[0]  # Take the first identified category
                else:
                    task.category = "admin"  # Default category

                # Log the classification
                self.logger.log_action(
                    task_id=task.task_id,
                    agent_name=self.agent.name,
                    priority=task.priority,
                    risk_level=task.risk_level,
                    action_taken=f"Rule-based classified task as {task.priority} priority, {task.category} category",
                    approval_status=task.approval_status,
                    execution_status=task.execution_status
                )

            # Validate classification against constitution requirements
            if not self.constitution_enforcer.enforce_task_classification(task):
                # If validation fails, set default values and log
                task.priority = "P3"
                task.category = "admin"
                self.logger.log_action(
                    task_id=task.task_id,
                    agent_name=self.agent.name,
                    priority="P1",
                    risk_level="high",
                    action_taken="Classification validation failed, set to default values",
                    approval_status=task.approval_status,
                    execution_status="failed",
                    error_code="CLASSIFICATION_VALIDATION_ERROR"
                )
                return task

            # Update task timestamp
            task.updated_at = datetime.now()

            return task
        except Exception as e:
            self.logger.log_action(
                task_id=task.task_id,
                agent_name=self.agent.name,
                priority="P1",
                risk_level="high",
                action_taken=f"Error during classification: {str(e)}",
                approval_status=task.approval_status,
                execution_status="failed",
                error_code="CLASSIFICATION_ERROR"
            )
            # Return task with default values in case of error
            task.priority = "P3"
            task.category = "admin"
            return task

    def _determine_priority(self, task: Task) -> str:
        """
        Determine priority based on content analysis and constitution rules
        """
        content_lower = task.content.lower()

        # Critical priorities (P1)
        if any(keyword in content_lower for keyword in [
            "urgent", "emergency", "immediately", "asap", "critical", "payment deadline",
            "legal risk", "client escalation", "bank anomaly", "crisis", "incident"
        ]):
            return "P1"

        # High priorities (P2)
        if any(keyword in content_lower for keyword in [
            "revenue-generating", "invoice", "lead response", "high importance",
            "within 24 hours", "important", "soon", "customer issue", "payment"
        ]):
            return "P2"

        # Normal priorities (P3)
        if any(keyword in content_lower for keyword in [
            "admin task", "file organization", "organize", "routine", "standard",
            "normal", "regular", "within 48 hours"
        ]):
            return "P3"

        # Default to P3 if no specific priority keywords found
        return "P3"

    def classify_content(self, content: str) -> Dict[str, Any]:
        """
        Classify content without creating a full task object
        Returns a dictionary with classification results
        """
        result = {
            "content": content,
            "priority": self._determine_priority(Task(content=content)),
            "category": extract_categories(content)[0] if extract_categories(content) else "admin",
            "reasoning": ""
        }

        # Add reasoning for classification
        if result["priority"] == "P1":
            result["reasoning"] = "Content contains critical priority indicators"
        elif result["priority"] == "P2":
            result["reasoning"] = "Content contains high priority indicators"
        elif result["priority"] == "P3":
            result["reasoning"] = "Content contains normal priority indicators or default"
        else:
            result["reasoning"] = "Default priority assignment"

        return result

    def get_agent_info(self) -> Agent:
        """
        Get information about this agent
        """
        return self.agent