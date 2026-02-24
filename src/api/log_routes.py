"""
Log-related API routes
"""
from flask import Blueprint, request, jsonify
from datetime import datetime
import sys
from pathlib import Path

# Add the project root to the path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.core.logger import Logger
from src.core.task_processor import TaskProcessor


# Create blueprint for log routes
log_routes = Blueprint('log_routes', __name__)

# Initialize components
task_processor = TaskProcessor()
logger = Logger(task_processor.file_manager)


@log_routes.route('/logs', methods=['GET'])
def get_logs():
    try:
        # Get query parameters
        limit = int(request.args.get('limit', 50))
        task_id = request.args.get('task_id')
        date_from = request.args.get('date_from')
        date_to = request.args.get('date_to')

        # Get recent logs from the logger
        logs = logger.get_recent_logs(limit=limit)

        # Filter logs based on query parameters if provided
        filtered_logs = []
        for log_entry in logs:
            # If task_id filter is specified
            if task_id and log_entry.task_id != task_id:
                continue

            # If date filters are specified
            if date_from:
                date_from_dt = datetime.fromisoformat(date_from.replace('Z', '+00:00'))
                if log_entry.timestamp < date_from_dt:
                    continue

            if date_to:
                date_to_dt = datetime.fromisoformat(date_to.replace('Z', '+00:00'))
                if log_entry.timestamp > date_to_dt:
                    continue

            filtered_logs.append(log_entry)

        # Format logs for response
        formatted_logs = []
        for log_entry in filtered_logs:
            formatted_logs.append({
                "log_id": log_entry.log_id,
                "timestamp": log_entry.timestamp.isoformat(),
                "task_id": log_entry.task_id,
                "agent_name": log_entry.agent_name,
                "priority": log_entry.priority,
                "risk_level": log_entry.risk_level,
                "action_taken": log_entry.action_taken,
                "approval_status": log_entry.approval_status,
                "execution_status": log_entry.execution_status,
                "error_code": log_entry.error_code
            })

        return jsonify({"logs": formatted_logs}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500