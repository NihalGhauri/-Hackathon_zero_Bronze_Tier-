"""
File System Watcher for AI Employee

This script monitors the AI Employee vault for new files and creates action items
when new files are detected in designated drop zones.
"""

import time
import logging
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import shutil
from datetime import datetime
import json

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('watcher.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class FileSystemWatcher(FileSystemEventHandler):
    """Watches for file system changes in the vault directory"""

    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.inbox_path = self.vault_path / 'Inbox'
        self.needs_action_path = self.vault_path / 'Needs_Action'
        self.done_path = self.vault_path / 'Done'

        # Create directories if they don't exist
        self.inbox_path.mkdir(exist_ok=True)
        self.needs_action_path.mkdir(exist_ok=True)
        self.done_path.mkdir(exist_ok=True)

        # Keywords that indicate urgent action needed
        self.urgent_keywords = [
            'urgent', 'asap', 'important', 'critical', 'emergency',
            'payment', 'invoice', 'deadline', 'due', 'help', 'problem'
        ]

        logger.info(f"Initialized FileSystemWatcher for vault: {self.vault_path}")

    def on_created(self, event):
        """Handle file creation events"""
        if event.is_directory:
            return

        file_path = Path(event.src_path)
        logger.info(f"New file detected: {file_path}")

        # Skip temporary files
        if file_path.name.startswith('.') or file_path.suffix in ['.tmp', '.swp', '~']:
            logger.debug(f"Skipping temporary file: {file_path}")
            return

        # Determine if the file came from Inbox
        if self.inbox_path in file_path.parents:
            self.process_inbox_file(file_path)
        else:
            # For other files, just log them
            logger.info(f"File created in vault: {file_path}")

    def on_modified(self, event):
        """Handle file modification events"""
        if event.is_directory:
            return

        file_path = Path(event.src_path)
        logger.info(f"File modified: {file_path}")

        # Skip temporary files
        if file_path.name.startswith('.') or file_path.suffix in ['.tmp', '.swp', '~']:
            return

    def process_inbox_file(self, file_path: Path):
        """Process files that appear in the Inbox folder"""
        try:
            # Read the file content to analyze
            content = ""
            if file_path.suffix.lower() in ['.txt', '.md', '.csv']:
                try:
                    content = file_path.read_text(encoding='utf-8')
                except UnicodeDecodeError:
                    content = file_path.read_text(encoding='latin-1')

            # Check for urgent keywords
            is_urgent = any(keyword.lower() in content.lower() for keyword in self.urgent_keywords)

            # Create metadata file in Needs_Action
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            action_filename = f"ACTION_{timestamp}_{file_path.stem}.md"
            action_file_path = self.needs_action_path / action_filename

            # Create action file with metadata
            action_content = f"""---
type: file_drop
original_file: {file_path.name}
size_bytes: {file_path.stat().st_size}
detected: {datetime.now().isoformat()}
urgent: {is_urgent}
status: pending
priority: {'high' if is_urgent else 'normal'}
---

# New File Detected in Inbox

## Original File Information
- **Name:** {file_path.name}
- **Size:** {file_path.stat().st_size} bytes
- **Detected:** {datetime.now().isoformat()}

## File Content Preview
```
{content[:500]}{'...' if len(content) > 500 else ''}
```

## Urgent Keywords Found
{chr(10).join(['- ' + kw for kw in self.urgent_keywords if kw.lower() in content.lower()]) or 'None'}

## Suggested Actions
- [ ] Review file content
- [ ] Determine appropriate response
- [ ] Take necessary action
- [ ] Move to Done when completed

## Classification
- **Priority:** {'High' if is_urgent else 'Normal'}
- **Category:** File Processing

"""
            action_file_path.write_text(action_content)
            logger.info(f"Created action file: {action_file_path}")

            # Optionally copy the original file to Needs_Action for reference
            if file_path.suffix.lower() != '.md':
                copied_file = self.needs_action_path / f"COPY_{timestamp}_{file_path.name}"
                shutil.copy2(file_path, copied_file)
                logger.info(f"Copied original file: {copied_file}")

        except Exception as e:
            logger.error(f"Error processing inbox file {file_path}: {str(e)}")

    def on_moved(self, event):
        """Handle file move events (useful for tracking file lifecycle)"""
        if event.is_directory:
            return

        src_path = Path(event.src_path)
        dest_path = Path(event.dest_path)

        logger.info(f"File moved: {src_path} -> {dest_path}")

        # Check if moving to Done folder
        if self.done_path in dest_path.parents:
            logger.info(f"Task completed: {dest_path.name}")
        elif self.needs_action_path in dest_path.parents:
            logger.info(f"Task moved to action queue: {dest_path.name}")


def main():
    """Main function to start the file system watcher"""
    vault_path = Path("AI_Employee_Vault")

    # Ensure vault directory exists
    vault_path.mkdir(exist_ok=True)

    # Create the event handler
    event_handler = FileSystemWatcher(str(vault_path))

    # Create observer
    observer = Observer()
    observer.schedule(event_handler, str(vault_path), recursive=True)

    logger.info(f"Starting file system watcher for: {vault_path}")
    logger.info("Press Ctrl+C to stop the watcher")

    try:
        observer.start()
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Stopping file system watcher...")
        observer.stop()

    observer.join()
    logger.info("File system watcher stopped")


if __name__ == "__main__":
    main()