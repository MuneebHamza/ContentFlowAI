# ContentFlow AI

An AI-powered social media content repurposing tool for small business
owners. Upload a voice note or paste an article URL, and get three
Instagram captions, one LinkedIn post and a five-slide carousel script,
ready to edit, approve and export.

## Tech stack
- Python + Streamlit (frontend)
- SQLite (database)
- faster-whisper (local voice transcription)
- Trafilatura (article extraction)
- Configurable LLM provider: OpenAI, Google Gemini, Groq, or demo mode
- Pandas (CSV export)

## Run it
```powershell
py -3.12 -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
streamlit run app.py
```
Then open http://localhost:8501

With `LLM_PROVIDER=demo` in `.env` the app works without an API key and
generates sample content. For real AI generation set `LLM_PROVIDER` to
`openai`, `gemini` or `groq` and add `LLM_API_KEY`.

## Structure
- `app.py` - navigation only
- `config.py` - settings from `.env`
- `database/` - SQLite schema and all queries
- `modules/` - one file per feature/page
- `prompts/` - AI prompt text
- `utils/` - shared validators/helpers
