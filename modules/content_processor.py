"""Create Content page: voice note OR article URL -> generated content.

Both inputs are normalised to plain text first, so everything
after that point (review, generation, saving) is shared code.
"""
import streamlit as st

from database import db
from modules import ai_generator, article_extractor, audio_processor


def render() -> None:
    st.subheader("Create Content")

    profile = db.get_business_profile(st.session_state.get("active_profile_id"), st.session_state["user"]["id"])
    if not profile:
        st.warning("Save your Business Profile first, so the AI writes in your voice.")
        return

    input_type = st.radio("Input type", ["Voice note", "Article URL"], horizontal=True)

    if input_type == "Voice note":
        uploaded = st.file_uploader("Upload a voice note",
                                    type=["mp3", "wav", "m4a", "ogg", "webm", "flac"])
        if uploaded and st.button("Transcribe"):
            with st.spinner("Transcribing... the first run downloads the model."):
                text, error = audio_processor.transcribe_audio(uploaded.getvalue(), uploaded.name)
            if error:
                st.error(error)
            else:
                st.session_state["source_text"] = text
                st.session_state["source_type"] = "voice"
                st.session_state["source_url"] = None
    else:
        url = st.text_input("Article URL", placeholder="https://example.com/blog/post")
        if st.button("Extract article"):
            with st.spinner("Extracting article text..."):
                text, error = article_extractor.extract_article(url)
            if error:
                st.error(error)
            else:
                st.session_state["source_text"] = text
                st.session_state["source_type"] = "article"
                st.session_state["source_url"] = url.strip()

    if st.session_state.get("source_text"):
        st.markdown("**Review and edit the source text**")
        edited = st.text_area("Source text", value=st.session_state["source_text"],
                              height=220, label_visibility="collapsed")
        st.session_state["source_text"] = edited

        if st.button("Generate content", type="primary"):
            if not edited.strip():
                st.error("The source text is empty.")
                return
            if len(edited) > 12000:
                st.error("Source text is too long. Please shorten it to about "
                         "12,000 characters and try again.")
                return
            # Daily cap protects the owner's AI quota from abuse.
            if db.generations_today(st.session_state["user"]["id"]) >= 20:
                st.error("You have reached today's limit of 20 generations. "
                         "Please try again tomorrow.")
                return
            with st.spinner("Generating captions, LinkedIn post and carousel..."):
                data, error = ai_generator.generate_content(profile, edited)
            if error:
                st.error(error)
                return
            project_id = db.save_project(
                business_id=profile["id"],
                input_type=st.session_state.get("source_type", "article"),
                original_content=edited,
                generated_content=data,
                source_url=st.session_state.get("source_url"),
            )
            st.session_state["current_project_id"] = project_id
            st.success("Content generated and saved. Open the Generated Content page to edit it.")
