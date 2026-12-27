"""Small input checks shared by modules."""
from urllib.parse import urlparse


def is_valid_url(url: str) -> bool:
    """True for a normal http/https address with a domain."""
    if not url or not url.strip():
        return False
    parsed = urlparse(url.strip())
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def clean_text(text: str) -> str:
    """Trim and collapse excessive blank lines from extracted text."""
    lines = [line.strip() for line in (text or "").splitlines()]
    cleaned, blank = [], False
    for line in lines:
        if line:
            cleaned.append(line)
            blank = False
        elif not blank:
            cleaned.append("")
            blank = True
    return "\n".join(cleaned).strip()
