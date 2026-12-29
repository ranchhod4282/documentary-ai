from pathlib import Path
import re

def srt_time(seconds):
    ms = int(seconds * 1000)
    h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def write_srt(scenes, path):
    cursor = 0.0
    blocks = []
    for i, scene in enumerate(scenes, 1):
        dur = max(2, float(scene.get("duration_seconds", 6)))
        text = (scene.get("subtitle") or scene.get("narration") or "").strip()
        blocks.append(f"{i}\n{srt_time(cursor)} --> {srt_time(cursor+dur)}\n{text}\n")
        cursor += dur
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text("\n".join(blocks), encoding="utf-8")
    return path
