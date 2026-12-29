import os, requests
from pathlib import Path

def generate_voice(text, api_key, voice_id, out_path):
    if not api_key or not voice_id:
        raise ValueError("Set ELEVENLABS_API_KEY and ELEVENLABS_VOICE_ID in .env.")
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    headers = {"xi-api-key": api_key, "Content-Type": "application/json"}
    payload = {
        "text": text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {"stability": 0.48, "similarity_boost": 0.75}
    }
    r = requests.post(url, headers=headers, json=payload, timeout=120)
    r.raise_for_status()
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "wb") as f: f.write(r.content)
    return out_path
