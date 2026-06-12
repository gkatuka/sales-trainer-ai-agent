# 🎙️ Sales AI Agent

A voice-enabled AI sales representative that listens and responds to customer conversations via audio, streams text responses in real-time, and uses your PDF/DOCX documents as a knowledge base.

## Features

- **🎤 Voice Interaction**: Listen to customer questions via microphone and respond with natural speech
- **📝 Text Streaming**: See AI responses stream in real-time as text
- **📚 Document Context**: Load PDF, DOCX, and TXT files as your product knowledge base
- **🎯 Sales-Focused**: Built-in sales criteria and guidelines for professional conversations
- **⚙️ Configurable**: Easy configuration via environment variables

## Quick Start

### 1. Install Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### 2. Configure API Key

Edit the `.env` file and add your OpenAI API key:

```env
OPENAI_API_KEY=sk-your-actual-api-key-here
```

### 3. Add Your Documents

Place your product/service documentation in the `./documents` folder:
- PDF files (`.pdf`)
- Word documents (`.docx`)
- Text files (`.txt`)

### 4. Run the Agent

```bash
# Audio mode (microphone + speaker)
python main.py

# Text-only mode
python main.py --text-only

# Check setup
python main.py --setup
```

## Usage

### Audio Mode (Default)
- Speak into your microphone
- The agent will listen, transcribe your speech, and respond
- Responses are both displayed as text and spoken aloud
- Pause speaking for ~1.5 seconds to indicate you're done

### Text Mode
- Type your messages and press Enter
- Responses stream to the console in real-time

### Commands During Conversation
| Command | Description |
|---------|-------------|
| `/reload` | Reload documents from the folder |
| `/reset` | Clear conversation history |
| `quit` or `exit` | End the conversation |

## Configuration

### Environment Variables (`.env`)

```env
# Required
OPENAI_API_KEY=your_api_key_here

# Model Configuration (optional)
OPENAI_MODEL=gpt-4o                # Chat model
OPENAI_TTS_MODEL=tts-1             # Text-to-speech model
OPENAI_STT_MODEL=whisper-1         # Speech-to-text model
OPENAI_TTS_VOICE=alloy             # Voice: alloy, echo, fable, onyx, nova, shimmer

# Audio Settings (optional)
AUDIO_SAMPLE_RATE=16000
SILENCE_THRESHOLD=500              # Amplitude threshold for silence detection
SILENCE_DURATION=1.5               # Seconds of silence before stopping recording

# Agent Settings (optional)
AGENT_NAME=Alex                    # Your agent's name
COMPANY_NAME=Your Company          # Your company name
DOCS_FOLDER=./documents            # Path to documents folder
```

### Sales Criteria

Edit `config.py` to customize the `SALES_CRITERIA` variable with your specific:
- Communication guidelines
- Sales approach
- Key behaviors
- Things to avoid

## Project Structure

```
sales-ai-agent/
├── main.py               # Entry point
├── sales_agent.py        # Main agent logic
├── audio_handler.py      # Audio I/O handling
├── document_processor.py # PDF/DOCX processing
├── config.py             # Configuration
├── requirements.txt      # Dependencies
├── .env                  # Environment variables (edit this)
├── .env.example          # Example environment file
├── documents/            # Your knowledge base documents
│   ├── product_info.pdf
│   └── pricing.docx
└── README.md
```

## Troubleshooting

### Audio Issues

If you encounter audio problems:

1. **No microphone detected**:
   - Check system audio settings
   - Ensure microphone permissions are granted
   - Use `python main.py --text-only` as fallback

2. **PyAudio installation fails**:
   ```bash
   # macOS
   brew install portaudio
   pip install pyaudio

   # Ubuntu/Debian
   sudo apt-get install portaudio19-dev
   pip install pyaudio
   ```

### API Issues

1. **Invalid API key**: Ensure your key is correctly set in `.env`
2. **Rate limits**: OpenAI has usage limits; check your account
3. **Model access**: Make sure you have access to gpt-4o or change to gpt-3.5-turbo

### Document Loading Issues

1. **PDF not loading**: Some PDFs with complex formatting may not extract text properly
2. **DOCX errors**: Ensure files aren't corrupted or password-protected
3. **Encoding issues**: Save text files with UTF-8 encoding

## Example Conversation

```
╔═══════════════════════════════════════════════════════════╗
║           🎙️  SALES AI AGENT  🎙️                          ║
╚═══════════════════════════════════════════════════════════╝

Alex: Hello! I'm Alex from Your Company. How can I help you today?

You: I'm interested in learning about your pricing plans.

Alex: Great question! We offer three main pricing tiers designed to fit 
different business needs. Our Starter plan begins at $29/month and includes...

You: What's included in the Pro plan?

Alex: The Pro plan at $99/month includes everything in Starter, plus 
advanced analytics, priority support, and API access...
```

## License

MIT License - feel free to modify and use for your business needs.
