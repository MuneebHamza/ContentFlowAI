"""Home page: the public face of ContentFlow, inside the app.

One product, one link: visitors land here, read what it does,
and move straight into the tool from the same page.
"""
import streamlit as st


def render() -> None:
    st.markdown("""
    <div style="padding:1.2rem 0 .4rem">
      <div style="color:#C08A3E;font-weight:700;letter-spacing:.14em;
                  font-size:.78rem">FOR SMALL BUSINESSES</div>
      <h1 style="font-size:2.5rem;line-height:1.18;margin:.6rem 0">
        Your next post is already in your head.<br>We just write it down.</h1>
      <p style="color:#5A6068;font-size:1.08rem;max-width:36rem">
        Send a short voice note about your product or offer — or paste an
        article link — and get Instagram captions, a LinkedIn post and a
        carousel script, ready to publish.</p>
    </div>
    """, unsafe_allow_html=True)

    def go(page_name: str) -> None:
        # Runs as a callback, before widgets are created on the next run,
        # so changing the navigation widget's state is allowed.
        st.session_state["page"] = page_name

    col_a, col_b, _ = st.columns([1, 1, 3])
    col_a.button("Start creating", type="primary", use_container_width=True,
                 on_click=go, args=("Create Content",))
    col_b.button("Add your business", use_container_width=True,
                 on_click=go, args=("Business Profile",))
    st.caption("No design skills needed. No writing block. First week free.")

    st.markdown("---")
    st.markdown("### How it works")
    step1, step2, step3 = st.columns(3)
    step1.markdown("**1. Tell us about your business**\n\nSave your profile once — "
                   "what you sell, who you sell to, and the tone you like.")
    step2.markdown("**2. Send a voice note or a link**\n\nTalk about your offer "
                   "the way you would to a customer. We do the writing.")
    step3.markdown("**3. Review, edit, publish**\n\nThree captions, a LinkedIn "
                   "post and a five-slide carousel, ready to copy to your pages.")

    st.markdown("---")
    st.markdown("### What you get, every time")
    get1, get2, get3 = st.columns(3)
    get1.markdown("**Three Instagram captions**\n\nPromotional, educational and "
                  "engaging — with hashtags and your call-to-action.")
    get2.markdown("**A LinkedIn post**\n\nProfessional but human, with a hook "
                  "and a question worth answering.")
    get3.markdown("**A five-slide carousel**\n\nHeadline, text and a visual "
                  "idea for every slide.")

    st.markdown("---")
    st.markdown("### Simple pricing")
    free, basic, business = st.columns(3)
    free.markdown("**Free**\n\n## Rs 0\n\n5 packages / month\n\n1 business profile")
    basic.markdown("**Basic**\n\n## Rs 999 / month\n\n30 packages / month\n\nExports & history")
    business.markdown("**Business**\n\n## Rs 2,499 / month\n\nUnlimited packages\n\n3 business profiles")

    st.markdown("---")
    st.markdown(
        "> I used to stare at a blank caption box for twenty minutes. Now I send "
        "a voice note while the bread is in the oven, and the post is ready "
        "before it comes out.\n>\n> — A bakery owner, ContentFlow early user")
