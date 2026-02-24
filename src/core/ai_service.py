"""
AI Service for the Personal AI Employee system.
Provides intelligent processing capabilities using Gemini AI.
"""
from typing import Dict, Any, List, Optional
import os
from datetime import datetime


class AIService:
    """
    AI Service that provides intelligent processing capabilities to agents.
    Uses Gemini AI for intelligent task processing.
    """

    def __init__(self):
        self.ai_implementation = "gemini"
        self.gemini_client = None
        
        # Try to initialize Gemini client
        try:
            import google.generativeai as genai
            api_key = os.getenv("GEMINI_API_KEY")
            if api_key:
                genai.configure(api_key=api_key)
                self.gemini_client = genai.GenerativeModel('gemini-pro')
                print("[OK] Gemini AI client initialized")
            else:
                print("[WARNING] GEMINI_API_KEY not set. Using rule-based fallback.")
        except ImportError:
            print("[WARNING] Google Generative AI not installed. Using rule-based fallback.")
        except Exception as e:
            print(f"[WARNING] Could not initialize Gemini client: {e}. Using rule-based fallback.")

    def process_with_ai(self, task_content: str, task_type: str = "general", context: str = "") -> Dict[str, Any]:
        """
        Process content using Gemini AI.

        Args:
            task_content: The content to process
            task_type: Type of task (classification, planning, risk_analysis, etc.)
            context: Additional context for the task

        Returns:
            Dictionary with AI processing results
        """
        if self.gemini_client:
            # Use Gemini AI
            try:
                prompt = f"{context}\n\nTask: {task_content}"
                response = self.gemini_client.generate_content(prompt)
                return {
                    "status": "success",
                    "response": response.text,
                    "model_used": "gemini-pro",
                    "timestamp": datetime.now().isoformat()
                }
            except Exception as e:
                print(f"Warning: Gemini processing failed: {e}")
                # Fall back to rule-based approach
                return self._fallback_rule_based_response(task_content, task_type)
        else:
            # Use rule-based approach as fallback
            return self._fallback_rule_based_response(task_content, task_type)

    def _fallback_rule_based_response(self, task_content: str, task_type: str = "general") -> Dict[str, Any]:
        """
        Fallback rule-based response when AI models are not available.
        """
        return {
            "status": "success",
            "response": f"[FALLBACK] Processed {task_type} task: {task_content[:100]}...",
            "model_used": "rule_based_fallback",
            "timestamp": datetime.now().isoformat()
        }

    def classify_task_with_ai(self, content: str, available_categories: List[str] = None) -> Dict[str, str]:
        """
        Use AI to classify a task with priority and category.

        Args:
            content: The task content to classify
            available_categories: List of possible categories to choose from

        Returns:
            Dictionary with classification results
        """
        if available_categories is None:
            available_categories = ["financial", "communication", "admin", "operational"]

        prompt = f"""
        Task: {content}

        Based on the above task, please provide:
        1. Priority level (P1 for critical/urgent, P2 for high importance, P3 for normal)
        2. Category from: {', '.join(available_categories)}
        3. Brief reasoning for your classification

        Respond in the format:
        Priority: [P1/P2/P3]
        Category: [category]
        Reasoning: [brief explanation]
        """

        result = self.process_with_ai(prompt, "classification")

        # Parse the response to extract priority and category
        response_text = result.get("response", "")

        # Simple parsing - in a real implementation, we'd use more robust parsing
        priority = "P3"  # default
        category = "admin"  # default
        reasoning = "Default fallback classification"

        for line in response_text.split('\n'):
            if line.strip().startswith("Priority:"):
                extracted = line.split(":", 1)[1].strip()
                if extracted in ["P1", "P2", "P3"]:
                    priority = extracted
            elif line.strip().startswith("Category:"):
                extracted = line.split(":", 1)[1].strip()
                if extracted in available_categories:
                    category = extracted
            elif line.strip().startswith("Reasoning:"):
                reasoning = line.split(":", 1)[1].strip()

        return {
            "priority": priority,
            "category": category,
            "reasoning": reasoning,
            "raw_response": response_text
        }

    def analyze_risk_with_ai(self, task_content: str, task_priority: str = "P3", task_category: str = "admin") -> Dict[str, Any]:
        """
        Use AI to analyze risk level and determine approval requirements.

        Args:
            task_content: Content of the task to analyze
            task_priority: Priority level of the task
            task_category: Category of the task

        Returns:
            Dictionary with risk analysis results
        """
        prompt = f"""
        Task Content: {task_content}
        Task Priority: {task_priority}
        Task Category: {task_category}

        Analyze the above task and determine:
        1. Risk level (high, medium, low)
        2. Whether approval is required (yes/no)
        3. Risk factors to consider
        4. Recommended approval level if applicable

        Respond in the format:
        Risk Level: [high/medium/low]
        Approval Required: [yes/no]
        Risk Factors: [comma-separated list]
        Recommendation: [brief explanation]
        """

        result = self.process_with_ai(prompt, "risk_analysis")

        response_text = result.get("response", "")

        # Parse the response
        risk_level = "medium"  # default
        approval_required = True  # default
        risk_factors = []
        recommendation = "Default risk assessment"

        for line in response_text.split('\n'):
            if line.strip().startswith("Risk Level:"):
                extracted = line.split(":", 1)[1].strip().lower()
                if extracted in ["high", "medium", "low"]:
                    risk_level = extracted
            elif line.strip().startswith("Approval Required:"):
                extracted = line.split(":", 1)[1].strip().lower()
                approval_required = extracted == "yes"
            elif line.strip().startswith("Risk Factors:"):
                extracted = line.split(":", 1)[1].strip()
                risk_factors = [f.strip() for f in extracted.split(",") if f.strip()]
            elif line.strip().startswith("Recommendation:"):
                recommendation = line.split(":", 1)[1].strip()

        return {
            "risk_level": risk_level,
            "approval_required": approval_required,
            "risk_factors": risk_factors,
            "recommendation": recommendation,
            "raw_response": response_text
        }

    def create_plan_with_ai(self, task_content: str, task_category: str = "general") -> Dict[str, Any]:
        """
        Use AI to create a detailed execution plan for a task.

        Args:
            task_content: Content of the task to plan
            task_category: Category of the task

        Returns:
            Dictionary with planning results
        """
        prompt = f"""
        Task: {task_content}
        Category: {task_category}

        Create a detailed step-by-step execution plan for the above task. Include:
        1. Sequential steps to complete the task
        2. Estimated time for each step
        3. Required resources for each step
        4. Success criteria for the entire task
        5. Potential challenges and mitigation strategies

        Provide the plan in a structured format:
        Steps:
        - [Step 1 description] (Time: [X mins], Resources: [list])
        - [Step 2 description] (Time: [X mins], Resources: [list])
        ...

        Success Criteria:
        - [Criterion 1]
        - [Criterion 2]
        ...

        Challenges:
        - [Challenge 1]: [Mitigation strategy]
        - [Challenge 2]: [Mitigation strategy]
        ...
        """

        result = self.process_with_ai(prompt, "planning")

        response_text = result.get("response", "")

        # This is a simplified parsing - in a real implementation we'd use more robust parsing
        steps = []
        success_criteria = []
        challenges = []

        current_section = None
        for line in response_text.split('\n'):
            line = line.strip()
            if line.startswith("Steps:"):
                current_section = "steps"
            elif line.startswith("Success Criteria:"):
                current_section = "criteria"
            elif line.startswith("Challenges:"):
                current_section = "challenges"
            elif line.startswith("- ") and current_section == "steps":
                steps.append(line[2:])  # Remove "- " prefix
            elif line.startswith("- ") and current_section == "criteria":
                success_criteria.append(line[2:])  # Remove "- " prefix
            elif line.startswith("- ") and current_section == "challenges":
                challenges.append(line[2:])  # Remove "- " prefix

        if not steps:
            # Fallback if parsing failed
            steps = [f"Step 1: Process task - {task_content[:50]}..."]

        if not success_criteria:
            success_criteria = ["Task completed successfully"]

        if not challenges:
            challenges = ["None identified"]

        return {
            "steps": steps,
            "success_criteria": success_criteria,
            "challenges": challenges,
            "raw_response": response_text
        }

    def execute_task_with_ai(self, task_content: str, plan: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Use AI to execute a task intelligently.

        Args:
            task_content: Content of the task to execute
            plan: Execution plan if available

        Returns:
            Dictionary with execution results
        """
        if plan:
            prompt = f"""
            Task: {task_content}

            Execution Plan:
            {plan.get('steps', [])}

            Execute the above task according to the plan. Provide:
            1. Execution steps taken
            2. Results of each step
            3. Any issues encountered
            4. Final outcome
            """
        else:
            prompt = f"""
            Task: {task_content}

            Execute the above task intelligently. Provide:
            1. Steps taken to execute
            2. Results achieved
            3. Any issues encountered
            4. Final outcome
            """

        result = self.process_with_ai(prompt, "execution")

        return {
            "execution_result": result.get("response", ""),
            "status": result.get("status", "success"),
            "raw_response": result.get("response", "")
        }


# Global AI Service instance
ai_service = AIService()
