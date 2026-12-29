"""Content History page: every saved project."""
import streamlit as st

from database import db


def render() -> None:
    st.subheader("Content History")
    projects = db.get_projects(st.session_state["user"]["id"])
    if not projects:
        st.info("No projects yet.")
        return

    for project in projects:
        title = (f"#{project['id']} · {project['input_type']} · "
                 f"{project['status']} · {project['created_at']}")
        with st.expander(title):
            st.markdown("**Source**")
            st.write(project["original_content"][:500])
            if project.get("source_url"):
                st.caption(project["source_url"])
            col_open, col_delete = st.columns(2)
            if col_open.button("Open in editor", key=f"open_{project['id']}"):
                st.session_state["current_project_id"] = project["id"]
                st.success("Opened. Switch to the Generated Content page.")
            if col_delete.button("Delete", key=f"delete_{project['id']}"):
                db.delete_project(project["id"], st.session_state["user"]["id"])
                st.rerun()
