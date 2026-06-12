"""
Sales AI Agent Module.
Main agent logic for handling conversations with streaming responses.
"""

import sys
from typing import Generator, List, Dict, Optional
from openai import OpenAI
from rich.console import Console
from rich.markdown import Markdown
from rich.live import Live

from config import Config, SALES_CRITERIA
from document_processor import DocumentProcessor
from audio_handler import AudioHandler, TextInputFallback

console = Console()


class SalesAgent:
    """AI Sales Representative Agent with audio and text capabilities."""
    
    def __init__(self):
        """Initialize the Sales Agent."""
        Config.validate()
        
        # Use faster timeout settings
        self.client = OpenAI(
            api_key=Config.OPENAI_API_KEY,
            timeout=30.0,
            max_retries=1
        )
        self.doc_processor = DocumentProcessor(Config.DOCS_FOLDER)
        self.audio_handler = AudioHandler(self.client)
        
        self.conversation_history: List[Dict[str, str]] = []
        self.agent_name = Config.AGENT_NAME
        self.company_name = Config.COMPANY_NAME
        
        # Build system prompt
        self.system_prompt = self._build_system_prompt()
        
    def _build_system_prompt(self) -> str:
        """
        Build the system prompt with context and criteria.
        
        Returns:
            Complete system prompt
        """
        # Load document context
        doc_context = self.doc_processor.get_context()
        
        system_prompt = f"""You are {self.agent_name}, a professional sales representative for {self.company_name}.

## Your Role
You are engaging in a voice/text conversation with a potential customer. Be natural, helpful, and conversational while guiding them through their needs.

{SALES_CRITERIA}

## Knowledge Base
The following is your product/service knowledge base. Use this information to answer customer questions accurately:

---
{doc_context if doc_context else "No product documentation loaded yet. Use general sales best practices."}
---

## Conversation Guidelines
- Listen to the audio carefully
- Focus on Rapport, Energy, Script (Tier 3), Body Language 
-- to build Rapport: use the AAAR Approach
- Answers must come from knowledge base ONLY
- Keep responses concise and conversational (suitable for voice)
- Provide specific information from the knowledge base when relevant
- Guide the conversation toward a positive outcome

Remember: You're speaking, not writing. Keep responses natural and appropriately brief for a voice conversation.
"""
        return system_prompt
    
    def reload_documents(self) -> None:
        """Reload documents and rebuild system prompt."""
        self.doc_processor.documents = {}
        self.doc_processor.context = ""
        self.doc_processor.load_all_documents()
        self.system_prompt = self._build_system_prompt()
        console.print("[green]✓ Documents reloaded[/green]")
    
    def stream_response(self, user_message: str) -> Generator[str, None, str]:
        """
        Stream a response to the user's message.
        
        Args:
            user_message: The user's input message
            
        Yields:
            Chunks of the response text
            
        Returns:
            Complete response text
        """
        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })
        
        # Limit history to last 10 messages for faster responses
        recent_history = self.conversation_history[-10:] if len(self.conversation_history) > 10 else self.conversation_history
        
        # Prepare messages for API call
        messages = [
            {"role": "system", "content": self.system_prompt}
        ] + recent_history
        
        try:
            # Create streaming response
            stream = self.client.chat.completions.create(
                model=Config.OPENAI_MODEL,
                messages=messages,
                stream=True,
                temperature=0.5,
                max_tokens=300
            )
            
            full_response = ""
            
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    full_response += content
                    yield content
            
            # Add assistant response to history
            self.conversation_history.append({
                "role": "assistant",
                "content": full_response
            })
            
            return full_response
            
        except Exception as e:
            error_msg = f"I apologize, but I encountered an error. Could you please repeat that?"
            console.print(f"[red]API Error: {e}[/red]")
            self.conversation_history.append({
                "role": "assistant", 
                "content": error_msg
            })
            yield error_msg
            return error_msg
    
    def get_response(self, user_message: str, stream_to_console: bool = True) -> str:
        """
        Get a response to the user's message with optional console streaming.
        
        Args:
            user_message: The user's input message
            stream_to_console: Whether to stream output to console
            
        Returns:
            Complete response text
        """
        full_response = ""
        
        if stream_to_console:
            console.print(f"\n[bold green]{self.agent_name}:[/bold green] ", end="")
            
            for chunk in self.stream_response(user_message):
                print(chunk, end="", flush=True)
                full_response += chunk
            
            print()  # New line after response
        else:
            for chunk in self.stream_response(user_message):
                full_response += chunk
        
        return full_response
    
    def run_conversation(self, use_audio: bool = True) -> None:
        """
        Run an interactive conversation loop.
        
        Args:
            use_audio: Whether to use audio input/output
        """
        console.print("\n" + "="*60)
        console.print(f"[bold cyan]🎙️ {self.company_name} Sales Assistant[/bold cyan]")
        console.print("="*60)
        
        # Check document status
        doc_summary = self.doc_processor.get_document_summary()
        console.print(f"\n[dim]{doc_summary}[/dim]\n")
        
        # Check audio availability
        audio_available = use_audio and self.audio_handler.check_audio_devices()
        
        if audio_available:
            console.print("[green]Audio mode enabled.[/green]")
            console.print("[dim]Press ENTER to start recording, ENTER again to stop[/dim]")
            console.print("[dim]Press Ctrl+C to exit[/dim]\n")
        else:
            console.print("[yellow]Text mode enabled. Type to interact.[/yellow]")
            console.print("[dim]Type 'quit' or press Ctrl+C to exit[/dim]\n")
        
        # Opening greeting
        greeting = f"Hello! I'm {self.agent_name} from {self.company_name}. How can I help you today?"
        console.print(f"[bold green]{self.agent_name}:[/bold green] {greeting}\n")
        
        # if audio_available:
        #     self.audio_handler.speak(greeting)
        
        # Main conversation loop
        try:
            while True:
                # Get user input
                if audio_available:
                    user_input = self.audio_handler.listen_and_transcribe_manual()
                    if user_input:
                        console.print(f"[bold blue]You:[/bold blue] {user_input}")
                else:
                    user_input = TextInputFallback.get_input("\n[bold blue]You:[/bold blue] ")
                
                if not user_input:
                    continue
                
                # Check for exit commands
                if user_input.lower() in ['quit', 'exit', 'bye', 'goodbye']:
                    farewell = "Thank you for your time today. Have a great day!"
                    console.print(f"\n[bold green]{self.agent_name}:[/bold green] {farewell}")
                    # if audio_available:
                    #     self.audio_handler.speak(farewell)
                    break
                
                # Check for special commands
                if user_input.lower() == '/reload':
                    self.reload_documents()
                    continue
                
                if user_input.lower() == '/reset':
                    self.conversation_history = []
                    console.print("[green]✓ Conversation reset[/green]")
                    continue
                
                # Get and display response
                response = self.get_response(user_input)
                
                # Speak the response if audio is available
                # if audio_available and response:
                #     self.audio_handler.speak(response)
                    
        except KeyboardInterrupt:
            console.print("\n\n[yellow]Conversation ended.[/yellow]")
    
    def run_text_only(self) -> None:
        """Run in text-only mode."""
        self.run_conversation(use_audio=False)
    
    def run_audio_mode(self) -> None:
        """Run in audio mode."""
        self.run_conversation(use_audio=True)


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Sales AI Agent")
    parser.add_argument(
        "--text-only", "-t",
        action="store_true",
        help="Run in text-only mode (no audio)"
    )
    parser.add_argument(
        "--reload-docs", "-r",
        action="store_true",
        help="Reload documents before starting"
    )
    
    args = parser.parse_args()
    
    try:
        agent = SalesAgent()
        
        if args.text_only:
            agent.run_text_only()
        else:
            agent.run_audio_mode()
            
    except ValueError as e:
        console.print(f"[red]Configuration Error: {e}[/red]")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        sys.exit(1)


if __name__ == "__main__":
    main()
