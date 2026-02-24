"""
File System Watcher for the AI Employee system.
Monitors file drops and creates action files for Claude to process.
"""

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pathlib import Path
import shutil
from datetime import datetime
from .base_watcher import BaseWatcher
import time


class DropFolderHandler(FileSystemEventHandler):
    """
    Handler for file system events in the drop folder.
    """
    def __init__(self, vault_path: str):
        self.needs_action = Path(vault_path) / 'Needs_Action'
        self.logger = self.setup_logger()

    def setup_logger(self):
        """Simple logger for the file system watcher"""
        import logging
        logger = logging.getLogger(self.__class__.__name__)
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        return logger

    def on_created(self, event):
        """
        Handle file creation events in the watched directory.
        """
        if event.is_directory:
            return

        source = Path(event.src_path)
        # Only handle non-markdown files (to avoid processing our own action files)
        if source.suffix.lower() != '.md':
            dest = self.needs_action / f'FILE_DROP_{source.name.replace(".", "_")}.md'
            self.create_action_file_from_drop(source, dest)
            self.logger.info(f'Created action file from drop: {dest.name}')

    def create_action_file_from_drop(self, source: Path, dest: Path):
        """
        Create an action file from a dropped file.

        Args:
            source (Path): The dropped file path
            dest (Path): The destination action file path
        """
        import os
        from datetime import datetime

        # Get file stats
        stat = source.stat()

        # Create YAML frontmatter and content
        content = f"""---
type: file_drop
original_name: {source.name}
file_path: {str(source.absolute())}
size: {stat.st_size} bytes
created: {datetime.fromtimestamp(stat.st_ctime).isoformat()}
modified: {datetime.fromtimestamp(stat.st_mtime).isoformat()}
status: pending
priority: medium
---

# New File Dropped

A new file has been dropped for processing: **{source.name}**

## File Details
- **Size**: {stat.st_size} bytes
- **Path**: {str(source.absolute())}
- **Created**: {datetime.fromtimestamp(stat.st_ctime).isoformat()}
- **Modified**: {datetime.fromtimestamp(stat.st_mtime).isoformat()}

## Suggested Actions
- [ ] Review file contents
- [ ] Determine appropriate action
- [ ] Process according to business rules
- [ ] Archive or delete original if appropriate

## Next Steps
Please review this file and determine the appropriate action based on the Company Handbook rules.
"""
        dest.write_text(content)


class FilesystemWatcher(BaseWatcher):
    """
    File System Watcher implementation that monitors a specific folder for new files.
    """
    def __init__(self, vault_path: str, watch_folder: str = None, check_interval: int = 5):
        super().__init__(vault_path, check_interval)
        self.watch_folder = Path(watch_folder) if watch_folder else self.vault_path / 'Inbox'

        # Create the watch folder if it doesn't exist
        self.watch_folder.mkdir(exist_ok=True)

        # Set up the file system observer
        self.observer = Observer()
        self.handler = DropFolderHandler(str(self.vault_path))
        self.observer.schedule(self.handler, str(self.watch_folder), recursive=False)

    def check_for_updates(self) -> list:
        """
        This method is not used for the file system watcher since we use the event handler.
        The actual monitoring is handled by the watchdog observer.
        """
        # This would be empty for a real file system watcher, but we return empty list for interface compliance
        return []

    def create_action_file(self, item) -> Path:
        """
        This method is not typically used since file creation is handled by the event handler.
        """
        pass

    def run(self):
        """
        Start the file system watcher.
        """
        self.logger.info(f'Starting {self.__class__.__name__} to monitor: {self.watch_folder}')
        print(f'[{datetime.now().strftime("%H:%M:%S")}] {self.__class__.__name__} started, monitoring: {self.watch_folder}')

        # Start the watchdog observer
        self.observer.start()

        try:
            while True:
                time.sleep(1)  # Keep the main thread alive
        except KeyboardInterrupt:
            self.observer.stop()
            print(f'\n[{datetime.now().strftime("%H:%M:%S")}] {self.__class__.__name__} stopped')

        self.observer.join()


def main():
    """
    Main function to run the filesystem watcher standalone.
    """
    import os
    from dotenv import load_dotenv

    # Load environment variables
    load_dotenv()

    # Use vault path from environment or default to current directory
    vault_path = os.getenv('VAULT_PATH', '.')

    # Create and start the watcher
    watcher = FilesystemWatcher(vault_path)
    watcher.run()


if __name__ == "__main__":
    main()