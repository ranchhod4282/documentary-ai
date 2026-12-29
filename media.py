import os, requests, re
from pathlib import Path

def safe_name(s):
    return re.sub(r"[^a-zA-Z0-9_-]+", "_", s)[:60] or "scene"

def pexels_search(query, api_key, out_dir, kind="video"):
    if not api_key:
        return None
    headers = {"Authorization": api_key}
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    if kind == "video":
        url = "https://api.pexels.com/videos/search"
        params = {"query": query, "per_page": 5, "orientation": "landscape"}
        data = requests.get(url, headers=headers, params=params, timeout=45)
        data.raise_for_status()
        videos = data.json().get("videos", [])
        if not videos:
            return None
        # Prefer a medium-sized MP4, fall back to first MP4.
        candidates = []
        for v in videos:
            for f in v.get("video_files", []):
                if f.get("file_type") == "video/mp4":
                    candidates.append((f.get("width", 0), f.get("link")))
        candidates.sort(reverse=True)
        link = next((x[1] for x in candidates if x[0] <= 1920), None) or (candidates[0][1] if candidates else None)
        if not link: return None
        path = out_dir / (safe_name(query) + ".mp4")
    else:
        url = "https://api.pexels.com/v1/search"
        params = {"query": query, "per_page": 5, "orientation": "landscape"}
        data = requests.get(url, headers=headers, params=params, timeout=45)
        data.raise_for_status()
        photos = data.json().get("photos", [])
        if not photos: return None
        link = photos[0]["src"]["large"]
        path = out_dir / (safe_name(query) + ".jpg")
    if path.exists(): return str(path)
    with requests.get(link, stream=True, timeout=90) as resp:
        resp.raise_for_status()
        with open(path, "wb") as f:
            for chunk in resp.iter_content(1024 * 256):
                if chunk: f.write(chunk)
    return str(path)
