# ContentFlow AI — Product for Small Businesses

## What a small business actually needs
A shop owner will not install Python or run a terminal. For businesses
to use ContentFlow themselves, it must be:
1. A link they open on their phone (hosted, no installation)
2. In simple language, ideally Roman Urdu/English mix
3. Voice-note first (they talk, the app writes)
4. Ready to copy-paste into WhatsApp/Instagram
5. Cheap or free at the start

## Done now
- Multiple business profiles with an "Active business" switcher
  (one account can serve several shops, or an agency can serve clients)
- Demo mode so anyone can try without an API key
- Voice note + article input, editor, history, CSV/TXT export

## Put it online (free) — Streamlit Community Cloud
1. Push the repo to GitHub (already done: MuneebHamza/ContentFlowAI).
2. Go to share.streamlit.io and sign in with GitHub.
3. "Create app" -> choose the repo, branch main, file app.py.
4. In Advanced settings -> Secrets, add:
   LLM_PROVIDER = "gemini"
   LLM_API_KEY = "your-free-gemini-key"
   LLM_MODEL = "gemini-2.0-flash"
   (config.py reads .env locally; on Streamlit Cloud use Secrets.
   Note: faster-whisper is heavy for free hosting — voice transcription
   may be slow or unavailable there. Article mode and demo mode work.)
5. Deploy. You get a public link like contentflowai.streamlit.app
   that any business can open on a phone.

## Before charging money
- Real AI key (free Gemini/Groq tier is enough to start)
- Login per business so profiles/projects stay private
  (Streamlit has st.login with Google in newer versions)
- A database that survives restarts (hosted SQLite file is wiped on
  redeploy; move to a free hosted Postgres/Supabase later)
- Payment collection: Easypaisa/JazzCash manually at first
- Roman Urdu interface option

## Pricing idea (self-serve)
- Free: 5 generations/month, demo-quality
- Basic Rs 999/month: 30 generations, 1 business profile
- Business Rs 2,499/month: unlimited generations, 3 profiles, exports

## Honest sequence
1. Deploy free link -> share with 5-10 local businesses -> watch them use it.
2. Fix what confuses them. Add login + persistent database.
3. Charge only after businesses return on their own.
Service (done-for-you) can run in parallel for immediate income;
the product grows from what service clients ask for.
