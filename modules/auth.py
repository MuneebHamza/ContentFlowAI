"""Sign-up / sign-in for ContentFlow.

Passwords are never stored. Only a salted PBKDF2 hash is saved,
so even someone with the database cannot read a user's password.
"""
import hashlib
import hmac
import os
import re

import streamlit as st

from database import db

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return salt.hex() + "$" + digest.hex()


def check_password(password: str, stored: str) -> bool:
    try:
        salt_hex, digest_hex = stored.split("$", 1)
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), bytes.fromhex(salt_hex), 200_000)
        return hmac.compare_digest(digest.hex(), digest_hex)
    except (ValueError, AttributeError):
        return False


def current_user() -> dict | None:
    return st.session_state.get("user")


def render_sidebar() -> None:
    """Login / sign-up forms, or the signed-in user with a logout button."""
    user = current_user()
    if user:
        st.sidebar.markdown(f"Signed in as **{user['email']}**")
        if st.sidebar.button("Log out"):
            st.session_state.pop("user", None)
            st.session_state.pop("active_profile_id", None)
            st.session_state.pop("current_project_id", None)
            st.session_state["page"] = "Home"
            st.rerun()
        return

    mode = st.sidebar.radio("Account", ["Log in", "Sign up"], horizontal=True)
    with st.sidebar.form("auth_form"):
        email = st.text_input("Email").strip().lower()
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button(mode, type="primary",
                                          use_container_width=True)
    if not submitted:
        return
    if not EMAIL_RE.match(email):
        st.sidebar.error("Please enter a valid email address.")
        return
    if len(password) < 8:
        st.sidebar.error("Password must be at least 8 characters.")
        return
    if mode == "Sign up":
        if db.get_user_by_email(email):
            st.sidebar.error("An account with this email already exists. Log in instead.")
            return
        user_id = db.create_user(email, hash_password(password))
        st.session_state["user"] = {"id": user_id, "email": email}
        st.rerun()
    else:
        record = db.get_user_by_email(email)
        if not record or not check_password(password, record["password_hash"]):
            st.sidebar.error("Email or password is incorrect.")
            return
        st.session_state["user"] = {"id": record["id"], "email": record["email"]}
        st.rerun()
