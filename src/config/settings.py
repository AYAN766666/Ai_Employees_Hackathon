"""
Configuration settings for the Personal AI Employee system
"""
import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings:
    """
    Configuration settings loaded from environment variables or defaults
    """
    def __init__(self):
        # Gemini Configuration
        self.gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
        self.model_name: str = os.getenv("MODEL_NAME", "models/gemini-pro")

        # Debug Configuration
        self.debug: bool = os.getenv("DEBUG", "false").lower() == "true"

        # Folder Paths (relative to project root)
        self.needs_action_path: str = os.getenv("NEEDS_ACTION_PATH", "Needs_Action")
        self.plans_path: str = os.getenv("PLANS_PATH", "Plans")
        self.pending_approval_path: str = os.getenv("PENDING_APPROVAL_PATH", "Pending_Approval")
        self.approved_path: str = os.getenv("APPROVED_PATH", "Approved")
        self.done_path: str = os.getenv("DONE_PATH", "Done")
        self.logs_path: str = os.getenv("LOGS_PATH", "logs")
        self.briefings_path: str = os.getenv("BRIEFINGS_PATH", "Briefings")

        # Task Processing Configuration
        self.default_priority: str = os.getenv("DEFAULT_PRIORITY", "P3")
        self.default_risk_level: str = os.getenv("DEFAULT_RISK_LEVEL", "medium")
        self.max_task_retries: int = int(os.getenv("MAX_TASK_RETRIES", "3"))

        # Performance Configuration
        self.task_timeout_seconds: int = int(os.getenv("TASK_TIMEOUT_SECONDS", "30"))
        self.max_concurrent_tasks: int = int(os.getenv("MAX_CONCURRENT_TASKS", "5"))

        # Validation
        self.validate_settings()

    def validate_settings(self) -> bool:
        """
        Validate that required settings are properly configured
        """
        errors = []

        # GEMINI_API_KEY should be set
        if not self.gemini_api_key:
            errors.append("GEMINI_API_KEY is not set")

        if errors:
            raise ValueError(f"Configuration errors: {'; '.join(errors)}")

        return True

    def get_folder_paths(self) -> dict:
        """
        Get a dictionary of all folder paths
        """
        return {
            'needs_action': self.needs_action_path,
            'plans': self.plans_path,
            'pending_approval': self.pending_approval_path,
            'approved': self.approved_path,
            'done': self.done_path,
            'logs': self.logs_path,
            'briefings': self.briefings_path
        }

    def get_api_config(self) -> dict:
        """
        Get API configuration parameters
        """
        return {
            'api_key': self.gemini_api_key,
            'model_name': self.model_name
        }

    def is_debug_mode(self) -> bool:
        """
        Check if debug mode is enabled
        """
        return self.debug


# Create a global instance of settings
settings = Settings()
