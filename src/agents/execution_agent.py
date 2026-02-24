"""
Execution Agent
Responsible for simulating task execution based on plans
"""
from typing import Dict, Any, List
from datetime import datetime
import time
import yaml

from src.models.task import Task
from src.models.agent import Agent
from src.core.logger import Logger
from src.core.constitution_enforcer import ConstitutionEnforcer
from src.utils.helpers import sanitize_input
from src.config.settings import settings
from src.core.ai_service import ai_service


class ExecutionAgent:
    """
    Agent responsible for executing tasks according to their plans
    """
    def __init__(self, logger: Logger = None, constitution_enforcer: ConstitutionEnforcer = None):
        self.agent = Agent(
            name="execution",
            function="Task execution and simulation"
        )
        self.logger = logger or Logger()
        self.constitution_enforcer = constitution_enforcer or ConstitutionEnforcer()
        self.settings = settings

    def execute_task(self, task: Task) -> Dict[str, Any]:
        """
        Execute a task according to its plan
        """
        try:
            # Update agent execution time
            self.agent.execute()

            # Try to use AI for execution first for more intelligent task handling
            execution_result = ai_service.execute_task_with_ai(task.content, task.plan)

            # Check if AI service provided a valid result
            if execution_result and 'execution_result' in execution_result:
                # AI execution completed, log and return result
                status = execution_result.get('status', 'completed')

                # Log the AI execution
                self.logger.log_action(
                    task_id=task.task_id,
                    agent_name=self.agent.name,
                    priority=task.priority,
                    risk_level=task.risk_level,
                    action_taken=f"AI task execution completed with status: {status}",
                    approval_status=task.approval_status,
                    execution_status=status
                )

                # Create the result in the expected format
                result = {
                    "task_id": task.task_id,
                    "status": status,
                    "message": f"AI executed task: {task.content[:50]}{'...' if len(task.content) > 50 else ''}",
                    "executed_steps": [
                        {
                            "step_number": 1,
                            "step_description": f"AI execution of: {task.content[:100]}{'...' if len(task.content) > 100 else ''}",
                            "status": status,
                            "message": execution_result.get('execution_result', 'Task executed by AI')
                        }
                    ],
                    "start_time": datetime.now(),
                    "end_time": datetime.now(),
                    "duration": 0  # For now, we're not tracking detailed duration with AI
                }
            else:
                # Fallback to rule-based execution
                # Check if task has a plan
                if not task.plan:
                    # If no plan exists, create one using planner agent logic
                    # For this implementation, we'll create a simple execution
                    execution_result = self._execute_without_plan(task)
                else:
                    execution_result = self._execute_with_plan(task)

                # Log the execution
                self.logger.log_action(
                    task_id=task.task_id,
                    agent_name=self.agent.name,
                    priority=task.priority,
                    risk_level=task.risk_level,
                    action_taken=f"Rule-based task execution completed with status: {execution_result['status']}",
                    approval_status=task.approval_status,
                    execution_status=execution_result['status']
                )

            # Update task execution status
            task.execution_status = execution_result['status']
            task.updated_at = datetime.now()

            return execution_result
        except Exception as e:
            self.logger.log_action(
                task_id=task.task_id,
                agent_name=self.agent.name,
                priority="P1",
                risk_level="high",
                action_taken=f"Error during task execution: {str(e)}",
                approval_status=task.approval_status,
                execution_status="failed",
                error_code="EXECUTION_ERROR"
            )
            # Return failed execution result
            return {
                "task_id": task.task_id,
                "status": "failed",
                "message": f"Execution failed: {str(e)}",
                "executed_steps": [],
                "start_time": datetime.now(),
                "end_time": datetime.now(),
                "duration": 0
            }

    def _execute_with_plan(self, task: Task) -> Dict[str, Any]:
        """
        Execute a task using its plan
        """
        # First, check if this is a special task type that should be handled differently
        # by looking for action types in the task content
        action_type = self._determine_task_action_type(task)

        if action_type == "send_email":
            return self._execute_email_task(task)
        elif action_type == "send_whatsapp":
            return self._execute_whatsapp_task(task)
        elif action_type == "linkedin_post":
            return self._execute_linkedin_task(task)
        elif action_type == "facebook_post":
            return self._execute_facebook_task(task)

        # Execute each step in the plan for regular tasks
        start_time = datetime.now()
        executed_steps = []

        # Execute each step in the plan
        for i, step in enumerate(task.plan['steps']):
            try:
                # Log step execution
                step_result = self._execute_step(task, step, i + 1)
                executed_steps.append(step_result)

                # Add a small delay to simulate processing time
                time.sleep(0.1)
            except Exception as e:
                # Log error and continue with next step
                step_result = {
                    "step_number": i + 1,
                    "step_description": step,
                    "status": "failed",
                    "message": f"Step failed: {str(e)}"
                }
                executed_steps.append(step_result)

        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()

        # Determine overall status
        overall_status = "completed" if all(step['status'] == 'completed' for step in executed_steps) else "partial"

        result = {
            "task_id": task.task_id,
            "status": overall_status,
            "message": f"Plan executed with {len(executed_steps)} steps",
            "executed_steps": executed_steps,
            "start_time": start_time,
            "end_time": end_time,
            "duration": duration
        }

        return result

    def _determine_task_action_type(self, task: Task) -> str:
        """
        Determine the action type of a task by parsing its content for YAML frontmatter
        """
        content = task.content

        # Look for YAML frontmatter that might indicate the action type
        if content.strip().startswith("---"):
            try:
                # Split the content at the end of YAML frontmatter
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    yaml_content = parts[1]
                    yaml_data = yaml.safe_load(yaml_content)
                    if yaml_data and isinstance(yaml_data, dict):
                        action = yaml_data.get("action", "")
                        if action:
                            return action
            except:
                # If YAML parsing fails, continue with regular processing
                pass

        # Also check if it's a WhatsApp-related task
        content_lower = content.lower()
        if "whatsapp" in content_lower or task.category == "whatsapp_message":
            return "send_whatsapp"

        if "email" in content_lower and ("to:" in content_lower or "@" in content_lower):
            return "send_email"

        # Default to regular task execution
        return "regular"

    def _execute_email_task(self, task: Task) -> Dict[str, Any]:
        """
        Execute an email task using EmailMCP to actually send emails
        """
        start_time = datetime.now()

        try:
            # Import EmailMCP here to avoid circular imports
            from src.core.email_mcp import EmailMCP
            from src.core.file_manager import FileManager
            
            # Initialize EmailMCP
            file_manager = FileManager()
            email_mcp = EmailMCP(self.logger, file_manager)
            
            # Check if EmailMCP is enabled
            if not email_mcp.enabled:
                raise Exception("EmailMCP is not enabled - check Gmail credentials in .env")
            
            # Extract email parameters
            email_params = self._extract_email_params_from_task_content(task.content)
            
            if not email_params.get("to"):
                raise Exception("No recipient email address found in task")
            
            # Actually send the email using EmailMCP
            result = email_mcp._send_email_direct(
                to=email_params["to"],
                subject=email_params.get("subject", "No Subject"),
                body=email_params.get("body", task.content),
                attachment_path=email_params.get("attachment")
            )
            
            # Check result
            if result.get("status") == "error":
                raise Exception(result.get("message", "Unknown email error"))
            
            # Log the action
            self.logger.log_action(
                task_id=task.task_id,
                agent_name=self.agent.name,
                priority=task.priority,
                risk_level=task.risk_level,
                action_taken=f"Email sent to {email_params['to']}",
                approval_status=task.approval_status,
                execution_status="completed"
            )

            step_result = {
                "step_number": 1,
                "step_description": f"Send email to {email_params['to']}",
                "status": "completed",
                "message": result.get("message", "Email sent successfully")
            }

            return {
                "task_id": task.task_id,
                "status": "completed",
                "message": f"Email sent to {email_params['to']}",
                "executed_steps": [step_result],
                "start_time": start_time,
                "end_time": datetime.now(),
                "duration": (datetime.now() - start_time).total_seconds()
            }
        except Exception as e:
            step_result = {
                "step_number": 1,
                "step_description": f"Send email (FAILED)",
                "status": "failed",
                "message": f"Email sending failed: {str(e)}"
            }

            self.logger.log_action(
                task_id=task.task_id,
                agent_name=self.agent.name,
                priority="P1",
                risk_level="high",
                action_taken=f"Email sending failed: {str(e)}",
                approval_status=task.approval_status,
                execution_status="failed",
                error_code="EMAIL_EXECUTION_ERROR"
            )

            return {
                "task_id": task.task_id,
                "status": "failed",
                "message": f"Email sending failed: {str(e)}",
                "executed_steps": [step_result],
                "start_time": start_time,
                "end_time": datetime.now(),
                "duration": (datetime.now() - start_time).total_seconds()
            }

    def _execute_whatsapp_task(self, task: Task) -> Dict[str, Any]:
        """
        Execute a WhatsApp task using WhatsAppMCP to actually send messages
        """
        start_time = datetime.now()

        try:
            # Import WhatsAppMCP here to avoid circular imports
            from src.core.whatsapp_mcp import WhatsAppMCP
            from src.core.file_manager import FileManager
            
            # Initialize WhatsAppMCP
            file_manager = FileManager()
            whatsapp_mcp = WhatsAppMCP(self.logger, file_manager)
            
            # Check if WhatsAppMCP is enabled
            if not whatsapp_mcp.enabled:
                raise Exception("WhatsAppMCP is not enabled - Playwright not available")
            
            # Extract WhatsApp parameters
            whatsapp_params = self._extract_whatsapp_params_from_task_content(task.content)
            
            if not whatsapp_params.get("to"):
                raise Exception("No recipient phone number found in task")
            
            # Actually send WhatsApp message using WhatsAppMCP
            result = whatsapp_mcp.send_whatsapp_message(
                number=whatsapp_params["to"],
                message=whatsapp_params.get("body", task.content)
            )
            
            # Check result
            if result.get("status") == "error":
                raise Exception(result.get("message", "Unknown WhatsApp error"))
            
            # Log the action
            self.logger.log_action(
                task_id=task.task_id,
                agent_name=self.agent.name,
                priority=task.priority,
                risk_level=task.risk_level,
                action_taken=f"WhatsApp message sent to {whatsapp_params['to']}",
                approval_status=task.approval_status,
                execution_status="completed"
            )

            step_result = {
                "step_number": 1,
                "step_description": f"Send WhatsApp message to {whatsapp_params['to']}",
                "status": "completed",
                "message": result.get("message", "WhatsApp message sent successfully")
            }

            return {
                "task_id": task.task_id,
                "status": "completed",
                "message": f"WhatsApp message sent to {whatsapp_params['to']}",
                "executed_steps": [step_result],
                "start_time": start_time,
                "end_time": datetime.now(),
                "duration": (datetime.now() - start_time).total_seconds()
            }
        except Exception as e:
            step_result = {
                "step_number": 1,
                "step_description": f"Send WhatsApp message (FAILED)",
                "status": "failed",
                "message": f"WhatsApp sending failed: {str(e)}"
            }

            self.logger.log_action(
                task_id=task.task_id,
                agent_name=self.agent.name,
                priority="P1",
                risk_level="high",
                action_taken=f"WhatsApp sending failed: {str(e)}",
                approval_status=task.approval_status,
                execution_status="failed",
                error_code="WHATSAPP_EXECUTION_ERROR"
            )

            return {
                "task_id": task.task_id,
                "status": "failed",
                "message": f"WhatsApp sending failed: {str(e)}",
                "executed_steps": [step_result],
                "start_time": start_time,
                "end_time": datetime.now(),
                "duration": (datetime.now() - start_time).total_seconds()
            }

    def _execute_linkedin_task(self, task: Task) -> Dict[str, Any]:
        """
        Execute a LinkedIn post task using LinkedInMCP
        """
        start_time = datetime.now()

        try:
            # Import LinkedInMCP here to avoid circular imports
            from src.core.linkedin_mcp import LinkedInMCP
            from src.core.file_manager import FileManager
            
            # Initialize LinkedInMCP
            file_manager = FileManager()
            linkedin_mcp = LinkedInMCP(self.logger, file_manager)
            
            # Check if LinkedInMCP is enabled
            if not linkedin_mcp.enabled:
                raise Exception("LinkedInMCP is not enabled - Playwright not available")
            
            # Extract LinkedIn parameters
            linkedin_params = self._extract_linkedin_params_from_task_content(task.content)
            
            # Actually post to LinkedIn using LinkedInMCP
            result = linkedin_mcp.post_to_linkedin(
                text=linkedin_params.get("body", task.content),
                visibility=linkedin_params.get("visibility", "PUBLIC")
            )
            
            # Check result
            if result.get("status") == "error":
                raise Exception(result.get("message", "Unknown LinkedIn error"))
            
            # Log the action
            self.logger.log_action(
                task_id=task.task_id,
                agent_name=self.agent.name,
                priority=task.priority,
                risk_level=task.risk_level,
                action_taken=f"LinkedIn post created: {linkedin_params.get('body', '')[:50]}...",
                approval_status=task.approval_status,
                execution_status=result.get("status", "completed")
            )

            step_result = {
                "step_number": 1,
                "step_description": "Post to LinkedIn",
                "status": "completed" if result.get("status") == "success" else "partial",
                "message": result.get("message", "LinkedIn post created successfully")
            }

            return {
                "task_id": task.task_id,
                "status": "completed" if result.get("status") == "success" else "partial",
                "message": f"LinkedIn post created",
                "executed_steps": [step_result],
                "start_time": start_time,
                "end_time": datetime.now(),
                "duration": (datetime.now() - start_time).total_seconds()
            }
        except Exception as e:
            step_result = {
                "step_number": 1,
                "step_description": "Post to LinkedIn (FAILED)",
                "status": "failed",
                "message": f"LinkedIn posting failed: {str(e)}"
            }

            self.logger.log_action(
                task_id=task.task_id,
                agent_name=self.agent.name,
                priority="P1",
                risk_level="high",
                action_taken=f"LinkedIn posting failed: {str(e)}",
                approval_status=task.approval_status,
                execution_status="failed",
                error_code="LINKEDIN_EXECUTION_ERROR"
            )

            return {
                "task_id": task.task_id,
                "status": "failed",
                "message": f"LinkedIn posting failed: {str(e)}",
                "executed_steps": [step_result],
                "start_time": start_time,
                "end_time": datetime.now(),
                "duration": (datetime.now() - start_time).total_seconds()
            }

    def _execute_facebook_task(self, task: Task) -> Dict[str, Any]:
        """
        Execute a Facebook post task using FacebookMCP
        """
        start_time = datetime.now()

        try:
            # Import FacebookMCP here to avoid circular imports
            from src.core.facebook_mcp import FacebookMCP
            from src.core.file_manager import FileManager
            
            # Initialize FacebookMCP
            file_manager = FileManager()
            facebook_mcp = FacebookMCP(self.logger, file_manager)
            
            # Check if FacebookMCP is enabled
            if not facebook_mcp.enabled:
                raise Exception("FacebookMCP is not enabled - Playwright not available")
            
            # Extract Facebook parameters
            facebook_params = self._extract_facebook_params_from_task_content(task.content)
            
            # Actually post to Facebook using FacebookMCP
            result = facebook_mcp.post_to_facebook(
                text=facebook_params.get("body", task.content)
            )
            
            # Check result
            if result.get("status") == "error":
                raise Exception(result.get("message", "Unknown Facebook error"))
            
            # Log the action
            self.logger.log_action(
                task_id=task.task_id,
                agent_name=self.agent.name,
                priority=task.priority,
                risk_level=task.risk_level,
                action_taken=f"Facebook post created: {facebook_params.get('body', '')[:50]}...",
                approval_status=task.approval_status,
                execution_status=result.get("status", "completed")
            )

            step_result = {
                "step_number": 1,
                "step_description": "Post to Facebook",
                "status": "completed" if result.get("status") == "success" else "partial",
                "message": result.get("message", "Facebook post created successfully")
            }

            return {
                "task_id": task.task_id,
                "status": "completed" if result.get("status") == "success" else "partial",
                "message": f"Facebook post created",
                "executed_steps": [step_result],
                "start_time": start_time,
                "end_time": datetime.now(),
                "duration": (datetime.now() - start_time).total_seconds()
            }
        except Exception as e:
            step_result = {
                "step_number": 1,
                "step_description": "Post to Facebook (FAILED)",
                "status": "failed",
                "message": f"Facebook posting failed: {str(e)}"
            }

            self.logger.log_action(
                task_id=task.task_id,
                agent_name=self.agent.name,
                priority="P1",
                risk_level="high",
                action_taken=f"Facebook posting failed: {str(e)}",
                approval_status=task.approval_status,
                execution_status="failed",
                error_code="FACEBOOK_EXECUTION_ERROR"
            )

            return {
                "task_id": task.task_id,
                "status": "failed",
                "message": f"Facebook posting failed: {str(e)}",
                "executed_steps": [step_result],
                "start_time": start_time,
                "end_time": datetime.now(),
                "duration": (datetime.now() - start_time).total_seconds()
            }

    def _extract_email_params_from_task_content(self, content: str) -> Dict[str, Any]:
        """
        Extract email parameters from task content that contains YAML frontmatter
        """
        email_params = {
            "to": "",
            "subject": "",
            "body": content,
            "attachment": None
        }

        # Look for YAML frontmatter
        if content.strip().startswith("---"):
            try:
                # Split the content at the end of YAML frontmatter
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    yaml_content = parts[1]
                    yaml_data = yaml.safe_load(yaml_content)
                    if yaml_data and isinstance(yaml_data, dict):
                        email_params["to"] = yaml_data.get("to", "")
                        email_params["subject"] = yaml_data.get("subject", "")

            except:
                # If YAML parsing fails, we'll try to extract from the content directly
                pass

        # If we still don't have a subject, try to extract from content
        if not email_params["subject"] and "Subject:" in content:
            import re
            subject_match = re.search(r'Subject:\s*(.+?)(?:\n|$)', content)
            if subject_match:
                email_params["subject"] = subject_match.group(1).strip()

        # If we still don't have a recipient, try to extract from content
        if not email_params["to"]:
            import re
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            matches = re.findall(email_pattern, content)
            if matches:
                email_params["to"] = matches[0]

        return email_params

    def _extract_whatsapp_params_from_task_content(self, content: str) -> Dict[str, Any]:
        """
        Extract WhatsApp parameters from task content that contains YAML frontmatter
        """
        whatsapp_params = {
            "to": "",
            "body": content,
            "type": "text"
        }

        # Look for YAML frontmatter
        if content.strip().startswith("---"):
            try:
                # Split the content at the end of YAML frontmatter
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    yaml_content = parts[1]
                    yaml_data = yaml.safe_load(yaml_content)
                    if yaml_data and isinstance(yaml_data, dict):
                        whatsapp_params["to"] = yaml_data.get("to", "")
                        whatsapp_params["type"] = yaml_data.get("type", "text")

                        # The actual WhatsApp message body would be in the content after the YAML frontmatter
                        whatsapp_params["body"] = parts[2].strip() if len(parts) > 2 else content

            except:
                # If YAML parsing fails, we'll try to extract from the content directly
                pass

        # If we still don't have a recipient, try to extract from content
        import re
        phone_pattern = r'(?:\+?\d{1,4}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'  # Pattern for phone numbers
        phone_nums = re.findall(phone_pattern, content)
        if phone_nums:
            whatsapp_params["to"] = phone_nums[0].strip()

        return whatsapp_params

    def _execute_without_plan(self, task: Task) -> Dict[str, Any]:
        """
        Execute a task without a predefined plan
        """
        start_time = datetime.now()

        # Create a simple execution based on task content
        simple_execution = {
            "task_id": task.task_id,
            "status": "completed",
            "message": f"Executed task: {task.content[:50]}{'...' if len(task.content) > 50 else ''}",
            "executed_steps": [
                {
                    "step_number": 1,
                    "step_description": f"Process task: {task.content[:100]}{'...' if len(task.content) > 100 else ''}",
                    "status": "completed",
                    "message": "Task processed successfully"
                }
            ],
            "start_time": start_time,
            "end_time": datetime.now(),
            "duration": (datetime.now() - start_time).total_seconds()
        }

        return simple_execution

    def _execute_step(self, task: Task, step_description: str, step_number: int) -> Dict[str, Any]:
        """
        Execute a single step in the plan
        """
        start_time = datetime.now()

        # Sanitize the step description
        safe_step = sanitize_input(step_description)

        # Depending on the step description, perform the appropriate action
        # In this simulation, we'll just mark steps as completed
        result = {
            "step_number": step_number,
            "step_description": safe_step,
            "status": "completed",
            "message": f"Step {step_number} completed successfully",
            "start_time": start_time,
            "end_time": datetime.now(),
            "duration": (datetime.now() - start_time).total_seconds()
        }

        # Log the step execution
        self.logger.log_action(
            task_id=task.task_id,
            agent_name=self.agent.name,
            priority=task.priority,
            risk_level=task.risk_level,
            action_taken=f"Executed step {step_number}: {safe_step[:30]}{'...' if len(safe_step) > 30 else ''}",
            approval_status=task.approval_status,
            execution_status="in_progress"
        )

        return result

    def simulate_external_action(self, task: Task, action_type: str = "email") -> Dict[str, Any]:
        """
        Simulate external actions like sending emails, making payments, etc.
        """
        if action_type == "email":
            return {
                "action": "email_sent",
                "task_id": task.task_id,
                "status": "completed",
                "details": f"Simulated sending email about: {task.content[:50]}{'...' if len(task.content) > 50 else ''}",
                "timestamp": datetime.now()
            }
        elif action_type == "payment":
            return {
                "action": "payment_processed",
                "task_id": task.task_id,
                "status": "completed",
                "details": f"Simulated processing payment for: {task.content[:50]}{'...' if len(task.content) > 50 else ''}",
                "timestamp": datetime.now()
            }
        elif action_type == "file":
            return {
                "action": "file_processed",
                "task_id": task.task_id,
                "status": "completed",
                "details": f"Simulated processing file for: {task.content[:50]}{'...' if len(task.content) > 50 else ''}",
                "timestamp": datetime.now()
            }
        else:
            return {
                "action": "action_completed",
                "task_id": task.task_id,
                "status": "completed",
                "details": f"Simulated completing action for: {task.content[:50]}{'...' if len(task.content) > 50 else ''}",
                "timestamp": datetime.now()
            }

    def check_approval_before_execution(self, task: Task) -> bool:
        """
        Check if task requires approval before execution according to constitution
        """
        return self.constitution_enforcer.enforce_approval_requirement(task)

    def get_agent_info(self) -> Agent:
        """
        Get information about this agent
        """
        return self.agent

    def execute_approved_task(self, task: Task) -> Dict[str, Any]:
        """
        Execute a task that has been approved
        """
        # Verify that the task is approved
        if task.approval_status != "approved":
            self.logger.log_action(
                task_id=task.task_id,
                agent_name=self.agent.name,
                priority="P1",
                risk_level="high",
                action_taken="Attempted to execute unapproved task",
                approval_status=task.approval_status,
                execution_status="failed",
                error_code="UNAPPROVED_EXECUTION_ATTEMPT"
            )
            return {
                "task_id": task.task_id,
                "status": "failed",
                "message": "Task not approved for execution",
                "executed_steps": [],
                "start_time": datetime.now(),
                "end_time": datetime.now(),
                "duration": 0
            }

        # Execute the approved task
        return self.execute_task(task)

    def _extract_linkedin_params_from_task_content(self, content: str) -> Dict[str, Any]:
        """
        Extract LinkedIn parameters from task content that contains YAML frontmatter
        """
        import yaml
        
        linkedin_params = {
            "body": content,
            "visibility": "PUBLIC"
        }

        # Look for YAML frontmatter
        if content.strip().startswith("---"):
            try:
                # Split the content at the end of YAML frontmatter
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    yaml_content = parts[1]
                    yaml_data = yaml.safe_load(yaml_content)
                    if yaml_data and isinstance(yaml_data, dict):
                        linkedin_params["visibility"] = yaml_data.get("visibility", "PUBLIC")

                        # The actual LinkedIn post body would be in the content after the YAML frontmatter
                        linkedin_params["body"] = parts[2].strip() if len(parts) > 2 else content

            except:
                # If YAML parsing fails, we'll try to extract from the content directly
                pass

        return linkedin_params

    def _extract_facebook_params_from_task_content(self, content: str) -> Dict[str, Any]:
        """
        Extract Facebook parameters from task content that contains YAML frontmatter
        """
        import yaml
        
        facebook_params = {
            "body": content,
            "link": None,
            "image_url": None
        }

        # Look for YAML frontmatter
        if content.strip().startswith("---"):
            try:
                # Split the content at the end of YAML frontmatter
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    yaml_content = parts[1]
                    yaml_data = yaml.safe_load(yaml_content)
                    if yaml_data and isinstance(yaml_data, dict):
                        facebook_params["link"] = yaml_data.get("link")
                        facebook_params["image_url"] = yaml_data.get("image_url")

                        # The actual Facebook post body would be in the content after the YAML frontmatter
                        facebook_params["body"] = parts[2].strip() if len(parts) > 2 else content

            except:
                # If YAML parsing fails, we'll try to extract from the content directly
                pass

        return facebook_params