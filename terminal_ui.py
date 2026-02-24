"""
Professional Terminal UI for the Personal AI Employee system.
Provides an interactive interface with clear visual indicators of the current phase.
"""

import os
import time
import threading
import json
from datetime import datetime
from pathlib import Path
import inquirer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.layout import Layout
from rich.live import Live
from rich.align import Align
from rich.box import ROUNDED
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Prompt
import subprocess
import sys

console = Console()


class TerminalUI:
    """
    Professional Terminal UI for the Personal AI Employee system.
    """

    def __init__(self):
        self.console = Console()
        self.is_running = False
        self.current_phase = "Setup & Foundation"
        self.system_status = "Initializing..."
        self.task_count = 0
        self.approval_count = 0
        self.done_count = 0
        self.error_count = 0
        self.active_watchers = 0

    def create_main_layout(self) -> Layout:
        """Create the main layout for the UI."""
        layout = Layout()

        # Header
        layout.split_column(
            Layout(name="header", size=3),
            Layout(name="main"),
            Layout(name="footer", size=3)
        )

        # Main area
        layout["main"].split_row(
            Layout(name="left", ratio=2),
            Layout(name="right", ratio=1)
        )

        # Left side - Main content
        layout["main"]["left"].split_column(
            Layout(name="status", size=10),
            Layout(name="tasks", ratio=1)
        )

        # Right side - Quick stats
        layout["main"]["right"].split_column(
            Layout(name="stats", size=8),
            Layout(name="controls", size=6)
        )

        return layout

    def display_header(self):
        """Display the header with current phase."""
        header_text = Text()
        header_text.append("💼 Personal AI Employee ", style="bold blue on white")
        header_text.append(f" | Phase: {self.current_phase} ", style="bold yellow")
        header_text.append(f" | Status: {self.system_status}", style="bold green")

        self.console.print(Panel(header_text, box=ROUNDED, expand=True))

    def display_status_panel(self):
        """Display system status panel."""
        status_table = Table.grid(padding=(0, 1))
        status_table.add_column(style="bold")
        status_table.add_column(style="")

        status_table.add_row("📊 System Status:", self.system_status)
        status_table.add_row("⏱️  Active Watchers:", str(self.active_watchers))
        status_table.add_row("📧 Tasks Processed:", str(self.task_count))
        status_table.add_row("✅ Tasks Done:", str(self.done_count))
        status_table.add_row("📋 Pending Approval:", str(self.approval_count))
        status_table.add_row("❌ Errors:", str(self.error_count))
        status_table.add_row("🕒 Last Update:", datetime.now().strftime("%H:%M:%S"))

        return Panel(status_table, title="System Status", border_style="blue")

    def display_tasks_panel(self):
        """Display tasks panel."""
        # Read recent tasks from the system
        task_table = Table(title="Recent Tasks", show_header=True, header_style="bold magenta")
        task_table.add_column("ID", style="dim", width=10)
        task_table.add_column("Folder", width=12)
        task_table.add_column("Content", width=50)
        task_table.add_column("Status", width=10)

        # Add some sample tasks (in real implementation, read from the system)
        for i in range(min(5, self.task_count)):
            task_table.add_row(f"task_{i:03d}", "needs_action", f"Sample task {i+1}", "pending")

        return Panel(task_table, border_style="green")

    def display_stats_panel(self):
        """Display stats panel."""
        stats_table = Table.grid(padding=(0, 1))
        stats_table.add_column(style="bold")
        stats_table.add_column(style="")

        stats_table.add_row("💼 AI Employee", "Active")
        stats_table.add_row("🔄 Auto-Processing", "Enabled")
        stats_table.add_row("🔐 Approval System", "Active")
        stats_table.add_row("📋 Task Manager", "Online")
        stats_table.add_row("📧 Email MCP", "Ready")
        stats_table.add_row("💬 Social Media", "Connected")

        return Panel(stats_table, title="System Stats", border_style="yellow")

    def display_controls_panel(self):
        """Display controls panel."""
        controls_text = Text()
        controls_text.append("Commands:\n", style="bold")
        controls_text.append("  [S]tart - Start AI Employee\n", style="green")
        controls_text.append("  [P]ause - Pause processing\n", style="yellow")
        controls_text.append("  [R]eset - Reset system\n", style="red")
        controls_text.append("  [Q]uit - Exit system\n", style="blue")
        controls_text.append("\nPhase:\n", style="bold")
        controls_text.append(f"  {self.current_phase}\n", style="cyan")

        return Panel(controls_text, title="Controls", border_style="magenta")

    def update_counts(self):
        """Update task counts from the file system."""
        # Count files in each folder
        needs_action_path = Path("Needs_Action")
        pending_approval_path = Path("Pending_Approval")
        done_path = Path("Done")
        logs_path = Path("logs")

        if needs_action_path.exists():
            self.task_count = len(list(needs_action_path.glob("*.md"))) + len(list(needs_action_path.glob("*.json")))

        if pending_approval_path.exists():
            self.approval_count = len(list(pending_approval_path.glob("*.md"))) + len(list(pending_approval_path.glob("*.json")))

        if done_path.exists():
            self.done_count = len(list(done_path.glob("*.md"))) + len(list(done_path.glob("*.json")))

        if logs_path.exists():
            log_files = list(logs_path.glob("*.log"))
            # Count errors in log files (simplified)
            self.error_count = 0
            for log_file in log_files:
                with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    self.error_count += content.lower().count('error')

    def display_dashboard(self):
        """Display the main dashboard."""
        self.update_counts()

        layout = self.create_main_layout()

        # Update layout components
        layout["header"].update(self.display_header())
        layout["main"]["left"]["status"].update(self.display_status_panel())
        layout["main"]["left"]["tasks"].update(self.display_tasks_panel())
        layout["main"]["right"]["stats"].update(self.display_stats_panel())
        layout["main"]["right"]["controls"].update(self.display_controls_panel())

        self.console.print(layout)

    def run_dashboard_loop(self):
        """Main dashboard loop."""
        self.is_running = True
        while self.is_running:
            with self.console.screen():
                self.display_dashboard()
            time.sleep(2)  # Update every 2 seconds

    def run_interactive_mode(self):
        """Run the system in interactive mode."""
        self.console.clear()
        self.console.print(Panel("💼 Welcome to Personal AI Employee System", title="Personal AI Employee", expand=False))

        while True:
            self.update_counts()

            # Display current status
            self.display_header()

            # Display main content
            layout = self.create_main_layout()
            layout["main"]["left"]["status"].update(self.display_status_panel())
            layout["main"]["left"]["tasks"].update(self.display_tasks_panel())
            layout["main"]["right"]["stats"].update(self.display_stats_panel())
            layout["main"]["right"]["controls"].update(self.display_controls_panel())

            self.console.print(layout)

            # Get user command
            commands = [
                inquirer.List('command',
                             message="Select an action",
                             choices=[
                                 'Start AI Employee',
                                 'Pause Processing',
                                 'View Recent Tasks',
                                 'Check System Logs',
                                 'Change Phase',
                                 'Exit'
                             ],
                ),
            ]

            try:
                answers = inquirer.prompt(commands)
                if not answers:
                    break

                command = answers['command']

                if command == 'Start AI Employee':
                    self.start_ai_employee()
                elif command == 'Pause Processing':
                    self.pause_processing()
                elif command == 'View Recent Tasks':
                    self.view_recent_tasks()
                elif command == 'Check System Logs':
                    self.check_system_logs()
                elif command == 'Change Phase':
                    self.change_phase()
                elif command == 'Exit':
                    self.console.print("[bold red]Exiting AI Employee System...[/bold red]")
                    break

                self.console.input("\nPress Enter to continue...")
                self.console.clear()

            except KeyboardInterrupt:
                self.console.print("\n[bold red]Interrupted by user[/bold red]")
                break
            except Exception as e:
                self.console.print(f"[bold red]Error: {str(e)}[/bold red]")
                time.sleep(2)

    def start_ai_employee(self):
        """Start the AI Employee system."""
        self.system_status = "Running"
        self.console.print("[bold green]Starting AI Employee system...[/bold green]")

        # In a real implementation, this would start the actual system
        # For now, we'll simulate with a progress bar
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            transient=True,
        ) as progress:
            task = progress.add_task(description="Initializing AI Employee...", total=100)
            for i in range(100):
                progress.update(task, advance=1)
                time.sleep(0.02)

        self.console.print("[bold green]AI Employee system started successfully![/bold green]")

    def pause_processing(self):
        """Pause the AI Employee processing."""
        self.system_status = "Paused"
        self.console.print("[bold yellow]AI Employee processing paused.[/bold yellow]")

    def view_recent_tasks(self):
        """View recent tasks from the system."""
        self.console.print(Panel("📋 Recent Tasks", title="Recent Tasks", border_style="blue"))

        # Look for task files in the system
        folders_to_check = ["Needs_Action", "Pending_Approval", "Approved", "Done"]

        for folder in folders_to_check:
            folder_path = Path(folder)
            if folder_path.exists():
                files = list(folder_path.glob("*.md")) + list(folder_path.glob("*.json"))
                self.console.print(f"\n[bold]{folder}:[/bold]")
                for file in files[:5]:  # Show first 5 files
                    self.console.print(f"  • {file.name}")

    def check_system_logs(self):
        """Check system logs."""
        self.console.print(Panel("📝 System Logs", title="System Logs", border_style="yellow"))

        logs_path = Path("logs")
        if logs_path.exists():
            log_files = list(logs_path.glob("*.log"))
            for log_file in log_files:
                self.console.print(f"\n[bold]{log_file.name}:[/bold]")
                try:
                    with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
                        lines = f.readlines()
                        # Show last 10 lines
                        for line in lines[-10:]:
                            if 'ERROR' in line:
                                self.console.print(f"  [red]{line.strip()}[/red]")
                            elif 'WARNING' in line:
                                self.console.print(f"  [yellow]{line.strip()}[/yellow]")
                            else:
                                self.console.print(f"  {line.strip()}")
                except Exception as e:
                    self.console.print(f"  Error reading log: {str(e)}")
        else:
            self.console.print("[yellow]No logs directory found[/yellow]")

    def change_phase(self):
        """Change the current phase."""
        phases = [
            "Setup & Foundation",
            "Bronze Build",
            "Silver Build",
            "Gold Build",
            "Platinum Build"
        ]

        phase_choice = [
            inquirer.List('phase',
                         message="Select phase",
                         choices=phases,
            ),
        ]

        try:
            answers = inquirer.prompt(phase_choice)
            if answers:
                self.current_phase = answers['phase']
                self.console.print(f"[bold blue]Phase changed to: {self.current_phase}[/bold blue]")
        except Exception as e:
            self.console.print(f"[bold red]Error changing phase: {str(e)}[/bold red]")

    def run(self):
        """Run the terminal UI."""
        self.console.print(Panel.fit("💼 Personal AI Employee System", title="Welcome", border_style="bold blue"))

        # Ask user for mode
        mode_choice = [
            inquirer.List('mode',
                         message="Select mode of operation",
                         choices=[
                             'Interactive Dashboard (Recommended)',
                             'Simple Status View',
                             'Exit'
                         ],
            ),
        ]

        try:
            answers = inquirer.prompt(mode_choice)
            if answers:
                mode = answers['mode']

                if mode == 'Interactive Dashboard (Recommended)':
                    self.run_interactive_mode()
                elif mode == 'Simple Status View':
                    self.run_dashboard_loop()
                else:
                    self.console.print("[bold blue]Goodbye![/bold blue]")
            else:
                self.console.print("[bold blue]Goodbye![/bold blue]")

        except KeyboardInterrupt:
            self.console.print("\n[bold red]Shutting down...[/bold red]")
        except Exception as e:
            self.console.print(f"[bold red]Error running UI: {str(e)}[/bold red]")


def main():
    """Main function to run the terminal UI."""
    # Create logs directory if it doesn't exist
    os.makedirs("logs", exist_ok=True)

    # Initialize and run the UI
    ui = TerminalUI()
    ui.run()


if __name__ == "__main__":
    main()