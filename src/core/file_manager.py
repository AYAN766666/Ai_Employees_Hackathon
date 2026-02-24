"""
File management system to handle folder-based task governance
"""
import os
import json
import shutil
from datetime import datetime
from typing import Optional, Dict, Any
from pathlib import Path
import uuid

from src.models.task import Task


class FileManager:
    """
    Handles file-based task management and folder transitions as specified in the constitution
    """

    def __init__(self):
        self.root_path = Path.cwd()
        self.folders = {
            'needs_action': self.root_path / 'Needs_Action',
            'plans': self.root_path / 'Plans',
            'pending_approval': self.root_path / 'Pending_Approval',
            'approved': self.root_path / 'Approved',
            'done': self.root_path / 'Done',
            'logs': self.root_path / 'logs',
            'briefings': self.root_path / 'Briefings',
            'scheduled': self.root_path / 'Scheduled'
        }

        # Create all required folders if they don't exist
        for folder_path in self.folders.values():
            folder_path.mkdir(exist_ok=True)

    def create_task_file(self, task: Task, folder: str = 'needs_action') -> str:
        """
        Create a task file in the specified folder
        """
        folder_path = self.folders[folder]
        task_filename = f"task_{task.task_id}.json"
        task_file_path = folder_path / task_filename

        # Serialize task to dict and write to file
        task_dict = task.model_dump()
        task_dict['task_id'] = task.task_id  # Ensure task_id is properly set

        with open(task_file_path, 'w', encoding='utf-8') as f:
            json.dump(task_dict, f, indent=2, default=str)

        return str(task_file_path)

    def create_approval_file(self, content: str, task_id: str = None, file_type: str = "approval") -> str:
        """
        Create an approval request file in markdown format with YAML frontmatter
        """
        if not task_id:
            task_id = f"approval_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"

        # Create markdown file with YAML frontmatter
        folder_path = self.folders['pending_approval']
        filename = f"{file_type}_{task_id}.md"
        file_path = folder_path / filename

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)

        return str(file_path)

    def create_scheduled_file(self, content: str, task_id: str = None) -> str:
        """
        Create a scheduled task file in markdown format with YAML frontmatter
        """
        if not task_id:
            task_id = f"schedule_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"

        # Create markdown file with YAML frontmatter
        folder_path = self.folders['scheduled']
        filename = f"schedule_{task_id}.md"
        file_path = folder_path / filename

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)

        return str(file_path)

    def read_task_file(self, task_id: str, folder: str = 'needs_action') -> Optional[Task]:
        """
        Read a task file from the specified folder
        """
        folder_path = self.folders[folder]
        task_filename = f"task_{task_id}.json"
        task_file_path = folder_path / task_filename

        if not task_file_path.exists():
            return None

        with open(task_file_path, 'r', encoding='utf-8') as f:
            task_data = json.load(f)

        # Create task from loaded data
        task = Task(**task_data)
        return task

    def read_markdown_file(self, filename: str, folder: str = 'needs_action') -> Optional[str]:
        """
        Read a markdown file from the specified folder
        """
        folder_path = self.folders[folder]
        file_path = folder_path / filename

        if not file_path.exists():
            return None

        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        return content

    def move_task_file(self, task_id: str, from_folder: str, to_folder: str) -> bool:
        """
        Move a task file from one folder to another
        """
        from_folder_path = self.folders[from_folder]
        to_folder_path = self.folders[to_folder]

        task_filename = f"task_{task_id}.json"
        from_path = from_folder_path / task_filename
        to_path = to_folder_path / task_filename

        if not from_path.exists():
            # Try markdown file if JSON doesn't exist
            task_filename = f"task_{task_id}.md"
            from_path = from_folder_path / task_filename
            to_path = to_folder_path / task_filename

            if not from_path.exists():
                return False

        try:
            shutil.move(str(from_path), str(to_path))
            return True
        except Exception as e:
            print(f"Error moving task file {task_id}: {str(e)}")
            return False

    def move_file(self, filename: str, from_folder: str, to_folder: str) -> bool:
        """
        Move a specific file from one folder to another
        """
        from_folder_path = self.folders[from_folder]
        to_folder_path = self.folders[to_folder]

        from_path = from_folder_path / filename
        to_path = to_folder_path / filename

        if not from_path.exists():
            return False

        try:
            shutil.move(str(from_path), str(to_path))
            return True
        except Exception as e:
            print(f"Error moving file {filename}: {str(e)}")
            return False

    def transition_task_state(self, task_id: str, target_folder: str, constitution_enforcer=None) -> bool:
        """
        Transition a task to a new state with validation
        """
        # Determine current folder by checking all folders
        current_folder = None
        for folder_key in self.folders.keys():
            task_path = self.get_task_path(task_id, folder_key)
            if task_path:
                current_folder = folder_key
                break

        if not current_folder:
            print(f"Task {task_id} not found in any folder")
            return False

        # Validate transition with constitution enforcer if provided
        if constitution_enforcer:
            # Read the task to validate the transition
            task = self.read_task_file(task_id, current_folder)
            if task:
                is_valid = constitution_enforcer.validate_folder_transition(
                    task, f"/{current_folder.replace('_', '-')}", f"/{target_folder.replace('_', '-')}")
                if not is_valid:
                    print(f"Invalid folder transition for task {task_id}: {current_folder} to {target_folder}")
                    return False

        # Move the task file
        return self.move_task_file(task_id, current_folder, target_folder)

    def get_task_folder_status(self, task_id: str) -> dict:
        """
        Get detailed status of a task including which folder it's in
        """
        for folder_key in self.folders.keys():
            task_path = self.get_task_path(task_id, folder_key)
            if task_path:
                return {
                    "task_id": task_id,
                    "folder": folder_key,
                    "folder_path": f"/{folder_key.replace('_', '-')}",
                    "full_path": str(task_path),
                    "exists": True,
                    "last_modified": datetime.fromtimestamp(task_path.stat().st_mtime)
                }

        return {
            "task_id": task_id,
            "folder": None,
            "folder_path": None,
            "full_path": None,
            "exists": False,
            "last_modified": None
        }

    def get_task_path(self, task_id: str, folder: str = 'needs_action') -> Optional[Path]:
        """
        Get the path of a task file without reading its content
        """
        folder_path = self.folders[folder]
        # Try JSON first
        task_filename = f"task_{task_id}.json"
        task_file_path = folder_path / task_filename

        if task_file_path.exists():
            return task_file_path

        # Try markdown
        task_filename = f"task_{task_id}.md"
        task_file_path = folder_path / task_filename

        if task_file_path.exists():
            return task_file_path

        return None

    def list_tasks_in_folder(self, folder: str) -> list:
        """
        List all task IDs in a given folder (both JSON and markdown files)
        """
        folder_path = self.folders[folder]
        # Look for both JSON and markdown task files
        json_files = list(folder_path.glob("task_*.json"))
        md_files = list(folder_path.glob("task_*.md"))

        task_ids = []

        # Process JSON files
        for task_file in json_files:
            # Extract task ID from filename (remove "task_" prefix and ".json" suffix)
            task_id = task_file.stem[5:]  # Remove "task_" prefix
            task_ids.append(task_id)

        # Process markdown files
        for task_file in md_files:
            # Extract task ID from filename (remove "task_" prefix and ".md" suffix)
            if task_file.stem.startswith('task_'):
                task_id = task_file.stem[5:]  # Remove "task_" prefix
                task_ids.append(task_id)

        return task_ids

    def list_files_in_folder(self, folder: str, extension: str = None) -> list:
        """
        List all files in a given folder, optionally filtered by extension
        """
        folder_path = self.folders[folder]

        if extension:
            pattern = f"*.{extension}"
        else:
            pattern = "*"

        files = list(folder_path.glob(pattern))
        return [f.name for f in files]

    def create_log_entry(self, log_data: Dict[str, Any], filename: str = None) -> str:
        """
        Create a log entry in the logs folder
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"log_{timestamp}_{uuid.uuid4().hex[:8]}.json"

        log_file_path = self.folders['logs'] / filename

        with open(log_file_path, 'w', encoding='utf-8') as f:
            json.dump(log_data, f, indent=2, default=str)

        return str(log_file_path)

    def create_briefing_file(self, briefing_data: Dict[str, Any], filename: str = None) -> str:
        """
        Create a briefing file in the briefings folder
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"briefing_{timestamp}.json"

        briefing_file_path = self.folders['briefings'] / filename

        with open(briefing_file_path, 'w', encoding='utf-8') as f:
            json.dump(briefing_data, f, indent=2, default=str)

        return str(briefing_file_path)

    def get_available_folders(self):
        """
        Return the list of available folders
        """
        return list(self.folders.keys())

    def get_folder_path(self, folder_name: str) -> Optional[Path]:
        """
        Get the path for a specific folder
        """
        return self.folders.get(folder_name)