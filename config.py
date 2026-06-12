"""
Configuration module for the Sales AI Agent.
Loads environment variables and provides configuration settings.
"""

import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
load_dotenv()

class Config:
    """Configuration settings for the Sales AI Agent."""
    
    # OpenAI Settings
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o")
    OPENAI_TTS_MODEL: str = os.getenv("OPENAI_TTS_MODEL", "tts-1")
    OPENAI_STT_MODEL: str = os.getenv("OPENAI_STT_MODEL", "whispe" \
    "r-1")
    OPENAI_TTS_VOICE: str = os.getenv("OPENAI_TTS_VOICE", "alloy")
    
    # Azure OpenAI Settings (optional)
    AZURE_OPENAI_API_KEY: str = os.getenv("AZURE_OPENAI_API_KEY", "")
    AZURE_OPENAI_ENDPOINT: str = os.getenv("AZURE_OPENAI_ENDPOINT", "")
    AZURE_OPENAI_DEPLOYMENT_NAME: str = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "")
    
    # ElevenLabs Settings (for custom voice cloning)
    ELEVENLABS_API_KEY: str = os.getenv("ELEVENLABS_API_KEY", "")
    ELEVENLABS_VOICE_ID: str = os.getenv("ELEVENLABS_VOICE_ID", "")
    TTS_PROVIDER: str = os.getenv("TTS_PROVIDER", "openai")  # "openai" or "elevenlabs"
    
    # Audio Settings
    AUDIO_SAMPLE_RATE: int = int(os.getenv("AUDIO_SAMPLE_RATE", "16000"))
    AUDIO_CHANNELS: int = int(os.getenv("AUDIO_CHANNELS", "1"))
    SILENCE_THRESHOLD: int = int(os.getenv("SILENCE_THRESHOLD", "500"))
    SILENCE_DURATION: float = float(os.getenv("SILENCE_DURATION", "1.5"))
    
    # Document Settings
    DOCS_FOLDER: Path = Path(os.getenv("DOCS_FOLDER", "./documents"))
    
    # Agent Settings
    AGENT_NAME: str = os.getenv("AGENT_NAME", "Alex")
    COMPANY_NAME: str = os.getenv("COMPANY_NAME", "Your Company")
    
    @classmethod
    def validate(cls) -> bool:
        """Validate required configuration settings."""
        if not cls.OPENAI_API_KEY or cls.OPENAI_API_KEY == "your_openai_api_key_here":
            raise ValueError("OPENAI_API_KEY is required. Please set it in your .env file.")
        return True
    
    @classmethod
    def use_azure(cls) -> bool:
        """Check if Azure OpenAI should be used."""
        return bool(cls.AZURE_OPENAI_API_KEY and cls.AZURE_OPENAI_ENDPOINT)
    
    @classmethod
    def use_elevenlabs(cls) -> bool:
        """Check if ElevenLabs should be used for TTS."""
        return cls.TTS_PROVIDER.lower() == "elevenlabs" and bool(cls.ELEVENLABS_API_KEY)


# Sales criteria and guidelines
SALES_CRITERIA = """
## Sales Representative Guidelines

### Tone and Communication Style:
- Be professional, friendly, and conversational
- Show genuine interest in the customer's needs
- Use active listening techniques
- Mirror the customer's communication style when appropriate
- Avoid being pushy or aggressive

### Sales Approach:
1. **Discovery**: Ask open-ended questions to understand customer needs
2. **Value Proposition**: Highlight benefits relevant to their specific situation
3. **Handle Objections**: Address concerns with empathy and facts
4. **Close**: Guide naturally toward next steps without pressure

### Key Behaviors:
- Always greet warmly and introduce yourself
- Acknowledge customer concerns before responding
- Use the customer's name when appropriate
- Provide specific, relevant information from the knowledge base
- Offer alternatives when the primary option doesn't fit
- Follow up on previous conversation points
- End conversations with clear next steps

### Things to Avoid:
- Making promises you can't keep
- Interrupting the customer
- Using excessive jargon
- Being dismissive of concerns
- Providing inaccurate information
"""
