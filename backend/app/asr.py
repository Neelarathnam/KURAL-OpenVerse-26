"""
ASR — Speech-to-Text module.
Replaceable module: swap the backend without touching downstream pipeline.
Default: uses openai-whisper if available, falls back to SpeechRecognition.
"""
from __future__ import annotations
from pathlib import Path
from typing import Optional


def transcribe_file(audio_path: str | Path) -> str:
    """Transcribe an audio file to text. Returns transcribed string."""
    path = Path(audio_path)
    if not path.exists():
        raise FileNotFoundError(f"Audio file not found: {path}")

    # Try whisper first
    try:
        import whisper
        model = whisper.load_model("base")
        result = model.transcribe(str(path))
        return result["text"].strip()
    except ImportError:
        pass

    # Fallback: SpeechRecognition
    try:
        import speech_recognition as sr
        recognizer = sr.Recognizer()
        with sr.AudioFile(str(path)) as source:
            audio = recognizer.record(source)
        return recognizer.recognize_google(audio)
    except ImportError:
        raise RuntimeError(
            "No ASR backend available. "
            "Install openai-whisper: pip install openai-whisper "
            "or SpeechRecognition: pip install SpeechRecognition"
        )


def transcribe_microphone(duration: int = 5) -> str:
    """Record from microphone and transcribe. Returns transcribed string."""
    try:
        import speech_recognition as sr
        recognizer = sr.Recognizer()
        with sr.Microphone() as source:
            print(f"[ASR] Listening for {duration} seconds...")
            audio = recognizer.listen(source, timeout=duration)
        return recognizer.recognize_google(audio)
    except ImportError:
        raise RuntimeError("Install SpeechRecognition: pip install SpeechRecognition pyaudio")
