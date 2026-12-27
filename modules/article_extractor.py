"""Article extraction with Trafilatura.

Given a public article URL, returns the main text without
menus, ads and footers. It never bypasses paywalls or logins:
if a site blocks access, we return a clear error instead.
"""
import trafilatura

from utils.validators import clean_text, is_valid_url

MIN_ARTICLE_CHARS = 200


def extract_article(url: str) -> tuple[str | None, str | None]:
    """Return (text, None) on success or (None, error_message) on failure."""
    if not is_valid_url(url):
        return None, "That does not look like a valid URL. It should start with http:// or https://"

    try:
        downloaded = trafilatura.fetch_url(url.strip())
    except Exception:
        return None, "Could not reach that website. Check the URL and your internet connection."

    if not downloaded:
        return None, ("The website did not return the article. It may block automated "
                      "access or require a login. Try another article URL.")

    text = trafilatura.extract(downloaded)
    if not text or len(text.strip()) < MIN_ARTICLE_CHARS:
        return None, ("No readable article text was found on that page. "
                      "Try a direct link to an article instead of a homepage.")

    return clean_text(text), None
