"""Business Profile page.

The form collects everything the AI needs to write in the
business's own voice. It is saved once and reused for every
project, so the user never re-types it.
"""
import streamlit as st

from database import db

BRAND_VOICES = ["Professional", "Friendly", "Educational",
                "Persuasive", "Conversational", "Informative"]


def render() -> None:
    st.subheader("Business Profile")
    st.caption("Tell ContentFlow AI about your business once. "
               "Every generated post will use this profile.")

    profiles = db.get_business_profiles(st.session_state["user"]["id"])
    options = ["+ New business"] + [f"{p['name']} (#{p['id']})" for p in profiles]
    choice = st.selectbox("Edit an existing business or add a new one", options)
    if choice == options[0]:
        existing = {}
    else:
        existing = profiles[options.index(choice) - 1]

    with st.form("business_profile_form"):
        name = st.text_input("Business name *", value=existing.get("name", ""))
        industry = st.text_input("Industry / niche", value=existing.get("industry", ""),
                                 placeholder="e.g. Bakery, Clothing, Fitness coaching")
        description = st.text_area("Business description",
                                   value=existing.get("description", ""),
                                   placeholder="What do you sell, and what makes it special?")
        audience = st.text_input("Target audience", value=existing.get("audience", ""),
                                 placeholder="e.g. Young families in Lahore")
        brand_voice = st.selectbox(
            "Brand voice", BRAND_VOICES,
            index=BRAND_VOICES.index(existing["brand_voice"])
            if existing.get("brand_voice") in BRAND_VOICES else 1,
        )
        language = st.text_input("Preferred language", value=existing.get("language", "English"))
        objective = st.text_input("Main content objective", value=existing.get("objective", ""),
                                  placeholder="e.g. Get more orders, build trust, grow followers")
        cta = st.text_input("Preferred call-to-action", value=existing.get("cta", ""),
                            placeholder="e.g. DM us to order")
        submitted = st.form_submit_button("Save profile")

    if submitted:
        if not name.strip():
            st.error("Business name is required.")
            return
        profile = {
            "id": existing.get("id"),
            "name": name.strip(),
            "industry": industry.strip(),
            "description": description.strip(),
            "audience": audience.strip(),
            "brand_voice": brand_voice,
            "language": language.strip() or "English",
            "objective": objective.strip(),
            "cta": cta.strip(),
        }
        db.save_business_profile(profile, st.session_state["user"]["id"])
        st.success(f"Profile saved for {profile['name']}. "
                   "You can edit it here any time.")
