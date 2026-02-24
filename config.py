"""
Configuration file for the Personal AI Employee system.
"""

import os
from typing import Dict, Any
from dotenv import load_dotenv

load_dotenv()


class Config:
    """
    Configuration class for the AI Employee system.
    """

    # AI Model Configuration (Gemini only)
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    MODEL_NAME = os.getenv("MODEL_NAME", "models/gemini-pro")

    # System Configuration
    VAULT_PATH = os.getenv("VAULT_PATH", ".")
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

    # Email Configuration
    GMAIL_ADDRESS = os.getenv("GMAIL_ADDRESS")
    GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")

    # Social Media Configuration
    FACEBOOK_ACCESS_TOKEN = os.getenv("FACEBOOK_ACCESS_TOKEN")
    LINKEDIN_ACCESS_TOKEN = os.getenv("LINKEDIN_ACCESS_TOKEN")
    LINKEDIN_PERSON_ID = os.getenv("LINKEDIN_PERSON_ID")

    # Odoo Configuration
    ODOO_URL = os.getenv("ODOO_URL", "http://localhost:8069")
    ODOO_DB = os.getenv("ODOO_DB", "odoo_db")
    ODOO_USERNAME = os.getenv("ODOO_USERNAME")
    ODOO_PASSWORD = os.getenv("ODOO_PASSWORD")

    # WhatsApp Configuration
    WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")
    WHATSAPP_PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID")

    # Feature Flags
    ENABLE_EMAIL = os.getenv("ENABLE_EMAIL", "true").lower() == "true"
    ENABLE_SOCIAL_MEDIA = os.getenv("ENABLE_SOCIAL_MEDIA", "true").lower() == "true"
    ENABLE_ODOO = os.getenv("ENABLE_ODOO", "true").lower() == "true"
    ENABLE_FILESYSTEM_WATCHER = os.getenv("ENABLE_FILESYSTEM_WATCHER", "true").lower() == "true"
    ENABLE_GMAIL_WATCHER = os.getenv("ENABLE_GMAIL_WATCHER", "true").lower() == "true"
    ENABLE_FACEBOOK_WATCHER = os.getenv("ENABLE_FACEBOOK_WATCHER", "true").lower() == "true"
    ENABLE_LINKEDIN_WATCHER = os.getenv("ENABLE_LINKEDIN_WATCHER", "true").lower() == "true"

    # Automation Settings
    AUTO_PROCESS_EMAILS = os.getenv("AUTO_PROCESS_EMAILS", "false").lower() == "true"
    AUTO_APPROVE_SMALL_PAYMENTS = os.getenv("AUTO_APPROVE_SMALL_PAYMENTS", "false").lower() == "true"
    PAYMENT_THRESHOLD = float(os.getenv("PAYMENT_THRESHOLD", "50.0"))

    # System Settings
    CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", "30"))  # seconds
    MAX_RETRY_ATTEMPTS = int(os.getenv("MAX_RETRY_ATTEMPTS", "3"))
    ERROR_DELAY = int(os.getenv("ERROR_DELAY", "60"))  # seconds

    # Briefing Settings
    ENABLE_WEEKLY_BRIEFING = os.getenv("ENABLE_WEEKLY_BRIEFING", "true").lower() == "true"
    ENABLE_DAILY_BRIEFING = os.getenv("ENABLE_DAILY_BRIEFING", "true").lower() == "true"
    BRIEFING_TIME = os.getenv("BRIEFING_TIME", "09:00")  # HH:MM format


# Create .env.example if it doesn't exist
ENV_EXAMPLE_CONTENT = """
# AI Configuration
GEMINI_API_KEY=your_gemini_api_key_here
MODEL_NAME=models/gemini-pro

# System Configuration
VAULT_PATH=.
LOG_LEVEL=INFO

# Email Configuration
GMAIL_ADDRESS=your_email@gmail.com
GMAIL_APP_PASSWORD=your_app_password

# Social Media Configuration
FACEBOOK_ACCESS_TOKEN=your_facebook_token
LINKEDIN_ACCESS_TOKEN=your_linkedin_token
LINKEDIN_PERSON_ID=your_linkedin_person_id

# Odoo Configuration
ODOO_URL=http://localhost:8069
ODOO_DB=odoo_db
ODOO_USERNAME=your_odoo_username
ODOO_PASSWORD=your_odoo_password

# WhatsApp Configuration
WHATSAPP_TOKEN=your_whatsapp_token
WHATSAPP_PHONE_NUMBER_ID=your_phone_number_id

# Feature Flags
ENABLE_EMAIL=true
ENABLE_SOCIAL_MEDIA=true
ENABLE_ODOO=true
ENABLE_FILESYSTEM_WATCHER=true
ENABLE_GMAIL_WATCHER=true
ENABLE_FACEBOOK_WATCHER=true
ENABLE_LINKEDIN_WATCHER=true

# Automation Settings
AUTO_PROCESS_EMAILS=false
AUTO_APPROVE_SMALL_PAYMENTS=false
PAYMENT_THRESHOLD=50.0

# System Settings
CHECK_INTERVAL=30
MAX_RETRY_ATTEMPTS=3
ERROR_DELAY=60

# Briefing Settings
ENABLE_WEEKLY_BRIEFING=true
ENABLE_DAILY_BRIEFING=true
BRIEFING_TIME=09:00
"""

def create_env_example():
    """Create an example .env file if it doesn't exist."""
    if not os.path.exists(".env.example"):
        with open(".env.example", "w") as f:
            f.write(ENV_EXAMPLE_CONTENT.strip())
        print("Created .env.example file with configuration options")


def get_active_config() -> Dict[str, Any]:
    """
    Get the active configuration based on environment settings.

    Returns:
        Dictionary with active configuration settings
    """
    return {
        "model_name": Config.MODEL_NAME,
        "vault_path": Config.VAULT_PATH,
        "log_level": Config.LOG_LEVEL,
        "features": {
            "email": Config.ENABLE_EMAIL,
            "social_media": Config.ENABLE_SOCIAL_MEDIA,
            "odoo": Config.ENABLE_ODOO,
            "filesystem_watcher": Config.ENABLE_FILESYSTEM_WATCHER,
            "gmail_watcher": Config.ENABLE_GMAIL_WATCHER,
            "facebook_watcher": Config.ENABLE_FACEBOOK_WATCHER,
            "linkedin_watcher": Config.ENABLE_LINKEDIN_WATCHER,
        },
        "automation": {
            "auto_process_emails": Config.AUTO_PROCESS_EMAILS,
            "auto_approve_small_payments": Config.AUTO_APPROVE_SMALL_PAYMENTS,
            "payment_threshold": Config.PAYMENT_THRESHOLD,
        },
        "system": {
            "check_interval": Config.CHECK_INTERVAL,
            "max_retry_attempts": Config.MAX_RETRY_ATTEMPTS,
            "error_delay": Config.ERROR_DELAY,
        },
        "briefings": {
            "enable_weekly": Config.ENABLE_WEEKLY_BRIEFING,
            "enable_daily": Config.ENABLE_DAILY_BRIEFING,
            "time": Config.BRIEFING_TIME,
        }
    }


if __name__ == "__main__":
    create_env_example()
    print("Configuration loaded successfully!")
    print(f"Model Name: {Config.MODEL_NAME}")
