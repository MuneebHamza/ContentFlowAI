"""ContentFlow AI - entry point.

Stage 2 version: only the dashboard shell, so we can prove the
environment works before adding real modules one by one.
"""
import streamlit as st

import config
from database import db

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
    if counts["projects"] == 0:
        st.info("No projects yet. Create your business profile, then generate your first content.")
elif page == "Business Profile":
    from modules import business_profile
    business_profile.render()
elif page == "Settings":
    st.subheader("Settings")
    st.write(f"LLM provider: **{config.LLM_PROVIDER}**")
    st.write(f"LLM model: **{config.LLM_MODEL}**")
    if config.llm_is_configured():
        st.success("API key found in .env - AI generation is ready.")
    else:
        st.warning("No API key yet. Copy .env.example to .env and add LLM_API_KEY. "
                   "The rest of the app still works.")
else:
    st.subheader(page)
    st.info("This page will be built in Stage 3, one module at a time.")
