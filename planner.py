import json, os
from anthropic import Anthropic

SYSTEM = """You are a careful documentary researcher and producer.
Return ONLY valid JSON with keys:
title, logline, research_notes, claims_to_verify, scenes.
Each scene must have: id, duration_seconds, narration, visual_prompt,
pexels_query, shot_type, ambience, subtitle.
Use the requested language. Separate evidence from legend. Never invent
sources, dates, discoveries, or certainty. If sources disagree, say so.
Visual reconstructions must be labelled as illustrative, not archival.
Aim for 6-10 scenes. Narration should be concise and suitable for voiceover."""

def make_plan(topic, language, duration_minutes, aspect_ratio, research, api_key, model):
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY is missing. Add it to .env.")
    client = Anthropic(api_key=api_key)
    source_text = "\n\n".join(
        f"TITLE: {x.get('title')}\nURL: {x.get('url')}\nNOTES: {x.get('content')}"
        for x in research
    ) or "No web research results were supplied. Mark factual claims for verification."
    prompt = f"""Topic: {topic}
Language: {language}
Target duration: {duration_minutes} minutes
Aspect ratio: {aspect_ratio}
Research results:
{source_text}

Create a documentary plan. Include URLs only from supplied research results.
Use a balanced, cinematic tone. For each scene, visual_prompt should be
a detailed image/video prompt with period, location, subject, action,
props, camera, lighting, continuity, and negative constraints."""
    msg = client.messages.create(
        model=model or "claude-3-7-sonnet-latest",
        max_tokens=7000,
        system=SYSTEM,
        messages=[{"role": "user", "content": prompt}],
    )
    raw = "".join(block.text for block in msg.content if getattr(block, "type", "") == "text")
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0]
    return json.loads(raw)
