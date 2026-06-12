#!/usr/bin/env python3
"""
Sales AI Agent - Main Entry Point

A voice-enabled AI sales representative that:
- Listens to customer questions via microphone
- Responds with natural speech
- Streams text responses in real-time
- Uses PDF/DOCX documents as knowledge base

Usage:
    python main.py              # Run with audio (default)
    python main.py --text-only  # Run in text mode
    python main.py --help       # Show help
"""

import sys
import argparse
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()


def print_banner():
    """Print the application banner."""
    banner = """
╔═══════════════════════════════════════════════════════════╗
║           🎙️  SALES AI AGENT  🎙️                          ║
║                                                           ║
║   Voice-enabled AI Sales Representative                   ║
║   - Speaks and listens via microphone                     ║
║   - Streams responses in real-time                        ║
║   - Uses your documents as knowledge base                 ║
╚═══════════════════════════════════════════════════════════╝
    """
    console.print(banner, style="bold cyan")


def print_setup_instructions():
    """Print setup instructions."""
    instructions = """
[bold yellow]Quick Setup:[/bold yellow]

1. [bold]Add your OpenAI API key:[/bold]
   Edit .env file and set OPENAI_API_KEY=your_key_here

2. [bold]Add your documents:[/bold]
   Place PDF, DOCX, or TXT files in the ./documents folder

3. [bold]Run the agent:[/bold]
   python main.py           # Audio mode
   python main.py -t        # Text mode

[bold yellow]Commands during conversation:[/bold yellow]
   /reload  - Reload documents
   /reset   - Reset conversation history
   quit     - Exit the conversation
    """
    console.print(instructions)


def check_environment() -> bool:
    """
    Check if the environment is properly configured.
    
    Returns:
        True if environment is ready
    """
    from config import Config
    
    # Check API key
    if not Config.OPENAI_API_KEY or Config.OPENAI_API_KEY == "your_openai_api_key_here":
        console.print("\n[red]⚠️  OpenAI API key not configured![/red]")
        console.print("[yellow]Please edit the .env file and add your API key.[/yellow]\n")
        return False
    
    # Check documents folder
    docs_folder = Config.DOCS_FOLDER
    if not docs_folder.exists():
        docs_folder.mkdir(parents=True, exist_ok=True)
        console.print(f"[yellow]📁 Created documents folder: {docs_folder}[/yellow]")
    
    # Check for documents
    doc_count = len(list(docs_folder.glob("*.[pP][dD][fF]")) + 
                   list(docs_folder.glob("*.[dD][oO][cC][xX]")) +
                   list(docs_folder.glob("*.[tT][xX][tT]")))
    
    if doc_count == 0:
        console.print(f"[yellow]📄 No documents found in {docs_folder}[/yellow]")
        console.print("[dim]   Add PDF, DOCX, or TXT files for product knowledge.[/dim]")
    else:
        console.print(f"[green]📄 Found {doc_count} document(s) in knowledge base[/green]")
    
    return True


def main():
    """Main entry point for the Sales AI Agent."""
    parser = argparse.ArgumentParser(
        description="Sales AI Agent - Voice-enabled AI Sales Representative",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py              Run with audio input/output
  python main.py -t           Run in text-only mode
  python main.py --setup      Show setup instructions
        """
    )
    
    parser.add_argument(
        "--text-only", "-t",
        action="store_true",
        help="Run in text-only mode (no microphone/speaker)"
    )
    
    parser.add_argument(
        "--setup", "-s",
        action="store_true",
        help="Show setup instructions"
    )
    
    parser.add_argument(
        "--check", "-c",
        action="store_true",
        help="Check environment configuration"
    )
    
    args = parser.parse_args()
    
    print_banner()
    
    if args.setup:
        print_setup_instructions()
        return
    
    if args.check or not check_environment():
        if not check_environment():
            print_setup_instructions()
            sys.exit(1)
        return
    
    # Import and run the agent
    try:
        from sales_agent import SalesAgent
        
        agent = SalesAgent()
        
        if args.text_only:
            console.print("\n[cyan]Starting in text mode...[/cyan]\n")
            agent.run_text_only()
        else:
            console.print("\n[cyan]Starting in audio mode...[/cyan]")
            console.print("[dim]Tip: Use --text-only (-t) flag for text mode[/dim]\n")
            agent.run_audio_mode()
            
    except KeyboardInterrupt:
        console.print("\n[yellow]Goodbye![/yellow]")
    except ImportError as e:
        console.print(f"\n[red]Missing dependency: {e}[/red]")
        console.print("[yellow]Run: pip install -r requirements.txt[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        sys.exit(1)


if __name__ == "__main__":
    main()
