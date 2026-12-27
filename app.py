"""ContentFlow AI - entry point.

This file only handles navigation. Each page lives in its
own module under modules/, and all data access goes through
database/db.py.
"""
import streamlit as st

import config
from database import db
from modules import business_profile, content_editor, content_processor, history, home

db.init_db()

st.set_page_config(page_title="ContentFlow", page_icon="C", layout="wide")

st.markdown("""
<style>
#MainMenu, footer, header {visibility: hidden;}
.block-container {padding-top: 2rem; max-width: 1080px;}
.masthead {border-bottom: 2px solid #1F4E5F; padding-bottom: 1rem; margin-bottom: 1.6rem;}
.masthead h1 {margin: 0; font-size: 1.9rem; font-weight: 700; color: #1F4E5F; letter-spacing: -.02em;}
.masthead p {margin: .35rem 0 0; color: #5A6068; font-size: 1rem;}
div[data-testid="stMetric"] {
  background: white; border: 1px solid #E3E1DA; border-top: 3px solid #1F4E5F;
  border-radius: 6px; padding: 1rem 1.1rem;
}
section[data-testid="stSidebar"] {background: #F2F0EA; border-right: 1px solid #E3E1DA;}
.stButton > button, .stDownloadButton > button {
  border-radius: 6px; font-weight: 600; padding: .55rem 1.2rem;
}
div[data-testid="stExpander"] {background: white; border-radius: 6px; border: 1px solid #E3E1DA;}
h2, h3 {color: #1F4E5F;}
</style>
<div class="masthead">
  <h1>ContentFlow</h1>
  <p>Social media content for small businesses — send a voice note or an
  article link, get posts that are ready to publish.</p>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("### ContentFlow")
st.sidebar.caption("Content studio for small businesses")
profiles = db.get_business_profiles()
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
elif page == "Dashboard":
    st.subheader("Dashboard")
    counts = db.dashboard_counts()
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total projects", counts["projects"])
    col2.metric("Instagram captions", counts["captions"])
    col3.metric("LinkedIn posts", counts["linkedin"])
    col4.metric("Carousel scripts", counts["carousels"])
    projects = db.get_projects()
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
