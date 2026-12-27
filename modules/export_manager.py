"""Export generated content as CSV and TXT.

Pandas builds the CSV; the TXT version is organised with
headings so it can be pasted straight into each platform.
"""
import io

import pandas as pd


def content_to_rows(generated: dict) -> list[dict]:
    """Flatten the generated JSON into simple platform/type/content rows."""
    rows = []
    for caption in generated.get("instagram_captions", []):
        rows.append({"platform": "Instagram",
                     "type": f"caption_{caption.get('type', '')}",
                     "content": caption.get("text", "")})
    if generated.get("linkedin_post"):
        rows.append({"platform": "LinkedIn", "type": "post",
                     "content": generated["linkedin_post"]})
    for slide in generated.get("carousel", []):
        rows.append({
            "platform": "Instagram",
            "type": f"carousel_slide_{slide.get('slide', '')}",
            "content": (f"{slide.get('headline', '')}\n{slide.get('text', '')}\n"
                        f"Visual: {slide.get('visual', '')}"),
        })
    return rows


def export_csv(generated: dict) -> bytes:
    frame = pd.DataFrame(content_to_rows(generated),
                         columns=["platform", "type", "content"])
    buffer = io.StringIO()
    frame.to_csv(buffer, index=False)
    return buffer.getvalue().encode("utf-8")


def export_txt(generated: dict) -> bytes:
    lines = ["CONTENTFLOW AI - GENERATED CONTENT", "=" * 40, ""]
    lines.append("INSTAGRAM CAPTIONS")
    lines.append("-" * 40)
    for caption in generated.get("instagram_captions", []):
        lines.append(f"\n[{caption.get('type', '').title()}]\n{caption.get('text', '')}")
    lines += ["", "LINKEDIN POST", "-" * 40, generated.get("linkedin_post", "")]
    lines += ["", "INSTAGRAM CAROUSEL", "-" * 40]
    for slide in generated.get("carousel", []):
        lines.append(f"\nSlide {slide.get('slide', '')}: {slide.get('headline', '')}")
        lines.append(slide.get("text", ""))
        lines.append(f"Visual idea: {slide.get('visual', '')}")
    return "\n".join(lines).encode("utf-8")
