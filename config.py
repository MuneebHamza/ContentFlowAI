"""Central settings for ContentFlow AI.

All secrets and machine-specific values come from the .env file,
so no API key is ever written inside the code.
"""
import os

from dotenv import load_dotenv

load_dotenv()


def _setting(name: str, default: str) -> str:
    """Environment variable first, then Streamlit Cloud secrets."""
    value = os.getenv(name)
    if value:
        return value
    try:
        import streamlit as st
        return str(st.secrets.get(name, default))
    except Exception:
        return default


LLM_PROVIDER = _setting("LLM_PROVIDER", "demo")
LLM_API_KEY = _setting("LLM_API_KEY", "")
LLM_MODEL = _setting("LLM_MODEL", "gpt-4o-mini")
WHISPER_MODEL = _setting("WHISPER_MODEL", "base")
DATABASE_PATH = _setting("DATABASE_PATH", "contentflow.db")


def llm_is_configured() -> bool:
    """True only when an API key is present. The app must still open without one."""
    return bool(LLM_API_KEY.strip())
