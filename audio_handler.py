"""
Audio Handler Module.
Manages audio input (microphone) and output (speaker) for the AI agent.
"""

import io
import wave
import tempfile
import threading
import queue
from pathlib import Path
from typing import Optional, Callable
import numpy as np

try:
    import sounddevice as sd
    import soundfile as sf
    SOUNDDEVICE_AVAILABLE = True
except (ImportError, OSError):
    SOUNDDEVICE_AVAILABLE = False

try:
    from elevenlabs import ElevenLabs
    ELEVENLABS_AVAILABLE = True
except ImportError:
    ELEVENLABS_AVAILABLE = False

try:
    from pydub import AudioSegment
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False

from openai import OpenAI
from rich.console import Console
from config import Config

console = Console()


class AudioHandler:
    """Handles audio recording and playback for the sales AI agent."""
    
    def __init__(self, openai_client: OpenAI):
        """
        Initialize the audio handler.
        
        Args:
            openai_client: OpenAI client for speech services
        """
        self.client = openai_client
        self.sample_rate = Config.AUDIO_SAMPLE_RATE
        self.channels = Config.AUDIO_CHANNELS
        self.silence_threshold = Config.SILENCE_THRESHOLD
        self.silence_duration = Config.SILENCE_DURATION
        
        self.is_recording = False
        self.audio_queue: queue.Queue = queue.Queue()
        self.recording_thread: Optional[threading.Thread] = None
        
        # Initialize ElevenLabs client if configured
        self.elevenlabs_client = None
        if Config.use_elevenlabs() and ELEVENLABS_AVAILABLE:
            self.elevenlabs_client = ElevenLabs(api_key=Config.ELEVENLABS_API_KEY)
            console.print("[green]✓ ElevenLabs custom voice enabled[/green]")
        elif Config.use_elevenlabs() and not ELEVENLABS_AVAILABLE:
            console.print("[yellow]Warning: ElevenLabs configured but package not installed[/yellow]")
        
        if not SOUNDDEVICE_AVAILABLE:
            console.print("[yellow]Warning: sounddevice not available. Audio features will be limited.[/yellow]")
    
    def check_audio_devices(self) -> bool:
        """
        Check if audio devices are available.
        
        Returns:
            True if audio devices are available
        """
        if not SOUNDDEVICE_AVAILABLE:
            return False
            
        try:
            devices = sd.query_devices()
            input_devices = [d for d in devices if d['max_input_channels'] > 0]
            output_devices = [d for d in devices if d['max_output_channels'] > 0]
            
            if not input_devices:
                console.print("[red]No input audio devices found![/red]")
                return False
            if not output_devices:
                console.print("[red]No output audio devices found![/red]")
                return False
                
            console.print(f"[green]✓ Found {len(input_devices)} input and {len(output_devices)} output devices[/green]")
            return True
        except Exception as e:
            console.print(f"[red]Error checking audio devices: {e}[/red]")
            return False
    
    def record_audio(self, duration: Optional[float] = None, stop_on_silence: bool = True) -> Optional[bytes]:
        """
        Record audio from the microphone.
        
        Args:
            duration: Maximum recording duration in seconds (None for unlimited)
            stop_on_silence: Stop recording after detecting silence
            
        Returns:
            Recorded audio as bytes, or None if failed
        """
        if not SOUNDDEVICE_AVAILABLE:
            console.print("[red]Audio recording not available[/red]")
            return None
            
        console.print("[cyan]🎤 Recording... (speak now, pause to stop)[/cyan]")
        
        frames = []
        silence_frames = 0
        silence_frame_threshold = int(self.silence_duration * self.sample_rate / 1024)
        
        try:
            def callback(indata, frame_count, time_info, status):
                nonlocal silence_frames
                
                if status:
                    console.print(f"[yellow]Audio status: {status}[/yellow]")
                
                # Calculate RMS amplitude
                amplitude = np.sqrt(np.mean(indata**2)) * 32767
                
                if amplitude < self.silence_threshold:
                    silence_frames += 1
                else:
                    silence_frames = 0
                    
                frames.append(indata.copy())
            
            with sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype='float32',
                blocksize=1024,
                callback=callback
            ):
                # Record until silence or max duration
                elapsed = 0
                while True:
                    sd.sleep(100)
                    elapsed += 0.1
                    
                    if stop_on_silence and silence_frames > silence_frame_threshold and len(frames) > 10:
                        break
                    
                    if duration and elapsed >= duration:
                        break
            
            if not frames:
                return None
            
            # Combine frames and convert to bytes
            audio_data = np.concatenate(frames, axis=0)
            
            # Convert to 16-bit PCM
            audio_int16 = (audio_data * 32767).astype(np.int16)
            
            # Create WAV file in memory
            buffer = io.BytesIO()
            with wave.open(buffer, 'wb') as wav_file:
                wav_file.setnchannels(self.channels)
                wav_file.setsampwidth(2)  # 16-bit
                wav_file.setframerate(self.sample_rate)
                wav_file.writeframes(audio_int16.tobytes())
            
            console.print("[green]✓ Recording complete[/green]")
            return buffer.getvalue()
            
        except Exception as e:
            console.print(f"[red]Recording error: {e}[/red]")
            return None
    
    def record_audio_manual(self) -> Optional[bytes]:
        """
        Record audio with manual start/stop using Enter key.
        
        Returns:
            Recorded audio as bytes, or None if failed
        """
        if not SOUNDDEVICE_AVAILABLE:
            console.print("[red]Audio recording not available[/red]")
            return None
        
        frames = []
        self.is_recording = False
        
        def callback(indata, frame_count, time_info, status):
            if self.is_recording:
                frames.append(indata.copy())
        
        try:
            stream = sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype='float32',
                blocksize=1024,
                callback=callback
            )
            
            with stream:
                input("\n[Press ENTER to start recording...]")
                console.print("[cyan]🎤 Recording... Press ENTER to stop[/cyan]")
                self.is_recording = True
                input()
                self.is_recording = False
            
            if not frames:
                console.print("[yellow]No audio recorded[/yellow]")
                return None
            
            # Combine frames and convert to bytes
            audio_data = np.concatenate(frames, axis=0)
            
            # Convert to 16-bit PCM
            audio_int16 = (audio_data * 32767).astype(np.int16)
            
            # Create WAV file in memory
            buffer = io.BytesIO()
            with wave.open(buffer, 'wb') as wav_file:
                wav_file.setnchannels(self.channels)
                wav_file.setsampwidth(2)  # 16-bit
                wav_file.setframerate(self.sample_rate)
                wav_file.writeframes(audio_int16.tobytes())
            
            console.print("[green]✓ Recording complete[/green]")
            return buffer.getvalue()
            
        except Exception as e:
            console.print(f"[red]Recording error: {e}[/red]")
            return None
    
    def transcribe_audio(self, audio_bytes: bytes) -> Optional[str]:
        """
        Transcribe audio to text using OpenAI Whisper.
        
        Args:
            audio_bytes: Audio data as bytes
            
        Returns:
            Transcribed text, or None if failed
        """
        try:
            # Create a temporary file for the audio
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
                tmp_file.write(audio_bytes)
                tmp_path = tmp_file.name
            
            # Transcribe using OpenAI
            with open(tmp_path, 'rb') as audio_file:
                transcript = self.client.audio.transcriptions.create(
                    model=Config.OPENAI_STT_MODEL,
                    file=audio_file,
                    response_format="text"
                )
            
            # Clean up temp file
            Path(tmp_path).unlink(missing_ok=True)
            
            return transcript.strip()
            
        except Exception as e:
            console.print(f"[red]Transcription error: {e}[/red]")
            return None
    
    def text_to_speech(self, text: str) -> Optional[bytes]:
        """
        Convert text to speech using OpenAI TTS or ElevenLabs.
        
        Args:
            text: Text to convert to speech
            
        Returns:
            Audio data as bytes, or None if failed
        """
        # Use ElevenLabs if configured and available
        if self.elevenlabs_client and Config.ELEVENLABS_VOICE_ID:
            return self._elevenlabs_tts(text)
        
        # Fall back to OpenAI TTS
        return self._openai_tts(text)
    
    def _elevenlabs_tts(self, text: str) -> Optional[bytes]:
        """
        Convert text to speech using ElevenLabs (custom voice).
        
        Args:
            text: Text to convert to speech
            
        Returns:
            Audio data as bytes, or None if failed
        """
        try:
            audio_generator = self.elevenlabs_client.text_to_speech.convert(
                voice_id=Config.ELEVENLABS_VOICE_ID,
                text=text,
                model_id="eleven_multilingual_v2",
                output_format="mp3_44100_128"
            )
            
            # Collect audio chunks
            audio_data = b"".join(audio_generator)
            
            # Convert MP3 to WAV using pydub
            if PYDUB_AVAILABLE:
                mp3_buffer = io.BytesIO(audio_data)
                audio_segment = AudioSegment.from_mp3(mp3_buffer)
                wav_buffer = io.BytesIO()
                audio_segment.export(wav_buffer, format="wav")
                wav_buffer.seek(0)
                return wav_buffer.getvalue()
            else:
                # Fallback: try soundfile directly
                mp3_buffer = io.BytesIO(audio_data)
                data, sample_rate = sf.read(mp3_buffer)
                wav_buffer = io.BytesIO()
                sf.write(wav_buffer, data, sample_rate, format='WAV')
                wav_buffer.seek(0)
                return wav_buffer.getvalue()
            
        except Exception as e:
            console.print(f"[red]ElevenLabs TTS error: {e}[/red]")
            console.print("[yellow]Falling back to OpenAI TTS...[/yellow]")
            return self._openai_tts(text)
    
    def _openai_tts(self, text: str) -> Optional[bytes]:
        """
        Convert text to speech using OpenAI TTS.
        
        Args:
            text: Text to convert to speech
            
        Returns:
            Audio data as bytes, or None if failed
        """
        try:
            response = self.client.audio.speech.create(
                model=Config.OPENAI_TTS_MODEL,
                voice=Config.OPENAI_TTS_VOICE,
                input=text,
                response_format="wav"
            )
            
            return response.content
            
        except Exception as e:
            console.print(f"[red]TTS error: {e}[/red]")
            return None
    
    def play_audio(self, audio_bytes: bytes) -> bool:
        """
        Play audio through the speakers.
        
        Args:
            audio_bytes: Audio data as bytes
            
        Returns:
            True if successful
        """
        try:
            # Save to temp file and play with macOS afplay (more reliable)
            import subprocess
            import platform
            
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
                tmp_path = tmp_file.name
                tmp_file.write(audio_bytes)
            
            try:
                if platform.system() == 'Darwin':  # macOS
                    subprocess.run(['afplay', tmp_path], check=True, capture_output=True)
                else:
                    # Fallback to sounddevice for non-macOS
                    if SOUNDDEVICE_AVAILABLE:
                        buffer = io.BytesIO(audio_bytes)
                        data, sample_rate = sf.read(buffer)
                        sd.play(data, sample_rate)
                        sd.wait()
                return True
            finally:
                Path(tmp_path).unlink(missing_ok=True)
            
        except Exception as e:
            console.print(f"[red]Playback error: {e}[/red]")
            return False
    
    def speak(self, text: str) -> bool:
        """
        Convert text to speech and play it.
        
        Args:
            text: Text to speak
            
        Returns:
            True if successful
        """
        audio = self.text_to_speech(text)
        if audio:
            return self.play_audio(audio)
        return False
    
    def listen_and_transcribe(self) -> Optional[str]:
        """
        Record audio and transcribe it to text.
        
        Returns:
            Transcribed text, or None if failed
        """
        audio = self.record_audio()
        if audio:
            return self.transcribe_audio(audio)
        return None
    
    def listen_and_transcribe_manual(self) -> Optional[str]:
        """
        Record audio with manual start/stop and transcribe it to text.
        
        Returns:
            Transcribed text, or None if failed
        """
        audio = self.record_audio_manual()
        if audio:
            return self.transcribe_audio(audio)
        return None


class TextInputFallback:
    """Fallback for text input when audio is not available."""
    
    @staticmethod
    def get_input(prompt: str = "You: ") -> str:
        """Get text input from the user."""
        try:
            return input(prompt).strip()
        except (EOFError, KeyboardInterrupt):
            return ""
