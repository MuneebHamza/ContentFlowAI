"""Prompt text for the AI generator.

Prompts live here, not inside the generator, so the wording
can be improved without touching the API code.
"""

SYSTEM_PROMPT = """You are an expert social media content writer for small businesses.
You turn one piece of source content into ready-to-post social media content.

Rules you must always follow:
- Stay relevant to the source content and the business profile.
- Never invent product features, prices, discounts, statistics,
  testimonials, business claims or guarantees.
- If essential information is missing, write [add detail] as a placeholder.
- Write in the business's preferred language and brand voice.
- Reply with ONLY valid JSON. No explanation, no markdown fences.
"""

JSON_STRUCTURE = """{
  "instagram_captions": [
    {"type": "promotional", "text": "..."},
    {"type": "educational", "text": "..."},
    {"type": "engaging", "text": "..."}
  ],
  "linkedin_post": "...",
  "carousel": [
    {"slide": 1, "headline": "...", "text": "...", "visual": "..."},
    {"slide": 2, "headline": "...", "text": "...", "visual": "..."},
    {"slide": 3, "headline": "...", "text": "...", "visual": "..."},
    {"slide": 4, "headline": "...", "text": "...", "visual": "..."},
    {"slide": 5, "headline": "...", "text": "...", "visual": "..."}
  ]
}"""


def build_user_prompt(profile: dict, source_text: str) -> str:
    return f"""BUSINESS PROFILE
Name: {profile.get('name', '')}
Industry: {profile.get('industry', '')}
Description: {profile.get('description', '')}
Target audience: {profile.get('audience', '')}
Brand voice: {profile.get('brand_voice', 'Friendly')}
Language: {profile.get('language', 'English')}
Content objective: {profile.get('objective', '')}
Preferred call-to-action: {profile.get('cta', '')}

SOURCE CONTENT
{source_text}

TASK
Create exactly:
1. Three Instagram captions: one promotional, one educational/informative,
   one engaging/conversational. Include relevant hashtags and the
   call-to-action where appropriate.
2. One LinkedIn post: professional but natural, with an engaging hook,
   the main idea, useful information, and a call-to-action or discussion
   question. Minimal emojis and hashtags.
3. One five-slide Instagram carousel script. Slide 1: attention opening.
   Slide 2: introduce the topic. Slide 3: important information or benefit.
   Slide 4: additional value or practical insight. Slide 5: conclusion
   and call-to-action. Each slide needs a short headline, supporting
   text and a suggested visual idea.

Reply with ONLY this JSON structure:
{JSON_STRUCTURE}
"""
