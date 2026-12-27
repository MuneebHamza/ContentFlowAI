"""AI content generation through a configurable LLM provider.

OpenAI, Google Gemini and Groq all speak the same
OpenAI-compatible API, so switching provider is only a
change of base URL and model in the .env file:

  LLM_PROVIDER=openai  -> https://api.openai.com/v1
  LLM_PROVIDER=gemini  -> https://generativelanguage.googleapis.com/v1beta/openai/
  LLM_PROVIDER=groq    -> https://api.groq.com/openai/v1
  LLM_PROVIDER=demo    -> built-in sample content, no key needed
"""
import json

import config
from prompts.content_prompts import SYSTEM_PROMPT, build_user_prompt

PROVIDER_URLS = {
    "openai": "https://api.openai.com/v1",
    "gemini": "https://generativelanguage.googleapis.com/v1beta/openai/",
    "groq": "https://api.groq.com/openai/v1",
}


def _demo_content(profile: dict, source_text: str) -> dict:
    """Sample output so the app can be demonstrated without an API key."""
    name = profile.get("name") or "our business"
    cta = profile.get("cta") or "DM us to learn more"
    snippet = source_text.strip().split(".")[0][:120]
    return {
        "instagram_captions": [
            {"type": "promotional",
             "text": f"✨ {snippet}. At {name}, we made this for you. {cta}! #smallbusiness"},
            {"type": "educational",
             "text": f"Did you know? {snippet}. Save this post for later 📌 #tips"},
            {"type": "engaging",
             "text": f"Quick question for you 💬 {snippet} — what do you think? Tell us below!"},
        ],
        "linkedin_post": (f"{snippet}.\n\nAt {name}, this is exactly what we focus on "
                          f"every day.\n\n{cta} — we would love to hear your thoughts."),
        "carousel": [
            {"slide": 1, "headline": "Stop scrolling", "text": snippet, "visual": "Bold photo of the product"},
            {"slide": 2, "headline": "The idea", "text": "Here is what this is about.", "visual": "Simple illustration"},
            {"slide": 3, "headline": "Why it matters", "text": "The main benefit for you.", "visual": "Happy customer photo"},
            {"slide": 4, "headline": "A practical tip", "text": "One thing you can try today.", "visual": "Checklist graphic"},
            {"slide": 5, "headline": "Your turn", "text": cta, "visual": f"{name} logo and contact"},
        ],
    }


def _validate(data) -> str | None:
    """Check the AI returned the structure the UI expects."""
    if not isinstance(data, dict):
        return "The AI response was not in the expected format."
    captions = data.get("instagram_captions")
    if not isinstance(captions, list) or len(captions) != 3:
        return "The AI did not return exactly three Instagram captions."
    if not data.get("linkedin_post"):
        return "The AI did not return a LinkedIn post."
    carousel = data.get("carousel")
    if not isinstance(carousel, list) or len(carousel) != 5:
        return "The AI did not return a five-slide carousel."
    return None


def generate_content(profile: dict, source_text: str) -> tuple[dict | None, str | None]:
    """Return (generated_content, None) or (None, error_message)."""
    if not source_text or not source_text.strip():
        return None, "There is no source content to generate from yet."

    provider = (config.LLM_PROVIDER or "openai").lower()
    if provider == "demo":
        return _demo_content(profile, source_text), None

    if provider not in PROVIDER_URLS:
        return None, f"Unknown LLM_PROVIDER '{provider}'. Use openai, gemini, groq or demo."
    if not config.llm_is_configured():
        return None, ("No API key is configured. Add LLM_API_KEY to your .env file, "
                      "or set LLM_PROVIDER=demo to try the app without a key.")

    try:
        from openai import OpenAI
        client = OpenAI(api_key=config.LLM_API_KEY, base_url=PROVIDER_URLS[provider])
        response = client.chat.completions.create(
            model=config.LLM_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": build_user_prompt(profile, source_text)},
            ],
            temperature=0.7,
        )
        raw = response.choices[0].message.content or ""
    except Exception as error:
        return None, f"The AI service could not be reached ({type(error).__name__}). Check your API key, model name and internet connection."

    # Some models wrap JSON in markdown fences despite instructions.
    cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        return None, "The AI returned an invalid response. Please try generating again."

    problem = _validate(data)
    if problem:
        return None, problem + " Please try generating again."
    return data, None
