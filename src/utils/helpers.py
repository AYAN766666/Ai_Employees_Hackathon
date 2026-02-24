"""
Utility functions for common operations in the Personal AI Employee system
"""
import json
import re
from datetime import datetime
from typing import Any, Dict, List, Optional
from pathlib import Path
import uuid


def generate_task_id() -> str:
    """Generate a unique task ID"""
    return str(uuid.uuid4())


def generate_log_id() -> str:
    """Generate a unique log ID"""
    return str(uuid.uuid4())


def generate_briefing_id() -> str:
    """Generate a unique briefing ID"""
    return str(uuid.uuid4())


def sanitize_input(text: str) -> str:
    """Sanitize user input to prevent injection attacks"""
    if not isinstance(text, str):
        return ""

    # Remove potentially dangerous characters/sequences
    sanitized = text.replace('\0', '')  # Remove null bytes
    return sanitized


def extract_keywords(text: str, keyword_list: List[str]) -> List[str]:
    """Extract specific keywords from text"""
    text_lower = text.lower()
    found_keywords = []

    for keyword in keyword_list:
        if keyword.lower() in text_lower:
            found_keywords.append(keyword)

    return found_keywords


def is_financial_task(content: str) -> bool:
    """Check if task content suggests it's financial in nature"""
    financial_keywords = [
        "payment", "pay", "money", "finance", "financial", "transaction",
        "invoice", "bill", "revenue", "expense", "cost", "budget",
        "$", "dollar", "fund", "account", "bank", "receipt"
    ]

    content_lower = content.lower()
    for keyword in financial_keywords:
        if keyword in content_lower:
            return True

    return False


def is_external_communication(content: str) -> bool:
    """Check if task involves external communication"""
    external_keywords = [
        "email", "send", "message", "contact", "client", "customer",
        "external", "outside", "public", "social", "twitter", "facebook",
        "linkedin", "communication", "outreach", "outbound", "reply"
    ]

    content_lower = content.lower()
    for keyword in external_keywords:
        if keyword in content_lower:
            return True

    return False


def extract_priority(content: str) -> Optional[str]:
    """Extract priority indicators from task content"""
    content_lower = content.lower()

    # Look for priority indicators
    if any(indicator in content_lower for indicator in ["urgent", "asap", "immediately", "critical", "emergency"]):
        return "P1"
    elif any(indicator in content_lower for indicator in ["high priority", "important", "soon", "within"]):
        return "P2"
    elif any(indicator in content_lower for indicator in ["normal", "standard", "regular"]):
        return "P3"
    elif any(indicator in content_lower for indicator in ["low priority", "whenever", "later", "eventually"]):
        return "P4"

    return None


def extract_categories(content: str) -> List[str]:
    """Extract potential categories from task content"""
    content_lower = content.lower()
    categories = []

    # Identify categories based on content
    if any(keyword in content_lower for keyword in ["payment", "financial", "money", "revenue", "expense", "cost", "invoice", "bill", "budget"]):
        if "financial" not in categories:
            categories.append("financial")

    if any(keyword in content_lower for keyword in ["email", "message", "contact", "client", "customer", "communication", "external"]):
        if "communication" not in categories:
            categories.append("communication")

    if any(keyword in content_lower for keyword in ["organize", "file", "admin", "administrative", "schedule", "calendar", "meeting"]):
        if "admin" not in categories:
            categories.append("admin")

    if any(keyword in content_lower for keyword in ["project", "task", "work", "operation", "process"]):
        if "operational" not in categories:
            categories.append("operational")

    return categories if categories else ["admin"]  # Default to admin


def calculate_risk_level(priority: str, category: str, content: str) -> str:
    """Calculate risk level based on priority, category, and content"""
    risk_score = 0

    # Priority-based risk
    if priority == "P1":
        risk_score += 2
    elif priority == "P2":
        risk_score += 1

    # Category-based risk
    if category == "financial":
        risk_score += 2
    elif category == "communication":
        risk_score += 1

    # Content-based risk indicators
    high_risk_keywords = [
        "confidential", "secret", "private", "contract", "legal", "agreement",
        "sensitive", "payment", "transaction", "authorize", "signature"
    ]

    content_lower = content.lower()
    for keyword in high_risk_keywords:
        if keyword in content_lower:
            risk_score += 1

    # Determine risk level based on score
    if risk_score >= 4:
        return "high"
    elif risk_score >= 2:
        return "medium"
    else:
        return "low"


def format_timestamp(timestamp: datetime) -> str:
    """Format datetime object to ISO string"""
    return timestamp.isoformat()


def load_json_file(filepath: str) -> Optional[Dict[str, Any]]:
    """Safely load a JSON file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError, PermissionError):
        return None


def save_json_file(data: Dict[str, Any], filepath: str) -> bool:
    """Safely save data to a JSON file"""
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, default=str)
        return True
    except (TypeError, PermissionError, OSError):
        return False


def is_valid_email(text: str) -> bool:
    """Check if text contains what looks like an email address"""
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    return bool(re.search(email_pattern, text))


def extract_email_addresses(text: str) -> List[str]:
    """Extract email addresses from text"""
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    return re.findall(email_pattern, text)


def word_count(text: str) -> int:
    """Count the number of words in a text"""
    if not text:
        return 0
    return len(text.split())


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Truncate text to maximum length"""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def format_currency(amount: float) -> str:
    """Format a number as currency"""
    return f"${amount:,.2f}"


def safe_json_parse(json_str: str) -> Optional[Dict[str, Any]]:
    """Safely parse JSON string with error handling"""
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError):
        return None


def get_current_date() -> str:
    """Get current date in YYYY-MM-DD format"""
    return datetime.now().date().isoformat()


def get_current_datetime() -> datetime:
    """Get current datetime object"""
    return datetime.now()


def normalize_whitespace(text: str) -> str:
    """Normalize whitespace in text (replace multiple spaces with single space)"""
    if not text:
        return ""
    return ' '.join(text.split())


def string_similarity(str1: str, str2: str) -> float:
    """Calculate similarity between two strings (0.0 to 1.0)"""
    if not str1 and not str2:
        return 1.0
    if not str1 or not str2:
        return 0.0

    # Simple character-based similarity
    set1, set2 = set(str1.lower()), set(str2.lower())
    intersection = set1.intersection(set2)
    union = set1.union(set2)

    return len(intersection) / len(union) if union else 0.0