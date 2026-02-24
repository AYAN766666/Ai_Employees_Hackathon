"""
Task-related API routes
"""
from flask import Blueprint, request, jsonify
from datetime import datetime
import sys
from pathlib import Path

# Add the project root to the path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.core.task_processor import TaskProcessor
from src.core.logger import Logger
from src.core.file_manager import FileManager


# Create blueprint for task routes
task_routes = Blueprint('task_routes', __name__)

# Initialize components
task_processor = TaskProcessor()
logger = Logger(task_processor.file_manager)


@task_routes.route('/tasks', methods=['POST'])
def create_task():
    try:
        data = request.get_json()
        if not data or 'content' not in data:
            return jsonify({"error": "Content is required"}), 400

        content = data.get('content', '')
        source = data.get('source', 'api')

        # Process the task
        result = task_processor.process_new_task(content)

        return jsonify(result), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@task_routes.route('/tasks/<task_id>', methods=['GET'])
def get_task(task_id):
    try:
        task_status = task_processor.get_task_status(task_id)

        if not task_status:
            return jsonify({"error": "Task not found"}), 404

        return jsonify(task_status), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@task_routes.route('/tasks/<task_id>/classify', methods=['POST'])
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
            return jsonify({"error": "Task not found"}), 404

        # Classify the task
        classified_task = task_processor.classifier_agent.classify_task(task)

        return jsonify({
            "task_id": classified_task.task_id,
            "priority": classified_task.priority,
            "category": classified_task.category,
            "reasoning": f"Classified as {classified_task.priority} priority, {classified_task.category} category"
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@task_routes.route('/tasks/<task_id>/assess-risk', methods=['POST'])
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
            return jsonify({"error": "Task not found"}), 404

        # Assess risk
        risk_level, approval_required, reason = task_processor.risk_analyzer_agent.analyze_risk(task)

        return jsonify({
            "task_id": task_id,
            "risk_level": risk_level,
            "approval_required": approval_required,
            "reason": reason
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@task_routes.route('/email/send', methods=['POST'])
def send_email():
    """
    Endpoint to send an email with approval workflow
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Request body is required"}), 400

        to = data.get('to')
        subject = data.get('subject')
        body = data.get('body', '')
        attachment = data.get('attachment')

        if not to or not subject:
            return jsonify({"error": "Email 'to' and 'subject' are required"}), 400

        # Create an email approval request
        email_file_path = task_processor.email_mcp.create_email_approval_request(to, subject, body, attachment)

        return jsonify({
            "status": "success",
            "message": "Email approval request created",
            "task_file_path": email_file_path
        }), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@task_routes.route('/whatsapp/start-monitoring', methods=['POST'])
def start_whatsapp_monitoring():
    """
    Endpoint to start WhatsApp monitoring (in a separate thread)
    """
    try:
        import threading
        from flask import g

        # Start monitoring in a separate thread to not block the API call
        def run_monitoring():
            task_processor.whatsapp_monitor.start_monitoring()

        # Note: In a production setup, you'd want better management of this thread
        monitoring_thread = threading.Thread(target=run_monitoring, daemon=True)
        monitoring_thread.start()

        return jsonify({
            "status": "success",
            "message": "WhatsApp monitoring started"
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@task_routes.route('/whatsapp/simulate-message', methods=['POST'])
def simulate_whatsapp_message():
    """
    Endpoint to simulate an incoming WhatsApp message (for testing)
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Request body is required"}), 400

        from_number = data.get('from')
        message_text = data.get('message')

        if not from_number or not message_text:
            return jsonify({"error": "'from' and 'message' fields are required"}), 400

        # Simulate the incoming message
        task_processor.whatsapp_monitor.simulate_incoming_message(from_number, message_text)

        return jsonify({
            "status": "success",
            "message": "WhatsApp message simulated"
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500