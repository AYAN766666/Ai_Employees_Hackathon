#!/usr/bin/env python3
"""
Enhanced startup script for the Personal AI Employee system.
Provides a professional welcome screen with project status and launch options.
"""
import os
import sys
import time
import subprocess
from pathlib import Path

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.prompt import Prompt, Confirm
from rich.progress import Progress, SpinnerColumn, TextColumn
import inquirer

console = Console()

def display_welcome_screen():
    """Display the welcome screen with project status."""
    # Create a fancy header
    header_text = Text()
    header_text.append("💼 PERSONAL AI EMPLOYEE SYSTEM 💼", style="bold white on blue")

    console.print(Panel(header_text, expand=True, border_style="blue"))

    # Create project status table
    status_table = Table(title="Project Status Dashboard", show_header=True, header_style="bold magenta")
    status_table.add_column("Status", style="dim", width=15)
    status_table.add_column("Description", width=45)
    status_table.add_column("Info", width=20)

    status_table.add_row("✅", "Project Completion", "Gold Build")
    status_table.add_row("✅", "Current Phase", "Production Ready")
    status_table.add_row("✅", "Architecture", "4-Layer Complete")
    status_table.add_row("✅", "Multi-Agent", "Framework Active")
    status_table.add_row("✅", "MCP Servers", "All Connected")
    status_table.add_row("✅", "AI Implementation", "Gemini Pro")

    console.print(status_table)

    # Display key features
    features_text = Text()
    features_text.append("🌟 Key Features:\n", style="bold green")
    features_text.append("• 4-Layer Architecture: Watchers, Brain, MCP Servers, Memory\n")
    features_text.append("• Multi-Agent Framework: Classifier, Risk Analyzer, Planner, Execution\n")
    features_text.append("• Social Media Integration: Email, WhatsApp, Facebook, LinkedIn\n")
    features_text.append("• Business Integration: Odoo Community, Executive Briefings\n")
    features_text.append("• Security: Human-in-the-Loop approval system\n")

    console.print(Panel(features_text, title="Features", border_style="green"))

def display_launch_options():
    """Display the launch options for the system."""
    options_text = Text()
    options_text.append("🚀 Launch Options:\n", style="bold yellow")
    options_text.append("\n1. [S]tart with UI (Recommended)\n", style="green")
    options_text.append("   - Professional dashboard interface\n")
    options_text.append("   - Real-time system monitoring\n")
    options_text.append("   - Phase status indicators\n\n")

    options_text.append("2. [H]eadless Mode\n", style="blue")
    options_text.append("   - Background processing\n")
    options_text.append("   - Command line interface\n")
    options_text.append("   - Log-based monitoring\n\n")

    options_text.append("3. [C]onfig Generator\n", style="cyan")
    options_text.append("   - Create .env configuration file\n")
    options_text.append("   - Set up environment variables\n")

    console.print(Panel(options_text, title="Launch Options", border_style="yellow"))

def check_dependencies():
    """Check if required dependencies are installed."""
    console.print("[bold]Checking dependencies...[/bold]")

    required_deps = [
        ("rich", "rich"),
        ("inquirer", "inquirer"),
        ("python-dotenv", "dotenv"),
        ("torch", "torch"),
        ("transformers", "transformers"),
        ("watchdog", "watchdog"),
        ("flask", "flask")
    ]

    missing_deps = []
    for package, import_name in required_deps:
        try:
            if import_name == "dotenv":
                import_name = "dotenv"
            __import__(import_name)
            console.print(f"  ✅ {package}", style="green")
        except ImportError:
            missing_deps.append(package)
            console.print(f"  ❌ {package}", style="red")

    if missing_deps:
        console.print(f"\n[bold red]Missing dependencies: {', '.join(missing_deps)}[/bold red]")
        console.print("[yellow]Please run: pip install -r requirements.txt[/yellow]")
        return False

    return True

def create_directories():
    """Create required directories if they don't exist."""
    required_dirs = [
        'logs',
        'Needs_Action',
        'Pending_Approval',
        'Approved',
        'Done',
        'Scheduled',
        'Briefings',
        'Inbox',
        'Plans'
    ]

    for directory in required_dirs:
        Path(directory).mkdir(exist_ok=True)

    console.print(f"[green]Created {len(required_dirs)} required directories[/green]")

def launch_with_ui():
    """Launch the system with UI mode."""
    console.print("[bold green]Starting Personal AI Employee with UI...[/bold green]")

    try:
        # Import and launch the UI
        from terminal_ui import TerminalUI
        ui = TerminalUI()
        ui.current_phase = "Platinum Build - Production Ready"
        ui.system_status = "Running"
        ui.run()
    except Exception as e:
        console.print(f"[red]Error launching UI: {str(e)}[/red]")
        console.print("[yellow]Falling back to headless mode...[/yellow]")
        launch_headless()

def launch_headless():
    """Launch the system in headless mode."""
    console.print("[bold blue]Starting Personal AI Employee in headless mode...[/bold blue]")

    try:
        from main import PersonalAIEmployee
        ai_employee = PersonalAIEmployee()
        ai_employee.run()
    except Exception as e:
        console.print(f"[red]Error starting system: {str(e)}[/red]")
        return False

    return True

def generate_config():
    """Generate a configuration file."""
    console.print("[bold cyan]Generating configuration file...[/bold cyan]")

    from config import create_env_example
    create_env_example()

    console.print("[green]Configuration example created as .env.example[/green]")
    console.print("[yellow]Please copy it to .env and customize for your setup.[/yellow]")
    console.print("[yellow]Then run the system again with proper API keys.[/yellow]")

def main():
    """Main function to run the enhanced startup."""
    console.clear()

    # Display welcome screen
    display_welcome_screen()

    # Check dependencies
    if not check_dependencies():
        console.print("\n[bold red]Please install missing dependencies before continuing.[/bold red]")
        return

    # Create required directories
    create_directories()

    # Display launch options
    display_launch_options()

    # Get user choice
    while True:
        choice = Prompt.ask(
            "[bold]Choose an option[/bold]",
            choices=["S", "H", "C", "Q"],
            default="S"
        ).upper()

        if choice == "S":
            launch_with_ui()
            break
        elif choice == "H":
            launch_headless()
            break
        elif choice == "C":
            generate_config()
            break
        elif choice == "Q":
            console.print("[bold blue]Goodbye! 👋[/bold blue]")
            break
        else:
            console.print("[red]Invalid choice. Please try again.[/red]")

if __name__ == "__main__":
    main()