"""
Base Watcher Class Template for all watchers in the AI Employee system.
All watchers should inherit from this class to maintain consistency.
"""

import time
import logging
from pathlib import Path
from abc import ABC, abstractmethod
import json
from datetime import datetime


class BaseWatcher(ABC):
    """
    Abstract base class for all watcher implementations.
    Watchers continuously monitor various inputs and create actionable files for Claude to process.
    """

    def __init__(self, vault_path: str, check_interval: int = 60):
        """
        Initialize the watcher

        Args:
            vault_path (str): Path to the Obsidian vault
            check_interval (int): Interval in seconds between checks
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.check_interval = check_interval
        self.logger = logging.getLogger(self.__class__.__name__)
        self.setup_logging()

    def setup_logging(self):
        """Set up logging for the watcher"""
        handler = logging.FileHandler(self.vault_path / 'logs' / f'{self.__class__.__name__}.log')
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)

    @abstractmethod
    def check_for_updates(self) -> list:
        """
        Check for new items to process

        Returns:
            list: List of new items that need processing
        """
        pass

    @abstractmethod
    def create_action_file(self, item) -> Path:
        """
        Create a markdown file in the Needs_Action folder for Claude to process

        Args:
            item: The item that needs action

        Returns:
            Path: Path to the created action file
        """
        pass

    def run(self):
        """
        Main loop for the watcher. Continuously monitors and creates action files.
        """
        self.logger.info(f'Starting {self.__class__.__name__}')
        print(f'[{datetime.now().strftime("%H:%M:%S")}] {self.__class__.__name__} started')

        while True:
            try:
                items = self.check_for_updates()
                for item in items:
                    action_file = self.create_action_file(item)
                    print(f'Created action file: {action_file.name}')

            except Exception as e:
                self.logger.error(f'Error in {self.__class__.__name__}: {e}')
                print(f'Error in {self.__class__.__name__}: {e}')

            time.sleep(self.check_interval)

    def generate_yaml_frontmatter(self, data: dict) -> str:
        """
        Generate YAML frontmatter for action files

        Args:
            data (dict): Dictionary of metadata to include

        Returns:
            str: YAML frontmatter string
        """
        yaml_str = "---\n"
        for key, value in data.items():
            if isinstance(value, datetime):
                value = value.isoformat()
            yaml_str += f"{key}: {value}\n"
        yaml_str += "---\n\n"
        return yaml_str