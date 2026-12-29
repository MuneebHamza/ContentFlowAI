"""Generated Content page: review, edit, approve and export.

Each content type lives in its own tab and is edited
independently. Saving writes the whole JSON package back
to the project row.
"""
import streamlit as st

from database import db
from modules import export_manager


def _load_project() -> dict | None:
    project_id = st.session_state.get("current_project_id")
    if project_id:
        project = db.get_project(project_id, st.session_state["user"]["id"])
        if project:
            return project
    projects = db.get_projects(st.session_state["user"]["id"])
    return projects[0] if projects else None


def render() -> None:
    st.subheader("Generated Content")
    project = _load_project()
    if not project or not project.get("generated_content"):
        st.info("Nothing generated yet. Go to Create Content and generate your first package.")
        return

    data = project["generated_content"]
    st.caption(f"Project #{project['id']} · {project['input_type']} · status: {project['status']}")

    tab_captions, tab_linkedin, tab_carousel = st.tabs(
        ["Instagram Captions", "LinkedIn Post", "Instagram Carousel"])

    with tab_captions:
        for index, caption in enumerate(data.get("instagram_captions", [])):
            caption["text"] = st.text_area(
                f"Caption {index + 1} ({caption.get('type', '')})",
                value=caption.get("text", ""), height=110,
                key=f"caption_{project['id']}_{index}")
            st.code(caption["text"], language=None)

    with tab_linkedin:
        data["linkedin_post"] = st.text_area(
            "LinkedIn post", value=data.get("linkedin_post", ""), height=220,
            key=f"linkedin_{project['id']}")
        st.code(data["linkedin_post"], language=None)

    with tab_carousel:
        for slide in data.get("carousel", []):
            st.markdown(f"**Slide {slide.get('slide', '')}**")
            slide["headline"] = st.text_input(
                "Headline", value=slide.get("headline", ""),
                key=f"slide_h_{project['id']}_{slide.get('slide')}")
            slide["text"] = st.text_area(
                "Text", value=slide.get("text", ""), height=70,
                key=f"slide_t_{project['id']}_{slide.get('slide')}")
            slide["visual"] = st.text_input(
                "Visual idea", value=slide.get("visual", ""),
                key=f"slide_v_{project['id']}_{slide.get('slide')}")

    col_save, col_approve, col_csv, col_txt = st.columns(4)
    if col_save.button("Save edits"):
        db.update_project(project["id"], st.session_state["user"]["id"], generated_content=data)
        st.success("Edits saved.")
    if col_approve.button("Approve"):
        db.update_project(project["id"], st.session_state["user"]["id"], generated_content=data, status="approved")
        st.success("Project approved.")
    col_csv.download_button("Download CSV", export_manager.export_csv(data),
                            file_name=f"contentflow_project_{project['id']}.csv",
                            mime="text/csv")
    col_txt.download_button("Download TXT", export_manager.export_txt(data),
                            file_name=f"contentflow_project_{project['id']}.txt",
                            mime="text/plain")
