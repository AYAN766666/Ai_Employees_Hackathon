"""
Briefing-related API routes
"""
from flask import Blueprint, jsonify
from datetime import datetime
import sys
from pathlib import Path

# Add the project root to the path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.agents.briefing_agent import ExecutiveBriefingAgent
from src.core.logger import Logger
from src.core.file_manager import FileManager
from src.core.task_processor import TaskProcessor


# Create blueprint for briefing routes
briefing_routes = Blueprint('briefing_routes', __name__)

# Initialize components
task_processor = TaskProcessor()
logger = Logger(task_processor.file_manager)
briefing_agent = ExecutiveBriefingAgent(logger, task_processor.file_manager)


@briefing_routes.route('/briefings/latest', methods=['GET'])
def get_latest_briefing():
    try:
        briefing = briefing_agent.generate_briefing(period="weekly")

        return jsonify({
            "briefing_id": briefing.briefing_id,
            "created_at": briefing.created_at.isoformat(),
            "period": briefing.period,
            "total_tasks": briefing.total_tasks,
            "completed_tasks": briefing.completed_tasks,
            "pending_tasks": briefing.pending_tasks,
            "risk_incidents": briefing.risk_incidents,
            "tasks_by_priority": briefing.tasks_by_priority,
            "tasks_by_category": briefing.tasks_by_category,
            "recommendations": briefing.recommendations,
            "kpi_metrics": briefing.kpi_metrics
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500