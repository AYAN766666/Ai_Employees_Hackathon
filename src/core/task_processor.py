"""
Main task processing workflow that orchestrates all agents
"""
from typing import Dict, Any, Optional
from datetime import datetime
import os
import json
import yaml

from src.models.task import Task
from src.models.log_entry import LogEntry
from src.core.file_manager import FileManager
from src.core.logger import Logger
from src.core.constitution_enforcer import ConstitutionEnforcer
from src.core.email_mcp import EmailMCP
from src.core.linkedin_mcp import LinkedInMCP
from src.core.facebook_mcp import FacebookMCP
from src.core.odoo_integration import OdooIntegration
from src.core.whatsapp_monitor import WhatsAppMonitor
from src.agents.classifier_agent import TaskClassifierAgent
from src.agents.risk_analyzer_agent import RiskAnalyzerAgent
from src.agents.planner_agent import PlannerAgent
from src.agents.execution_agent import ExecutionAgent
from src.config.settings import settings


class TaskProcessor:
    """
    Main orchestrator that processes tasks through the multi-agent workflow
    """
    def __init__(self):
        self.file_manager = FileManager()
        self.logger = Logger(self.file_manager)
        self.constitution_enforcer = ConstitutionEnforcer(self.logger, self.file_manager)

        # Initialize agents
        self.classifier_agent = TaskClassifierAgent(self.logger, self.constitution_enforcer)
        self.risk_analyzer_agent = RiskAnalyzerAgent(self.logger, self.constitution_enforcer)
        self.planner_agent = PlannerAgent(self.logger)
        self.execution_agent = ExecutionAgent(self.logger, self.constitution_enforcer)

        # Initialize MCP modules
        self.email_mcp = EmailMCP(self.logger, self.file_manager)
        self.linkedin_mcp = LinkedInMCP(self.logger, self.file_manager)
        self.facebook_mcp = FacebookMCP(self.logger, self.file_manager)
        self.odoo_integration = OdooIntegration(self.logger, self.file_manager)
        self.whatsapp_monitor = WhatsAppMonitor(self.logger, self.file_manager)

    def process_new_task(self, content: str) -> Dict[str, Any]:
        """
        Process a new task through the complete workflow
        """
        # Create a new task
        task = Task(content=content)

        # Save to Needs_Action folder initially
        task_file_path = self.file_manager.create_task_file(task, "needs_action")

        # Process the task through the complete workflow
        result = self.process_task(task)

        return result

    def process_task(self, task: Task) -> Dict[str, Any]:
        """
        Process a task through the complete multi-agent workflow
        """
        try:
            # Step 1: Classification
            task = self.classifier_agent.classify_task(task)

            # Step 2: Risk Analysis
            risk_level, approval_required, risk_reason = self.risk_analyzer_agent.analyze_risk(task)

            # Step 3: Planning (if not already planned)
            if not task.plan:
                plan = self.planner_agent.create_plan(task)

            # Step 4: Move task to appropriate folder based on approval requirement
            if approval_required:
                # Move to Pending Approval folder
                if self.file_manager.move_task_file(task.task_id, "needs_action", "pending_approval"):
                    task.folder_path = "/Pending_Approval"
                    self.constitution_enforcer.enforce_task_flow(task)
                else:
                    self.logger.log_action(
                        task_id=task.task_id,
                        agent_name="task_processor",
                        priority="P1",
                        risk_level="high",
                        action_taken="Failed to move task to Pending Approval",
                        approval_status=task.approval_status,
                        execution_status="failed",
                        error_code="FOLDER_MOVE_ERROR"
                    )
                    return {"status": "error", "message": "Failed to move task to approval queue"}
            else:
                # Move to Approved folder for direct execution
                if self.file_manager.move_task_file(task.task_id, "needs_action", "approved"):
                    task.folder_path = "/Approved"
                    self.constitution_enforcer.enforce_task_flow(task)

                    # Execute the task
                    execution_result = self.execution_agent.execute_approved_task(task)

                    # Move to Done folder after execution
                    if self.file_manager.move_task_file(task.task_id, "approved", "done"):
                        task.folder_path = "/Done"
                        task.execution_status = execution_result.get("status", "completed")
                        self.constitution_enforcer.enforce_task_flow(task)
                    else:
                        self.logger.log_action(
                            task_id=task.task_id,
                            agent_name="task_processor",
                            priority="P1",
                            risk_level="high",
                            action_taken="Failed to move task to Done after execution",
                            approval_status=task.approval_status,
                            execution_status="failed",
                            error_code="FOLDER_MOVE_ERROR"
                        )
                else:
                    self.logger.log_action(
                        task_id=task.task_id,
                        agent_name="task_processor",
                        priority="P1",
                        risk_level="high",
                        action_taken="Failed to move task to Approved",
                        approval_status=task.approval_status,
                        execution_status="failed",
                        error_code="FOLDER_MOVE_ERROR"
                    )
                    return {"status": "error", "message": "Failed to move task to approved queue"}

            # Update task file with latest status
            if task.folder_path == "/Done":
                # Task is already moved to done, create updated file there
                self.file_manager.create_task_file(task, "done")
            elif task.folder_path == "/Pending_Approval":
                # Task is already moved to pending approval
                self.file_manager.create_task_file(task, "pending_approval")
            elif task.folder_path == "/Approved":
                # Task is already moved to approved
                self.file_manager.create_task_file(task, "approved")

            return {
                "status": "success",
                "task_id": task.task_id,
                "priority": task.priority,
                "category": task.category,
                "risk_level": risk_level,
                "approval_required": approval_required,
                "folder_path": task.folder_path,
                "execution_status": task.execution_status
            }
        except Exception as e:
            self.logger.log_action(
                task_id=task.task_id if hasattr(task, 'task_id') else 'unknown',
                agent_name="task_processor",
                priority="P1",
                risk_level="high",
                action_taken=f"Error processing task: {str(e)}",
                approval_status="pending",
                execution_status="failed",
                error_code="TASK_PROCESSING_ERROR"
            )
            return {"status": "error", "message": f"Task processing failed: {str(e)}"}

    def process_approved_task(self, task_id: str) -> Dict[str, Any]:
        """
        Process a task that has been approved by a human
        """
        # Read the task from pending_approval folder
        task = self.file_manager.read_task_file(task_id, "pending_approval")

        if not task:
            # Try to read from approved folder as well
            task = self.file_manager.read_task_file(task_id, "approved")

        if not task:
            return {"status": "error", "message": f"Task {task_id} not found in pending approval or approved folders"}

        # Update approval status
        task.approval_status = "approved"

        # Move to approved folder
        if self.file_manager.move_task_file(task_id, "pending_approval", "approved"):
            task.folder_path = "/Approved"
            self.constitution_enforcer.enforce_task_flow(task)

            # Execute the task
            execution_result = self.execution_agent.execute_approved_task(task)

            # Move to Done folder after execution
            if self.file_manager.move_task_file(task_id, "approved", "done"):
                task.folder_path = "/Done"
                task.execution_status = execution_result.get("status", "completed")
                self.constitution_enforcer.enforce_task_flow(task)

                # Save updated task in Done folder
                self.file_manager.create_task_file(task, "done")

                return {
                    "status": "success",
                    "task_id": task_id,
                    "execution_result": execution_result
                }
            else:
                return {"status": "error", "message": "Failed to move task to Done after execution"}
        else:
            return {"status": "error", "message": "Failed to move task to Approved for execution"}

    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        Get the current status of a task by looking for it in all folders
        """
        folders = ["needs_action", "plans", "pending_approval", "approved", "done"]

        for folder in folders:
            task = self.file_manager.read_task_file(task_id, folder)
            if task:
                return {
                    "task_id": task.task_id,
                    "content": task.content,
                    "priority": task.priority,
                    "category": task.category,
                    "risk_level": task.risk_level,
                    "approval_status": task.approval_status,
                    "execution_status": task.execution_status,
                    "folder": folder,
                    "folder_path": f"/{folder.replace('_', '-')}",
                    "created_at": task.created_at,
                    "updated_at": task.updated_at
                }

        return None

    def get_system_status(self) -> Dict[str, Any]:
        """
        Get the overall system status and statistics
        """
        status = {
            "timestamp": datetime.now(),
            "folders": {},
            "agents": {
                "classifier": self.classifier_agent.get_agent_info().model_dump(),
                "risk_analyzer": self.risk_analyzer_agent.get_agent_info().model_dump(),
                "planner": self.planner_agent.get_agent_info().model_dump(),
                "execution": self.execution_agent.get_agent_info().model_dump()
            },
            "compliance": self.constitution_enforcer.is_governance_compliant()
        }

        # Get counts for each folder
        for folder_key in self.file_manager.get_available_folders():
            count = len(self.file_manager.list_tasks_in_folder(folder_key))
            status["folders"][folder_key] = count

        return status

    def get_recent_tasks(self, limit: int = 10) -> list:
        """
        Get recent tasks from all folders
        """
        all_tasks = []

        for folder in ["needs_action", "plans", "pending_approval", "approved", "done"]:
            task_ids = self.file_manager.list_tasks_in_folder(folder)
            for task_id in task_ids[:limit]:  # Just take first few from each
                task = self.file_manager.read_task_file(task_id, folder)
                if task:
                    all_tasks.append({
                        "task_id": task.task_id,
                        "content": task.content,
                        "priority": task.priority,
                        "folder": folder,
                        "created_at": task.created_at
                    })

        # Sort by creation date, most recent first
        all_tasks.sort(key=lambda x: x['created_at'], reverse=True)
        return all_tasks[:limit]

    def process_tasks_in_folder(self, folder_name: str) -> Dict[str, Any]:
        """
        Process all tasks in a specific folder
        """
        task_ids = self.file_manager.list_tasks_in_folder(folder_name)
        results = []

        for task_id in task_ids:
            if folder_name == "needs_action":
                task = self.file_manager.read_task_file(task_id, folder_name)
                if task:
                    result = self.process_task(task)
                    results.append(result)
            elif folder_name == "pending_approval":
                result = self.process_approved_task(task_id)
                results.append(result)
            elif folder_name == "approved":
                # Process tasks in the approved folder, including email tasks
                result = self.process_approved_task_from_folder(task_id)
                results.append(result)

        return {
            "folder": folder_name,
            "processed_count": len(results),
            "results": results
        }

    def process_approved_task_from_folder(self, task_id: str) -> Dict[str, Any]:
        """
        Process a task from the approved folder
        """
        # Read the task from approved folder
        task = self.file_manager.read_task_file(task_id, "approved")

        if not task:
            return {"status": "error", "message": f"Task {task_id} not found in approved folder"}

        # Check if this is an email task by looking at content for YAML frontmatter
        action_type = self._determine_task_action_type(task)

        if action_type == "send_email":
            # Process as email task
            return self._execute_email_task(task)
        elif action_type == "linkedin_post":
            # Process as LinkedIn post task
            return self._execute_linkedin_task(task)
        elif action_type == "facebook_post":
            # Process as Facebook post task
            return self._execute_facebook_task(task)
        elif action_type == "odoo_invoice":
            # Process as Odoo invoice task
            return self._execute_odoo_task(task)
        elif action_type == "odoo_sales_order":
            # Process as Odoo sales order task
            return self._execute_odoo_sales_order_task(task)
        else:
            # Process as regular task
            # Update approval status
            task.approval_status = "approved"

            # Execute the task
            execution_result = self.execution_agent.execute_approved_task(task)

            # Move to Done folder after execution
            if self.file_manager.move_task_file(task_id, "approved", "done"):
                task.folder_path = "/Done"
                task.execution_status = execution_result.get("status", "completed")
                self.constitution_enforcer.enforce_task_flow(task)

                # Save updated task in Done folder
                self.file_manager.create_task_file(task, "done")

                return {
                    "status": "success",
                    "task_id": task_id,
                    "execution_result": execution_result
                }
            else:
                return {"status": "error", "message": "Failed to move task to Done after execution"}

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
        if "whatsapp" in content_lower or "03198130598" in content:
            return "send_whatsapp"

        # Default to regular task execution
        return "regular"

    def _execute_email_task(self, task: Task) -> Dict[str, Any]:
        """
        Execute an email task
        """
        # Use the email_mcp to process the email task
        try:
            # Parse task content for email parameters
            email_params = self._extract_email_params_from_task_content(task.content)

            if not email_params:
                return {
                    "status": "error",
                    "message": "Could not extract email parameters from task content"
                }

            # Send the email using the EmailMCP
            result = self.email_mcp.send_email(
                to=email_params.get("to", ""),
                subject=email_params.get("subject", ""),
                body=email_params.get("body", task.content),
                attachment_path=email_params.get("attachment")
            )

            # Move to Done folder after execution
            task_id = task.task_id
            if self.file_manager.move_task_file(task_id, "approved", "done"):
                task.folder_path = "/Done"
                task.execution_status = result["status"]
                task.updated_at = datetime.now()

                self.constitution_enforcer.enforce_task_flow(task)

                # Save updated task in Done folder
                self.file_manager.create_task_file(task, "done")

                return {
                    "status": "success",
                    "task_id": task_id,
                    "execution_result": result
                }
            else:
                return {"status": "error", "message": "Failed to move task to Done after execution"}

        except Exception as e:
            self.logger.log_action(
                task_id=task.task_id,
                agent_name="task_processor",
                priority="P1",
                risk_level="high",
                action_taken=f"Error executing email task: {str(e)}",
                approval_status=task.approval_status,
                execution_status="failed",
                error_code="EMAIL_EXECUTION_ERROR"
            )
            return {
                "status": "error",
                "message": f"Failed to execute email task: {str(e)}"
            }

    def _execute_linkedin_task(self, task: Task) -> Dict[str, Any]:
        """
        Execute a LinkedIn post task
        """
        try:
            # Parse task content for LinkedIn post parameters
            linkedin_params = self._extract_linkedin_params_from_task_content(task.content)

            if not linkedin_params:
                return {
                    "status": "error",
                    "message": "Could not extract LinkedIn parameters from task content"
                }

            # Post to LinkedIn using the LinkedInMCP
            result = self.linkedin_mcp.post_to_linkedin(
                text=linkedin_params.get("body", task.content),
                visibility=linkedin_params.get("visibility", "PUBLIC")
            )

            # Move to Done folder after execution
            task_id = task.task_id
            if self.file_manager.move_task_file(task_id, "approved", "done"):
                task.folder_path = "/Done"
                task.execution_status = result["status"]
                task.updated_at = datetime.now()

                self.constitution_enforcer.enforce_task_flow(task)

                # Save updated task in Done folder
                self.file_manager.create_task_file(task, "done")

                return {
                    "status": "success",
                    "task_id": task_id,
                    "execution_result": result
                }
            else:
                return {"status": "error", "message": "Failed to move task to Done after execution"}

        except Exception as e:
            self.logger.log_action(
                task_id=task.task_id,
                agent_name="task_processor",
                priority="P1",
                risk_level="high",
                action_taken=f"Error executing LinkedIn task: {str(e)}",
                approval_status=task.approval_status,
                execution_status="failed",
                error_code="LINKEDIN_EXECUTION_ERROR"
            )
            return {
                "status": "error",
                "message": f"Failed to execute LinkedIn task: {str(e)}"
            }

    def _execute_facebook_task(self, task: Task) -> Dict[str, Any]:
        """
        Execute a Facebook post task
        """
        try:
            # Parse task content for Facebook post parameters
            facebook_params = self._extract_facebook_params_from_task_content(task.content)

            if not facebook_params:
                return {
                    "status": "error",
                    "message": "Could not extract Facebook parameters from task content"
                }

            # Post to Facebook using the FacebookMCP
            result = self.facebook_mcp.post_to_facebook(
                text=facebook_params.get("body", task.content),
                link=facebook_params.get("link"),
                image_url=facebook_params.get("image_url")
            )

            # Move to Done folder after execution
            task_id = task.task_id
            if self.file_manager.move_task_file(task_id, "approved", "done"):
                task.folder_path = "/Done"
                task.execution_status = result["status"]
                task.updated_at = datetime.now()

                self.constitution_enforcer.enforce_task_flow(task)

                # Save updated task in Done folder
                self.file_manager.create_task_file(task, "done")

                return {
                    "status": "success",
                    "task_id": task_id,
                    "execution_result": result
                }
            else:
                return {"status": "error", "message": "Failed to move task to Done after execution"}

        except Exception as e:
            self.logger.log_action(
                task_id=task.task_id,
                agent_name="task_processor",
                priority="P1",
                risk_level="high",
                action_taken=f"Error executing Facebook task: {str(e)}",
                approval_status=task.approval_status,
                execution_status="failed",
                error_code="FACEBOOK_EXECUTION_ERROR"
            )
            return {
                "status": "error",
                "message": f"Failed to execute Facebook task: {str(e)}"
            }

    def _execute_whatsapp_task(self, task: Task) -> Dict[str, Any]:
        """
        Execute a WhatsApp task (simulated, as actual WhatsApp API integration would be needed)
        """
        try:
            # Parse task content for WhatsApp parameters
            whatsapp_params = self._extract_whatsapp_params_from_task_content(task.content)

            if not whatsapp_params:
                return {
                    "status": "error",
                    "message": "Could not extract WhatsApp parameters from task content"
                }

            # For now, we'll simulate sending a WhatsApp message
            # In a real implementation, we would use the WhatsApp Business API
            result = {
                "status": "success",
                "message": f"WhatsApp message sent to {whatsapp_params.get('to', 'unknown')}",
                "recipient": whatsapp_params.get("to", "unknown"),
                "content_preview": whatsapp_params.get("body", "")[:50],
                "timestamp": datetime.now()
            }

            # Log the action
            self.logger.log_action(
                task_id=task.task_id,
                agent_name="task_processor",
                priority=task.priority,
                risk_level=task.risk_level,
                action_taken=f"WhatsApp message sent: {result['message']}",
                approval_status=task.approval_status,
                execution_status=result["status"]
            )

            # Move to Done folder after execution
            task_id = task.task_id
            if self.file_manager.move_task_file(task_id, "approved", "done"):
                task.folder_path = "/Done"
                task.execution_status = result["status"]
                task.updated_at = datetime.now()

                self.constitution_enforcer.enforce_task_flow(task)

                # Save updated task in Done folder
                self.file_manager.create_task_file(task, "done")

                return {
                    "status": "success",
                    "task_id": task_id,
                    "execution_result": result
                }
            else:
                return {"status": "error", "message": "Failed to move task to Done after execution"}

        except Exception as e:
            self.logger.log_action(
                task_id=task.task_id,
                agent_name="task_processor",
                priority="P1",
                risk_level="high",
                action_taken=f"Error executing WhatsApp task: {str(e)}",
                approval_status=task.approval_status,
                execution_status="failed",
                error_code="WHATSAPP_EXECUTION_ERROR"
            )
            return {
                "status": "error",
                "message": f"Failed to execute WhatsApp task: {str(e)}"
            }

    def _extract_linkedin_params_from_task_content(self, content: str) -> Dict[str, Any]:
        """
        Extract LinkedIn parameters from task content that contains YAML frontmatter
        """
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
        phone_pattern = r'(\+?[\d\s\-\(\)]{10,})|(\d{10,})'  # Basic pattern to find phone-like strings
        phone_nums = re.findall(phone_pattern, content)
        if phone_nums:
            # Flatten the tuple results and take the first valid number found
            for num_tuple in phone_nums:
                for num in num_tuple:
                    if num:
                        whatsapp_params["to"] = num.strip()
                        break

        return whatsapp_params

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
                        email_params["attachment"] = yaml_data.get("attachment", "")

                        # The actual email body would be in the content after the YAML frontmatter
                        email_params["body"] = parts[2].strip() if len(parts) > 2 else content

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

    def _execute_odoo_task(self, task: Task) -> Dict[str, Any]:
        """
        Execute an Odoo invoice task
        """
        try:
            # Parse task content for Odoo invoice parameters
            odoo_params = self._extract_odoo_params_from_task_content(task.content)

            if not odoo_params:
                return {
                    "status": "error",
                    "message": "Could not extract Odoo parameters from task content"
                }

            # Create invoice using Odoo integration
            result = self.odoo_integration.create_invoice(
                partner_id=odoo_params.get("partner_id", 0),
                lines=odoo_params.get("lines", []),
                reference=odoo_params.get("reference")
            )

            # Move to Done folder after execution
            task_id = task.task_id
            if self.file_manager.move_task_file(task_id, "approved", "done"):
                task.folder_path = "/Done"
                task.execution_status = result["status"]
                task.updated_at = datetime.now()

                self.constitution_enforcer.enforce_task_flow(task)

                # Save updated task in Done folder
                self.file_manager.create_task_file(task, "done")

                return {
                    "status": "success",
                    "task_id": task_id,
                    "execution_result": result
                }
            else:
                return {"status": "error", "message": "Failed to move task to Done after execution"}

        except Exception as e:
            self.logger.log_action(
                task_id=task.task_id,
                agent_name="task_processor",
                priority="P1",
                risk_level="high",
                action_taken=f"Error executing Odoo task: {str(e)}",
                approval_status=task.approval_status,
                execution_status="failed",
                error_code="ODOO_EXECUTION_ERROR"
            )
            return {
                "status": "error",
                "message": f"Failed to execute Odoo task: {str(e)}"
            }

    def _execute_odoo_sales_order_task(self, task: Task) -> Dict[str, Any]:
        """
        Execute an Odoo sales order task
        """
        try:
            # Parse task content for Odoo sales order parameters
            odoo_params = self._extract_odoo_sales_order_params_from_task_content(task.content)

            if not odoo_params:
                return {
                    "status": "error",
                    "message": "Could not extract Odoo sales order parameters from task content"
                }

            # Create sales order using Odoo integration
            result = self.odoo_integration.create_sales_order(
                partner_id=odoo_params.get("partner_id", 0),
                lines=odoo_params.get("lines", []),
                reference=odoo_params.get("reference")
            )

            # Move to Done folder after execution
            task_id = task.task_id
            if self.file_manager.move_task_file(task_id, "approved", "done"):
                task.folder_path = "/Done"
                task.execution_status = result["status"]
                task.updated_at = datetime.now()

                self.constitution_enforcer.enforce_task_flow(task)

                # Save updated task in Done folder
                self.file_manager.create_task_file(task, "done")

                return {
                    "status": "success",
                    "task_id": task_id,
                    "execution_result": result
                }
            else:
                return {"status": "error", "message": "Failed to move task to Done after execution"}

        except Exception as e:
            self.logger.log_action(
                task_id=task.task_id,
                agent_name="task_processor",
                priority="P1",
                risk_level="high",
                action_taken=f"Error executing Odoo sales order task: {str(e)}",
                approval_status=task.approval_status,
                execution_status="failed",
                error_code="ODOO_SALES_ORDER_ERROR"
            )
            return {
                "status": "error",
                "message": f"Failed to execute Odoo sales order task: {str(e)}"
            }

    def _extract_odoo_params_from_task_content(self, content: str) -> Dict[str, Any]:
        """
        Extract Odoo invoice parameters from task content that contains YAML frontmatter
        """
        odoo_params = {
            "partner_id": 0,
            "lines": [],
            "reference": None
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
                        odoo_params["partner_id"] = yaml_data.get("partner_id", 0)
                        odoo_params["lines"] = yaml_data.get("lines", [])
                        odoo_params["reference"] = yaml_data.get("reference")

                        # The actual invoice notes would be in the content after the YAML frontmatter
                        # But the core parameters should be in the YAML

            except:
                # If YAML parsing fails, we'll try to extract from the content directly
                pass

        return odoo_params

    def _extract_odoo_sales_order_params_from_task_content(self, content: str) -> Dict[str, Any]:
        """
        Extract Odoo sales order parameters from task content that contains YAML frontmatter
        """
        odoo_params = {
            "partner_id": 0,
            "lines": [],
            "reference": None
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
                        odoo_params["partner_id"] = yaml_data.get("partner_id", 0)
                        odoo_params["lines"] = yaml_data.get("lines", [])
                        odoo_params["reference"] = yaml_data.get("reference")

            except:
                # If YAML parsing fails, we'll try to extract from the content directly
                pass

        return odoo_params