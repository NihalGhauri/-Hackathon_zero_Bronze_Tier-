"""
Orchestrator for AI Employee

This script coordinates the various components of the AI Employee system,
including starting watchers, processing tasks, and maintaining system health.
"""

import os
import sys
import time
import logging
import subprocess
import threading
from pathlib import Path
from datetime import datetime

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('orchestrator.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class AIEmployeeOrchestrator:
    """Main orchestrator for the AI Employee system"""

    def __init__(self, vault_path="AI_Employee_Vault"):
        self.vault_path = Path(vault_path)
        self.processes = {}
        self.running = False

        # Ensure vault structure exists
        self._setup_vault_structure()

    def _setup_vault_structure(self):
        """Ensure all required directories exist in the vault"""
        directories = [
            self.vault_path / "Inbox",
            self.vault_path / "Needs_Action",
            self.vault_path / "Done",
            self.vault_path / "Logs",
            self.vault_path / "Plans",
            self.vault_path / "Pending_Approval"
        ]

        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
            logger.info(f"Ensured directory exists: {directory}")

    def _update_dashboard(self, status_message="System operational"):
        """Update the dashboard with current status"""
        dashboard_path = self.vault_path / "Dashboard.md"

        if dashboard_path.exists():
            content = dashboard_path.read_text()

            # Update the status section
            lines = content.split('\n')
            updated_lines = []

            for line in lines:
                if line.strip().startswith('- **AI Employee:**'):
                    updated_lines.append(f'- **AI Employee:** ONLINE')
                elif line.strip().startswith('- **Last Check-in:**'):
                    updated_lines.append(f'- **Last Check-in:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
                else:
                    updated_lines.append(line)

            dashboard_path.write_text('\n'.join(updated_lines))
        else:
            # Create basic dashboard if it doesn't exist
            dashboard_content = f"""# AI Employee Dashboard

## System Status
- **AI Employee:** ONLINE
- **Last Check-in:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
- **Active Watchers:** File System Watcher

## Recent Activity
- System started: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
- Status: {status_message}

## Current Tasks
- Inbox Items: 0
- Needs Action: 0
- In Progress: 0
- Completed Today: 0
"""
            dashboard_path.write_text(dashboard_content)

    def start_filesystem_watcher(self):
        """Start the file system watcher in a separate thread"""
        def run_watcher():
            try:
                from filesystem_watcher import main as watcher_main
                logger.info("Starting file system watcher...")
                watcher_main()
            except ImportError:
                # If we can't import directly, try running as subprocess
                logger.info("Starting file system watcher as subprocess...")
                subprocess.run([sys.executable, "filesystem_watcher.py"])
            except Exception as e:
                logger.error(f"Error in file system watcher: {e}")

        watcher_thread = threading.Thread(target=run_watcher, daemon=True)
        watcher_thread.start()
        self.processes['filesystem_watcher'] = watcher_thread

        logger.info("File system watcher started")

    def process_needs_action(self):
        """Process files in the Needs_Action folder"""
        needs_action_dir = self.vault_path / "Needs_Action"

        action_files = list(needs_action_dir.glob("*.md"))
        if action_files:
            logger.info(f"Found {len(action_files)} files needing action")

            for action_file in action_files:
                logger.info(f"Processing action file: {action_file.name}")

                # For Bronze Tier, we'll just log that we found the file
                # In a real implementation, this would trigger Claude Code processing
                content = action_file.read_text()

                # Update dashboard with activity
                self._update_dashboard(f"Found {len(action_files)} items needing action")

                logger.info(f"Action file '{action_file.name}' has been identified for processing")

    def run_health_check(self):
        """Perform periodic health checks"""
        # Check if directories exist
        required_dirs = [
            self.vault_path / "Inbox",
            self.vault_path / "Needs_Action",
            self.vault_path / "Done"
        ]

        for dir_path in required_dirs:
            if not dir_path.exists():
                logger.warning(f"Missing required directory: {dir_path}")
                dir_path.mkdir(parents=True, exist_ok=True)

        # Update dashboard with current metrics
        inbox_count = len(list((self.vault_path / "Inbox").glob("*")))
        needs_action_count = len(list((self.vault_path / "Needs_Action").glob("*")))
        done_count = len(list((self.vault_path / "Done").glob("*")))

        dashboard_path = self.vault_path / "Dashboard.md"
        if dashboard_path.exists():
            content = dashboard_path.read_text()
            lines = content.split('\n')
            updated_lines = []

            for line in lines:
                if line.strip().startswith('- Inbox Items:'):
                    updated_lines.append(f'- Inbox Items: {inbox_count}')
                elif line.strip().startswith('- Needs Action:'):
                    updated_lines.append(f'- Needs Action: {needs_action_count}')
                elif line.strip().startswith('- Completed Today:'):
                    updated_lines.append(f'- Completed Today: {done_count}')
                else:
                    updated_lines.append(line)

            dashboard_path.write_text('\n'.join(updated_lines))

    def run_scheduler(self):
        """Run periodic tasks"""
        while self.running:
            try:
                # Process any pending action items
                self.process_needs_action()

                # Run health checks
                self.run_health_check()

                # Wait before next cycle
                time.sleep(30)  # Check every 30 seconds

            except Exception as e:
                logger.error(f"Error in scheduler: {e}")
                time.sleep(60)  # Wait longer on error

    def start(self):
        """Start the orchestrator"""
        logger.info("Starting AI Employee Orchestrator...")
        self.running = True

        # Update dashboard
        self._update_dashboard("Orchestrator starting up")

        # Start the file system watcher
        self.start_filesystem_watcher()

        # Start the scheduler in a separate thread
        scheduler_thread = threading.Thread(target=self.run_scheduler, daemon=True)
        scheduler_thread.start()
        self.processes['scheduler'] = scheduler_thread

        logger.info("AI Employee Orchestrator started successfully")
        logger.info("System components:")
        logger.info("- File System Watcher: Running")
        logger.info("- Task Processor: Running")
        logger.info("- Health Monitor: Running")

    def stop(self):
        """Stop the orchestrator"""
        logger.info("Stopping AI Employee Orchestrator...")
        self.running = False

        # Update dashboard
        self._update_dashboard("System offline")

        logger.info("AI Employee Orchestrator stopped")


def main():
    """Main entry point"""
    orchestrator = AIEmployeeOrchestrator()

    try:
        orchestrator.start()

        # Keep the main thread alive
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        logger.info("Received interrupt signal, shutting down...")
        orchestrator.stop()


if __name__ == "__main__":
    main()