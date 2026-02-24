"""
Planner Agent
Responsible for creating step-by-step execution plans for tasks
"""
from typing import Dict, Any, List
from datetime import datetime

from src.models.task import Task
from src.models.agent import Agent
from src.core.logger import Logger
from src.utils.helpers import sanitize_input, word_count
from src.config.settings import settings
from src.core.ai_service import ai_service


class PlannerAgent:
    """
    Agent responsible for creating step-by-step execution plans for tasks
    """
    def __init__(self, logger: Logger = None):
        self.agent = Agent(
            name="planner",
            function="Task planning and execution step creation"
        )
        self.logger = logger or Logger()
        self.settings = settings

    def create_plan(self, task: Task) -> Dict[str, Any]:
        """
        Create a step-by-step execution plan for a task
        """
        try:
            # Update agent execution time
            self.agent.execute()

            # Try to use AI for planning first
            plan_result = ai_service.create_plan_with_ai(task.content, task.category)

            # Use AI plan if successful, otherwise fall back to rule-based
            if plan_result and 'steps' in plan_result:
                plan_steps = plan_result['steps']
                success_criteria = plan_result.get('success_criteria', ["Task processed"])

                # Log AI plan creation
                self.logger.log_action(
                    task_id=task.task_id,
                    agent_name=self.agent.name,
                    priority=task.priority,
                    risk_level=task.risk_level,
                    action_taken=f"AI created execution plan with {len(plan_steps)} steps",
                    approval_status=task.approval_status,
                    execution_status=task.execution_status
                )
            else:
                # Fallback to rule-based planning
                # Generate a plan based on the task content and category
                plan_steps = self._generate_plan_steps(task)
                success_criteria = self._define_success_criteria(task)

                # Log the plan creation
                self.logger.log_action(
                    task_id=task.task_id,
                    agent_name=self.agent.name,
                    priority=task.priority,
                    risk_level=task.risk_level,
                    action_taken=f"Rule-based created execution plan with {len(plan_steps)} steps",
                    approval_status=task.approval_status,
                    execution_status=task.execution_status
                )

            # Create plan object
            plan = {
                "task_id": task.task_id,
                "created_at": datetime.now(),
                "steps": plan_steps,
                "estimated_duration_minutes": self._estimate_duration(plan_steps),
                "required_resources": self._identify_resources(task),
                "success_criteria": success_criteria
            }

            # Update task with plan
            task.plan = plan
            task.updated_at = datetime.now()

            return plan
        except Exception as e:
            self.logger.log_action(
                task_id=task.task_id,
                agent_name=self.agent.name,
                priority="P1",
                risk_level="high",
                action_taken=f"Error during plan creation: {str(e)}",
                approval_status=task.approval_status,
                execution_status="failed",
                error_code="PLAN_CREATION_ERROR"
            )
            # Return a minimal plan in case of error
            return {
                "task_id": task.task_id,
                "created_at": datetime.now(),
                "steps": [f"Step 1: Process task content - {task.content[:50]}..."],
                "estimated_duration_minutes": 10,
                "required_resources": [],
                "success_criteria": ["Task processed"]
            }

    def _generate_plan_steps(self, task: Task) -> List[str]:
        """
        Generate plan steps based on task content and category
        """
        content = sanitize_input(task.content)
        category = task.category.lower()
        priority = task.priority

        # Create a plan based on task category and content
        if category == "financial":
            return self._generate_financial_plan(content)
        elif category == "communication":
            return self._generate_communication_plan(content)
        elif category == "admin":
            return self._generate_admin_plan(content)
        else:  # operational or default
            return self._generate_operational_plan(content)

    def _generate_financial_plan(self, content: str) -> List[str]:
        """
        Generate a plan for financial tasks
        """
        plan = [
            "Step 1: Review financial request details",
            "Step 2: Verify budget availability",
            "Step 3: Check for required approvals",
            f"Step 4: Process {content[:50]}{'...' if len(content) > 50 else ''}"
        ]

        # Add extra steps if it's a high priority financial task
        if "urgent" in content.lower() or "asap" in content.lower():
            plan.insert(2, "Step 2.5: Expedite approval process")

        plan.append("Step 5: Document transaction and update records")

        return plan

    def _generate_communication_plan(self, content: str) -> List[str]:
        """
        Generate a plan for communication tasks
        """
        plan = [
            "Step 1: Identify recipient(s) and communication channel",
            "Step 2: Draft communication with appropriate tone",
            f"Step 3: Review content: {content[:30]}{'...' if len(content) > 30 else ''}",
            "Step 4: Verify contact information",
            "Step 5: Send communication",
            "Step 6: Log communication for tracking"
        ]

        # Add extra steps if external communication
        if "external" in content.lower() or "client" in content.lower():
            plan.insert(1, "Step 1.5: Ensure compliance with external communication protocols")

        return plan

    def _generate_admin_plan(self, content: str) -> List[str]:
        """
        Generate a plan for administrative tasks
        """
        plan = [
            "Step 1: Review task requirements",
            f"Step 2: Organize work based on: {content[:30]}{'...' if len(content) > 30 else ''}",
            "Step 3: Execute administrative task",
            "Step 4: Update relevant records or files",
            "Step 5: Confirm completion"
        ]

        return plan

    def _generate_operational_plan(self, content: str) -> List[str]:
        """
        Generate a plan for operational tasks
        """
        plan = [
            "Step 1: Analyze operational requirements",
            f"Step 2: Plan execution for: {content[:30]}{'...' if len(content) > 30 else ''}",
            "Step 3: Execute operational task",
            "Step 4: Monitor and adjust as needed",
            "Step 5: Document results and outcomes"
        ]

        return plan

    def _estimate_duration(self, plan_steps: List[str]) -> int:
        """
        Estimate duration based on number of steps and complexity
        """
        base_minutes = len(plan_steps) * 5  # 5 minutes per step on average

        # Adjust based on priority
        # P1 tasks might be expedited, P4 might take longer
        complexity_factor = 1.0
        # In a full implementation, we'd have access to priority here
        # For now, using a default

        return int(base_minutes * complexity_factor)

    def _identify_resources(self, task: Task) -> List[str]:
        """
        Identify resources needed for the task
        """
        resources = []

        if task.category == "financial":
            resources.extend(["financial records", "approval system"])
        elif task.category == "communication":
            resources.extend(["communication platform", "contact database"])
        elif task.category == "admin":
            resources.extend(["organizational tools", "file system"])
        elif task.category == "operational":
            resources.extend(["operational tools", "monitoring system"])

        # Add general resources
        resources.extend(["AI employee system", "logging system"])

        return resources

    def _define_success_criteria(self, task: Task) -> List[str]:
        """
        Define success criteria based on the task
        """
        criteria = [f"Task '{task.content[:30]}...' completed as per requirements"]

        if task.category == "financial":
            criteria.append("Financial transaction recorded accurately")
        elif task.category == "communication":
            criteria.append("Communication sent/delivered successfully")
        elif task.category == "admin":
            criteria.append("Administrative organization completed")
        elif task.category == "operational":
            criteria.append("Operational objectives met")

        criteria.append("All steps in plan executed successfully")
        criteria.append("Task logged in system")

        return criteria

    def update_task_with_plan(self, task: Task) -> Task:
        """
        Update a task object with a generated plan
        """
        plan = self.create_plan(task)
        task.plan = plan
        return task

    def get_agent_info(self) -> Agent:
        """
        Get information about this agent
        """
        return self.agent