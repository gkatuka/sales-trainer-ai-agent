"""
Document Processor Module.
Handles loading and processing of PDF and DOCX files for context.
"""

import os
from pathlib import Path
from typing import List, Dict, Optional
from PyPDF2 import PdfReader
from docx import Document
from rich.console import Console

console = Console()


class DocumentProcessor:
    """Processes PDF and DOCX documents to extract text content."""
    
    def __init__(self, docs_folder: Path):
        """
        Initialize the document processor.
        
        Args:
            docs_folder: Path to the folder containing documents
        """
        self.docs_folder = Path(docs_folder)
        self.documents: Dict[str, str] = {}
        self.context: str = ""
        
    def ensure_docs_folder(self) -> None:
        """Create the documents folder if it doesn't exist."""
        self.docs_folder.mkdir(parents=True, exist_ok=True)
        
    def load_pdf(self, file_path: Path) -> str:
        """
        Extract text from a PDF file.
        
        Args:
            file_path: Path to the PDF file
            
        Returns:
            Extracted text content
        """
        try:
            reader = PdfReader(str(file_path))
            text_content = []
            
            for page_num, page in enumerate(reader.pages, 1):
                text = page.extract_text()
                if text:
                    text_content.append(f"[Page {page_num}]\n{text}")
                    
            return "\n\n".join(text_content)
        except Exception as e:
            console.print(f"[red]Error reading PDF {file_path.name}: {e}[/red]")
            return ""
    
    def load_docx(self, file_path: Path) -> str:
        """
        Extract text from a DOCX file.
        
        Args:
            file_path: Path to the DOCX file
            
        Returns:
            Extracted text content
        """
        try:
            doc = Document(str(file_path))
            paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
            return "\n\n".join(paragraphs)
        except Exception as e:
            console.print(f"[red]Error reading DOCX {file_path.name}: {e}[/red]")
            return ""
    
    def load_txt(self, file_path: Path) -> str:
        """
        Load text from a TXT file.
        
        Args:
            file_path: Path to the TXT file
            
        Returns:
            Text content
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            console.print(f"[red]Error reading TXT {file_path.name}: {e}[/red]")
            return ""
    
    def load_all_documents(self) -> Dict[str, str]:
        """
        Load all supported documents from the docs folder.
        
        Returns:
            Dictionary mapping filenames to their content
        """
        self.ensure_docs_folder()
        self.documents = {}
        
        supported_extensions = {'.pdf', '.docx', '.doc', '.txt'}
        
        if not self.docs_folder.exists():
            console.print(f"[yellow]Documents folder not found: {self.docs_folder}[/yellow]")
            return self.documents
        
        for file_path in self.docs_folder.iterdir():
            if file_path.suffix.lower() in supported_extensions:
                console.print(f"[blue]Loading: {file_path.name}[/blue]")
                
                if file_path.suffix.lower() == '.pdf':
                    content = self.load_pdf(file_path)
                elif file_path.suffix.lower() in ['.docx', '.doc']:
                    content = self.load_docx(file_path)
                elif file_path.suffix.lower() == '.txt':
                    content = self.load_txt(file_path)
                else:
                    continue
                    
                if content:
                    self.documents[file_path.name] = content
                    console.print(f"[green]✓ Loaded: {file_path.name}[/green]")
        
        return self.documents
    
    def build_context(self) -> str:
        """
        Build a combined context string from all loaded documents.
        
        Returns:
            Combined context from all documents
        """
        if not self.documents:
            self.load_all_documents()
        
        context_parts = []
        
        for filename, content in self.documents.items():
            context_parts.append(f"### Document: {filename}\n\n{content}")
        
        self.context = "\n\n---\n\n".join(context_parts)
        return self.context
    
    def get_context(self) -> str:
        """
        Get the document context, loading if necessary.
        
        Returns:
            Combined context from all documents
        """
        if not self.context:
            self.build_context()
        return self.context
    
    def add_document(self, file_path: str) -> bool:
        """
        Add a single document to the processor.
        
        Args:
            file_path: Path to the document to add
            
        Returns:
            True if successful, False otherwise
        """
        path = Path(file_path)
        
        if not path.exists():
            console.print(f"[red]File not found: {file_path}[/red]")
            return False
        
        if path.suffix.lower() == '.pdf':
            content = self.load_pdf(path)
        elif path.suffix.lower() in ['.docx', '.doc']:
            content = self.load_docx(path)
        elif path.suffix.lower() == '.txt':
            content = self.load_txt(path)
        else:
            console.print(f"[red]Unsupported file type: {path.suffix}[/red]")
            return False
        
        if content:
            self.documents[path.name] = content
            self.context = ""  # Reset context to rebuild
            return True
            
        return False
    
    def get_document_summary(self) -> str:
        """
        Get a summary of loaded documents.
        
        Returns:
            Summary string of loaded documents
        """
        if not self.documents:
            return "No documents loaded."
        
        summary_lines = ["Loaded Documents:"]
        for filename, content in self.documents.items():
            word_count = len(content.split())
            summary_lines.append(f"  - {filename} ({word_count:,} words)")
        
        return "\n".join(summary_lines)
