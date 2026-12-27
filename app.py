"""ContentFlow AI - entry point.

This file only handles navigation. Each page lives in its
own module under modules/, and all data access goes through
database/db.py.
"""
import streamlit as st

import config
from database import db
from modules import business_profile, content_editor, content_processor, history

db.init_db()

st.set_page_config(page_title="ContentFlow AI", page_icon="✨", layout="wide")

st.title("ContentFlow AI")
st.caption("Turn a voice note or an article into ready-to-post social media content.")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Business Profile", "Create Content",
     "Generated Content", "Content History", "Settings"],
)

if page == "Dashboard":
    st.subheader("Dashboard")
    counts = db.dashboard_counts()
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total projects", counts["projects"])
    col2.metric("Instagram captions", counts["captions"])
    col3.metric("LinkedIn posts", counts["linkedin"])
    col4.metric("Carousel scripts", counts["carousels"])
    projects = db.get_projects()
    if not projects:
        st.info("No projects yet. Create your business profile, then generate your first content.")
    else:
        st.markdown("**Recent projects**")
        for project in projects[:5]:
            st.write(f"#{project['id']} · {project['input_type']} · "
                     f"{project['status']} · {project['created_at']}")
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
