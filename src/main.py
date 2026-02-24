#!/usr/bin/env python3
"""
Main entry point for the Personal AI Employee system
"""
import asyncio
import sys
import os
from datetime import datetime
import argparse
from pathlib import Path

# Add project root directory to path to allow absolute imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.core.task_processor import TaskProcessor
from src.core.file_manager import FileManager
from src.core.logger import Logger
from src.agents.classifier_agent import TaskClassifierAgent
from src.agents.risk_analyzer_agent import RiskAnalyzerAgent
from src.agents.planner_agent import PlannerAgent
from src.agents.execution_agent import ExecutionAgent
from src.agents.briefing_agent import ExecutiveBriefingAgent
from src.config.settings import settings


def main():
    """
    Main entry point for the Personal AI Employee system
    """
    print("Starting Personal AI Employee System...")
    print(f"   Configuration: Debug Mode = {settings.is_debug_mode()}")
    print(f"   Model: {settings.model_name}")
    print("-" * 50)

    # Create the task processor which initializes all components
    task_processor = TaskProcessor()

    # Show system status
    system_status = task_processor.get_system_status()
    print(f"System Status:")
    print(f"   Total Tasks: {sum(system_status['folders'].values())}")
    print(f"   Needs Action: {system_status['folders']['needs_action']}")
    print(f"   Pending Approval: {system_status['folders']['pending_approval']}")
    print(f"   Approved: {system_status['folders']['approved']}")
    print(f"   Done: {system_status['folders']['done']}")
    print(f"   Compliance: {'Yes' if system_status['compliance']['overall_compliance'] else 'No'}")
    print()

    # Process any tasks that are in Needs_Action
    needs_action_count = system_status['folders']['needs_action']
    pending_approval_count = system_status['folders']['pending_approval']

    if needs_action_count > 0:
        print(f"Processing {needs_action_count} task(s) in Needs_Action...")
        result = task_processor.process_tasks_in_folder("needs_action")
        print(f"   Processed: {result['processed_count']} tasks")
        print()

    if pending_approval_count > 0:
        print(f"Processing {pending_approval_count} task(s) in Pending_Approval...")
        result = task_processor.process_tasks_in_folder("pending_approval")
        print(f"   Processed: {result['processed_count']} tasks")
        print()

    # Process tasks in Approved folder (including email tasks)
    approved_count = system_status['folders']['approved']
    if approved_count > 0:
        print(f"Processing {approved_count} task(s) in Approved...")
        result = task_processor.process_tasks_in_folder("approved")
        print(f"   Processed: {result['processed_count']} tasks")
        print()

    # Generate executive briefing
    print("Generating executive briefing...")
    briefing_agent = ExecutiveBriefingAgent(task_processor.logger, task_processor.file_manager)
    briefing_path = briefing_agent.save_briefing_to_file("daily")
    print(f"   Briefing saved to: {briefing_path}")
    print()

    print("Personal AI Employee System operation completed.")
    print("-" * 50)


def process_task_cli(task_content: str):
    """
    Process a single task via command line interface
    """
    print(f"Processing task: {task_content[:50]}{'...' if len(task_content) > 50 else ''}")

    # Create the task processor
    task_processor = TaskProcessor()

    # Process the task
    result = task_processor.process_new_task(task_content)

    print(f"Task processed with ID: {result.get('task_id', 'unknown')}")
    print(f"   Priority: {result.get('priority', 'unknown')}")
    print(f"   Category: {result.get('category', 'unknown')}")
    print(f"   Risk Level: {result.get('risk_level', 'unknown')}")
    print(f"   Approval Required: {result.get('approval_required', 'unknown')}")
    print(f"   Status: {result.get('folder_path', 'unknown')}")


def show_system_status():
    """
    Show current system status
    """
    task_processor = TaskProcessor()
    status = task_processor.get_system_status()

    print("SYSTEM STATUS")
    print("=" * 30)
    print(f"Generated: {status['timestamp']}")
    print()
    print("Folder Status:")
    for folder, count in status['folders'].items():
        print(f"  {folder.replace('_', ' ').title()}: {count}")
    print()
    print(f"Compliance Status: {'Compliant' if status['compliance']['overall_compliance'] else 'Non-Compliant'}")
    print(f"Total Tasks: {sum(status['folders'].values())}")
    print()
    print("Active Agents:")
    for agent_name, agent_info in status['agents'].items():
        print(f"  {agent_info['name'].title()}: {agent_info['status']}")


def interactive_mode():
    """
    Run the system in interactive mode
    """
    print("Personal AI Employee - Interactive Mode")
    print("Type 'help' for commands, 'quit' to exit")
    print("-" * 40)

    task_processor = TaskProcessor()

    while True:
        try:
            user_input = input("\n> ").strip()

            if user_input.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break
            elif user_input.lower() == 'help':
                print("\nCommands:")
                print("  [any text]  - Process as a task")
                print("  status      - Show system status")
                print("  briefing    - Generate executive briefing")
                print("  quit        - Exit")
            elif user_input.lower() == 'status':
                show_system_status()
            elif user_input.lower() == 'briefing':
                print(" generating briefing...")
                briefing_agent = ExecutiveBriefingAgent(task_processor.logger, task_processor.file_manager)
                report = briefing_agent.get_briefing_report()
                print("\n" + report)
            elif user_input:
                # Process as a task
                result = task_processor.process_new_task(user_input)
                print(f"  Task processed: {result.get('status', 'unknown')}")
                if result.get('status') == 'success':
                    print(f"  ID: {result.get('task_id', 'unknown')}")
                    print(f"  Priority: {result.get('priority', 'unknown')}")
                    print(f"  Folder: {result.get('folder_path', 'unknown')}")
            else:
                print("Please enter a task or command (type 'help' for options)")

        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {str(e)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Personal AI Employee System")
    parser.add_argument("task", nargs="?", help="Task to process")
    parser.add_argument("--status", action="store_true", help="Show system status")
    parser.add_argument("--interactive", "-i", action="store_true", help="Run in interactive mode")
    parser.add_argument("--briefing", action="store_true", help="Generate executive briefing")

    args = parser.parse_args()

    if args.interactive:
        interactive_mode()
    elif args.status:
        show_system_status()
    elif args.briefing:
        task_processor = TaskProcessor()
        briefing_agent = ExecutiveBriefingAgent(task_processor.logger, task_processor.file_manager)
        report = briefing_agent.get_briefing_report()
        print(report)
    elif args.task:
        process_task_cli(args.task)
    else:
        # Run default operation
        main()