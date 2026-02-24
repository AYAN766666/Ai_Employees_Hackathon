"""
Main API application using Flask
"""
from flask import Flask, request, jsonify
import os
from datetime import datetime
import traceback

# Add the project root to the path
import sys
from pathlib import Path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.core.task_processor import TaskProcessor
from src.agents.briefing_agent import ExecutiveBriefingAgent
from src.core.logger import Logger
from src.core.file_manager import FileManager


def create_app():
    app = Flask(__name__)

    # Initialize core components
    task_processor = TaskProcessor()
    logger = Logger(task_processor.file_manager)
    briefing_agent = ExecutiveBriefingAgent(logger, task_processor.file_manager)

    @app.before_request
    def log_request_info():
        """Log incoming requests"""
        logger.log_action(
            task_id="api_request",
            agent_name="api_gateway",
            priority="P3",
            risk_level="low",
            action_taken=f"Received {request.method} {request.path}",
            approval_status="not_required",
            execution_status="in_progress"
        )

    @app.route('/health', methods=['GET'])
    def health_check():
        return jsonify({
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "service": "Personal AI Employee API"
        })

    @app.route('/tasks', methods=['POST'])
    def create_task():
        try:
            data = request.get_json()
            if not data or 'content' not in data:
                return jsonify({"error": "Content is required"}), 400

            content = data.get('content', '')
            source = data.get('source', 'api')

            # Process the task
            result = task_processor.process_new_task(content)

            logger.log_action(
                task_id=result.get('task_id', 'unknown'),
                agent_name="api_gateway",
                priority="P3",
                risk_level="low",
                action_taken=f"Created task via API: {content[:50]}{'...' if len(content) > 50 else ''}",
                approval_status="not_required",
                execution_status="completed"
            )

            return jsonify(result), 201
        except Exception as e:
            logger.log_action(
                task_id="api_error",
                agent_name="api_gateway",
                priority="P1",
                risk_level="high",
                action_taken=f"Error creating task: {str(e)}",
                approval_status="not_required",
                execution_status="failed",
                error_code="API_TASK_CREATION_ERROR"
            )
            return jsonify({"error": str(e)}), 500

    @app.route('/tasks/<task_id>', methods=['GET'])
    def get_task(task_id):
        try:
            task_status = task_processor.get_task_status(task_id)

            if not task_status:
                logger.log_action(
                    task_id=task_id,
                    agent_name="api_gateway",
                    priority="P2",
                    risk_level="medium",
                    action_taken="Task not found in get_task endpoint",
                    approval_status="not_required",
                    execution_status="completed"
                )
                return jsonify({"error": "Task not found"}), 404

            logger.log_action(
                task_id=task_id,
                agent_name="api_gateway",
                priority="P3",
                risk_level="low",
                action_taken="Retrieved task status via API",
                approval_status="not_required",
                execution_status="completed"
            )

            return jsonify(task_status), 200
        except Exception as e:
            logger.log_action(
                task_id=task_id,
                agent_name="api_gateway",
                priority="P1",
                risk_level="high",
                action_taken=f"Error retrieving task: {str(e)}",
                approval_status="not_required",
                execution_status="failed",
                error_code="API_TASK_RETRIEVE_ERROR"
            )
            return jsonify({"error": str(e)}), 500


    @app.route('/tasks/<task_id>/classify', methods=['POST'])
    def classify_task_route(task_id):
        try:
            task = task_processor.file_manager.read_task_file(task_id, 'needs_action')

            if not task:
                # Check other folders
                for folder in ['plans', 'pending_approval', 'approved', 'done']:
                    task = task_processor.file_manager.read_task_file(task_id, folder)
                    if task:
                        break

            if not task:
                logger.log_action(
                    task_id=task_id,
                    agent_name="api_gateway",
                    priority="P2",
                    risk_level="medium",
                    action_taken="Task not found for classification",
                    approval_status="not_required",
                    execution_status="failed"
                )
                return jsonify({"error": "Task not found"}), 404

            # Classify the task
            classified_task = task_processor.classifier_agent.classify_task(task)

            logger.log_action(
                task_id=task_id,
                agent_name="api_gateway",
                priority="P3",
                risk_level="low",
                action_taken="Task classified via API",
                approval_status="not_required",
                execution_status="completed"
            )

            return jsonify({
                "task_id": classified_task.task_id,
                "priority": classified_task.priority,
                "category": classified_task.category,
                "reasoning": f"Classified as {classified_task.priority} priority, {classified_task.category} category"
            }), 200
        except Exception as e:
            logger.log_action(
                task_id=task_id,
                agent_name="api_gateway",
                priority="P1",
                risk_level="high",
                action_taken=f"Error classifying task: {str(e)}",
                approval_status="not_required",
                execution_status="failed",
                error_code="API_CLASSIFICATION_ERROR"
            )
            return jsonify({"error": str(e)}), 500

    @app.route('/tasks/<task_id>/assess-risk', methods=['POST'])
    def assess_risk_route(task_id):
        try:
            task = task_processor.file_manager.read_task_file(task_id, 'needs_action')

            if not task:
                # Check other folders
                for folder in ['plans', 'pending_approval', 'approved', 'done']:
                    task = task_processor.file_manager.read_task_file(task_id, folder)
                    if task:
                        break

            if not task:
                logger.log_action(
                    task_id=task_id,
                    agent_name="api_gateway",
                    priority="P2",
                    risk_level="medium",
                    action_taken="Task not found for risk assessment",
                    approval_status="not_required",
                    execution_status="failed"
                )
                return jsonify({"error": "Task not found"}), 404

            # Assess risk
            risk_level, approval_required, reason = task_processor.risk_analyzer_agent.analyze_risk(task)

            logger.log_action(
                task_id=task_id,
                agent_name="api_gateway",
                priority="P3",
                risk_level="low",
                action_taken="Risk assessment completed via API",
                approval_status="not_required",
                execution_status="completed"
            )

            return jsonify({
                "task_id": task_id,
                "risk_level": risk_level,
                "approval_required": approval_required,
                "reason": reason
            }), 200
        except Exception as e:
            logger.log_action(
                task_id=task_id,
                agent_name="api_gateway",
                priority="P1",
                risk_level="high",
                action_taken=f"Error assessing risk: {str(e)}",
                approval_status="not_required",
                execution_status="failed",
                error_code="API_RISK_ASSESSMENT_ERROR"
            )
            return jsonify({"error": str(e)}), 500

    @app.route('/briefings/latest', methods=['GET'])
    def get_latest_briefing():
        try:
            briefing = briefing_agent.generate_briefing(period="weekly")

            logger.log_action(
                task_id="briefing_request",
                agent_name="api_gateway",
                priority="P3",
                risk_level="low",
                action_taken="Generated executive briefing via API",
                approval_status="not_required",
                execution_status="completed"
            )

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
            logger.log_action(
                task_id="briefing_request",
                agent_name="api_gateway",
                priority="P1",
                risk_level="high",
                action_taken=f"Error generating briefing: {str(e)}",
                approval_status="not_required",
                execution_status="failed",
                error_code="API_BRIEFING_ERROR"
            )
            return jsonify({"error": str(e)}), 500

    @app.route('/logs', methods=['GET'])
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
                    try:
                        date_from_dt = datetime.fromisoformat(date_from.replace('Z', '+00:00'))
                        if log_entry.timestamp < date_from_dt:
                            continue
                    except ValueError:
                        pass  # If date format is invalid, don't filter

                if date_to:
                    try:
                        date_to_dt = datetime.fromisoformat(date_to.replace('Z', '+00:00'))
                        if log_entry.timestamp > date_to_dt:
                            continue
                    except ValueError:
                        pass  # If date format is invalid, don't filter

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

            logger.log_action(
                task_id="log_request",
                agent_name="api_gateway",
                priority="P3",
                risk_level="low",
                action_taken=f"Retrieved {len(formatted_logs)} logs via API",
                approval_status="not_required",
                execution_status="completed"
            )

            return jsonify({"logs": formatted_logs}), 200
        except Exception as e:
            logger.log_action(
                task_id="log_request",
                agent_name="api_gateway",
                priority="P1",
                risk_level="high",
                action_taken=f"Error retrieving logs: {str(e)}",
                approval_status="not_required",
                execution_status="failed",
                error_code="API_LOGS_ERROR"
            )
            return jsonify({"error": str(e)}), 500

    # Error handler
    @app.errorhandler(500)
    def internal_error(error):
        logger.log_action(
            task_id="system_error",
            agent_name="api_gateway",
            priority="P1",
            risk_level="high",
            action_taken=f"Internal server error: {str(error)}",
            approval_status="not_required",
            execution_status="failed",
            error_code="INTERNAL_SERVER_ERROR"
        )
        return jsonify({"error": "Internal server error"}), 500

    return app


if __name__ == '__main__':
    app = create_app()
    port = int(os.environ.get('PORT', 8000))
    app.run(host='0.0.0.0', port=port, debug=False)