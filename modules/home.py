"""Home page: the public face of ContentFlow, inside the app.

One product, one link: visitors land here, read what it does,
and move straight into the tool from the same page.
"""
import streamlit as st


def _card(col, number: str, title: str, text: str) -> None:
    col.markdown(
        f'<div class="card"><div class="num">{number}</div>'
        f"<h4>{title}</h4><p>{text}</p></div>",
        unsafe_allow_html=True)


def render() -> None:
    st.markdown("""
    <div class="hero">
      <div class="eyebrow">FOR SMALL BUSINESSES</div>
      <h1>Your next post is already in your head.<br>We just write it down.</h1>
      <p>Send a short voice note about your product or offer — or paste an
      article link — and get Instagram captions, a LinkedIn post and a
      carousel script, ready to publish.</p>
    </div>
    """, unsafe_allow_html=True)

    def go(page_name: str) -> None:
        # Callback: runs before widgets are created, so changing the
        # navigation widget's state is allowed.
        st.session_state["page"] = page_name

    col_a, col_b, _ = st.columns([1, 1, 3])
    col_a.button("Start creating", type="primary", use_container_width=True,
                 on_click=go, args=("Create Content",))
    col_b.button("Add your business", use_container_width=True,
                 on_click=go, args=("Business Profile",))
    st.caption("No design skills needed. No writing block. First week free.")

    st.markdown("### How it works")
    c1, c2, c3 = st.columns(3)
    _card(c1, "1", "Tell us about your business",
          "Save your profile once — what you sell, who you sell to, "
          "and the tone you like.")
    _card(c2, "2", "Send a voice note or a link",
          "Talk about your offer the way you would to a customer. "
          "We do the writing.")
    _card(c3, "3", "Review, edit, publish",
          "Three captions, a LinkedIn post and a five-slide carousel, "
          "ready to copy to your pages.")

    st.markdown("### What you get, every time")
    g1, g2, g3 = st.columns(3)
    _card(g1, "IG", "Three Instagram captions",
          "Promotional, educational and engaging — with hashtags "
          "and your call-to-action.")
    _card(g2, "in", "A LinkedIn post",
          "Professional but human, with a hook and a question "
          "worth answering.")
    _card(g3, "5", "A five-slide carousel",
          "Headline, text and a visual idea for every slide.")

    st.markdown("### Simple pricing")
    free, basic, business = st.columns(3)
    free.markdown('<div class="card price"><h4>Free</h4>'
                  '<div class="amount">Rs 0</div>'
                  "<p>5 packages / month<br>1 business profile</p></div>",
                  unsafe_allow_html=True)
    basic.markdown('<div class="card price featured"><h4>Basic</h4>'
                   '<div class="amount">Rs 999<span style="font-size:1rem">'
                   " / month</span></div>"
                   "<p>30 packages / month<br>Exports &amp; history</p></div>",
                   unsafe_allow_html=True)
    business.markdown('<div class="card price"><h4>Business</h4>'
                      '<div class="amount">Rs 2,499<span style="font-size:1rem">'
                      " / month</span></div>"
                      "<p>Unlimited packages<br>3 business profiles</p></div>",
                      unsafe_allow_html=True)

    st.markdown("### Loved by busy owners")
    st.markdown(
        '<div class="quote">I used to stare at a blank caption box for '
        "twenty minutes. Now I send a voice note while the bread is in "
        "the oven, and the post is ready before it comes out."
        "<small>— A bakery owner, ContentFlow early user</small></div>",
        unsafe_allow_html=True)
