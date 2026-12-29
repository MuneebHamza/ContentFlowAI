"""ContentFlow AI - entry point.

This file only handles navigation. Each page lives in its
own module under modules/, and all data access goes through
database/db.py.
"""
import streamlit as st

import config
from database import db
from modules import auth, business_profile, content_editor, content_processor, history, home

db.init_db()

st.set_page_config(page_title="ContentFlow", page_icon="C", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"] {font-family: 'Inter', sans-serif;}
#MainMenu, footer, header {visibility: hidden;}
.block-container {padding-top: 1.6rem; max-width: 1120px;}
.masthead {display:flex; align-items:baseline; gap:1rem; border-bottom:1px solid #E3E1DA;
  padding-bottom:1rem; margin-bottom:1.8rem;}
.masthead h1 {margin:0; font-family:'Fraunces',serif; font-size:2rem; font-weight:700;
  color:#16323C; letter-spacing:-.01em;}
.masthead h1 span {color:#C08A3E;}
.masthead p {margin:0; color:#6B7280; font-size:.95rem;}
div[data-testid="stMetric"] {
  background:white; border:1px solid #E7E4DB; border-radius:12px;
  padding:1.1rem 1.2rem; box-shadow:0 1px 3px rgba(22,50,60,.05);
}
div[data-testid="stMetric"] label {color:#8A8F98; font-weight:600; letter-spacing:.04em;
  text-transform:uppercase; font-size:.72rem;}
div[data-testid="stMetricValue"] {color:#16323C; font-weight:700;}
section[data-testid="stSidebar"] {background:#16323C; border-right:none;}
section[data-testid="stSidebar"] * {color:#EDE9DF !important;}
section[data-testid="stSidebar"] .stCaption, section[data-testid="stSidebar"] small {color:#9FB3BA !important;}
section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
  background:#1F4553; border:1px solid #2C5A6B; border-radius:8px;}
section[data-testid="stSidebar"] div[role="radiogroup"] label {
  padding:.45rem .7rem; border-radius:8px; margin:.1rem 0; cursor:pointer;}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {background:#1F4553;}
.stButton > button, .stDownloadButton > button {
  border-radius:9px; font-weight:600; padding:.6rem 1.4rem; border:1px solid #1F4E5F;
  transition:all .15s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  transform:translateY(-1px); box-shadow:0 4px 12px rgba(31,78,95,.18);}
div[data-testid="stExpander"] {background:white; border-radius:12px; border:1px solid #E7E4DB;}
div[data-testid="stTextInput"] input, div[data-testid="stTextArea"] textarea,
div[data-baseweb="select"] > div {border-radius:9px !important;}
div[data-testid="stTabs"] button {font-weight:600;}
h2, h3 {color:#16323C; font-family:'Fraunces',serif;}
.hero {background:#16323C; border-radius:18px; padding:2.6rem 2.8rem; margin-bottom:2rem;
  box-shadow:0 12px 32px rgba(22,50,60,.18);}
.hero .eyebrow {color:#E3B26A; font-weight:700; letter-spacing:.16em; font-size:.75rem;}
.hero h1 {color:#FAF8F2; font-family:'Fraunces',serif; font-size:2.7rem; line-height:1.15;
  margin:.7rem 0 1rem;}
.hero p {color:#C7D3D8; font-size:1.08rem; max-width:38rem; line-height:1.6; margin:0;}
.card {background:white; border:1px solid #E7E4DB; border-radius:14px; padding:1.4rem 1.5rem;
  height:100%; box-shadow:0 1px 3px rgba(22,50,60,.05);}
.card .num {display:inline-flex; align-items:center; justify-content:center; width:2rem; height:2rem;
  border-radius:50%; background:#F3E7D3; color:#9A6B25; font-weight:700; margin-bottom:.8rem;}
.card h4 {margin:.2rem 0 .5rem; color:#16323C; font-size:1.05rem;}
.card p {color:#5A6068; font-size:.95rem; line-height:1.55; margin:0;}
.price {text-align:left;}
.price .amount {font-family:'Fraunces',serif; font-size:2rem; color:#16323C; margin:.4rem 0;}
.price.featured {border:2px solid #C08A3E; box-shadow:0 10px 28px rgba(192,138,62,.16);}
.quote {background:#F6F1E7; border-left:4px solid #C08A3E; border-radius:0 14px 14px 0;
  padding:1.6rem 2rem; font-family:'Fraunces',serif; font-size:1.2rem; color:#3A3F47; line-height:1.55;}
.quote small {display:block; margin-top:.9rem; font-family:'Inter',sans-serif;
  font-size:.85rem; color:#8A8F98;}
</style>
<div class="masthead">
  <h1>ContentFlow<span>.</span></h1>
  <p>Content studio for small businesses</p>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("### ContentFlow")
st.sidebar.caption("Content studio for small businesses")
auth.render_sidebar()
user = auth.current_user()
profiles = db.get_business_profiles(user["id"]) if user else []
if profiles:
    names = {p["id"]: p["name"] for p in profiles}
    selected_id = st.sidebar.selectbox(
        "Active business", list(names), format_func=lambda pid: names[pid])
    st.session_state["active_profile_id"] = selected_id

PAGES = ["Home", "Dashboard", "Business Profile", "Create Content",
         "Generated Content", "Content History", "Settings"]
if "page" not in st.session_state:
    st.session_state["page"] = "Home"
page = st.sidebar.radio("Navigation", PAGES, key="page")

if page == "Home":
    home.render()
elif not user:
    st.subheader("Please log in")
    st.info("Create a free account or log in from the sidebar to use "
            "ContentFlow. Your business profiles and content stay private "
            "to your account.")
elif page == "Dashboard":
    st.subheader("Dashboard")
    counts = db.dashboard_counts(user["id"])
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total projects", counts["projects"])
    col2.metric("Instagram captions", counts["captions"])
    col3.metric("LinkedIn posts", counts["linkedin"])
    col4.metric("Carousel scripts", counts["carousels"])
    projects = db.get_projects(user["id"])
    if not projects:
        st.markdown("#### How it works")
        step1, step2, step3 = st.columns(3)
        step1.markdown("**1. Add your business**\n\nSave your business profile once — name, audience and the tone you like.")
        step2.markdown("**2. Send your idea**\n\nUpload a voice note or paste an article link. Review the text before generating.")
        step3.markdown("**3. Publish**\n\nEdit the captions, post and carousel, then export or copy them to your pages.")
        st.info("Start with Business Profile in the sidebar, then Create Content.")
    else:
        st.markdown("#### Recent projects")
        st.dataframe(
            [{"Project": p["id"], "Input": p["input_type"].title(),
              "Status": p["status"].title(), "Created": p["created_at"]}
             for p in projects[:8]],
            use_container_width=True, hide_index=True)
elif page == "Business Profile":
    business_profile.render()
elif page == "Create Content":
    content_processor.render()
elif page == "Generated Content":
    content_editor.render()
elif page == "Content History":
    history.render()
elif page == "Settings":
    st.subheader("Settings")
    st.write(f"LLM provider: **{config.LLM_PROVIDER}**")
    st.write(f"LLM model: **{config.LLM_MODEL}**")
    st.write(f"Whisper model: **{config.WHISPER_MODEL}**")
    if config.LLM_PROVIDER == "demo":
        st.info("Demo mode: sample content is generated without an API key. "
                "Set LLM_PROVIDER and LLM_API_KEY in .env for real AI generation.")
    elif config.llm_is_configured():
        st.success("API key found in .env - AI generation is ready.")
    else:
        st.warning("No API key yet. Add LLM_API_KEY to .env, or set LLM_PROVIDER=demo.")

st.markdown("""
<div style="border-top:1px solid #E3E1DA; margin-top:3rem; padding-top:1rem;
            color:#8A8F98; font-size:.85rem; display:flex; justify-content:space-between;">
  <span>ContentFlow — content studio for small businesses</span>
  <span>Voice note in. Ready-to-post content out.</span>
</div>
""", unsafe_allow_html=True)
