"""Central settings for ContentFlow AI.

All secrets and machine-specific values come from the .env file,
so no API key is ever written inside the code.
"""
import os

from dotenv import load_dotenv

load_dotenv()

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base")
DATABASE_PATH = os.getenv("DATABASE_PATH", "contentflow.db")


def llm_is_configured() -> bool:
    """True only when an API key is present. The app must still open without one."""
    return bool(LLM_API_KEY.strip())
