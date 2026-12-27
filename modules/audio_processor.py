"""Voice-note transcription with faster-whisper.

The model runs locally on the user's computer, so no API key
is needed. It is loaded lazily on first use: the app must
still open quickly, and must keep working if faster-whisper
is not installed yet.
"""
import os
import tempfile

import config
from utils.validators import clean_text

SUPPORTED_EXTENSIONS = {".mp3", ".wav", ".m4a", ".ogg", ".webm", ".flac"}

_model = None


def _load_model():
    """Load the Whisper model once and reuse it for every transcription."""
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        _model = WhisperModel(config.WHISPER_MODEL, device="cpu", compute_type="int8")
    return _model


def transcribe_audio(file_bytes: bytes, filename: str) -> tuple[str | None, str | None]:
    """Return (transcription, None) or (None, error_message)."""
    extension = os.path.splitext(filename or "")[1].lower()
    if extension not in SUPPORTED_EXTENSIONS:
        supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        return None, f"Unsupported audio file. Please upload one of: {supported}"
    if not file_bytes:
        return None, "The uploaded file is empty."

    try:
        model = _load_model()
    except ImportError:
        return None, ("Voice transcription is not installed yet. "
                      "Run: pip install faster-whisper")
    except Exception:
        return None, "The transcription model could not be loaded. Check your internet connection for the first download."

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=extension) as temp_file:
            temp_file.write(file_bytes)
            temp_path = temp_file.name
        segments, _info = model.transcribe(temp_path)
        text = " ".join(segment.text.strip() for segment in segments)
    except Exception:
        return None, "That audio could not be transcribed. Try a clearer recording."
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

    if not text.strip():
        return None, "No speech was detected in that recording."
    return clean_text(text), None
