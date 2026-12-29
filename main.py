import asyncio
import re
from pathlib import Path

import edge_tts
from moviepy import ImageClip, AudioFileClip, concatenate_videoclips, CompositeAudioClip

BASE = Path(__file__).parent
SCRIPT_FILE = BASE / "script.txt"
IMAGES_DIR = BASE / "assets" / "images"
MUSIC_FILE = BASE / "assets" / "music" / "background.mp3"
OUTPUT_DIR = BASE / "output"
VOICE_FILE = OUTPUT_DIR / "voiceover.mp3"
SUBTITLE_FILE = OUTPUT_DIR / "subtitles.srt"
VIDEO_FILE = OUTPUT_DIR / "documentary.mp4"

VOICE = "hi-IN-MadhurNeural"  # Hindi male voice. Try hi-IN-SwaraNeural for female voice.
VIDEO_SIZE = (1920, 1080)
FPS = 24

def read_script():
    text = SCRIPT_FILE.read_text(encoding="utf-8").strip()
    if not text:
        raise ValueError("script.txt is empty. Add your Hindi documentary narration first.")
    return text

async def make_voice(text):
    communicate = edge_tts.Communicate(text, VOICE, rate="-5%", volume="+0%")
    await communicate.save(str(VOICE_FILE))

def split_sentences(text):
    parts = re.split(r'(?<=[।!?])\\s+', text.strip())
    return [p.strip() for p in parts if p.strip()]

def make_srt(sentences, total_duration):
    # Approximate subtitle timing based on sentence length.
    weights = [max(1, len(s)) for s in sentences]
    total = sum(weights)
    cursor = 0.0
    lines = []
    for i, (sentence, weight) in enumerate(zip(sentences, weights), 1):
        duration = total_duration * weight / total
        start, end = cursor, min(total_duration, cursor + duration)
        def stamp(seconds):
            ms = int(seconds * 1000)
            h, ms = divmod(ms, 3600000)
            m, ms = divmod(ms, 60000)
            s, ms = divmod(ms, 1000)
            return f"{h:02}:{m:02}:{s:02},{ms:03}"
        lines += [str(i), f"{stamp(start)} --> {stamp(end)}", sentence, ""]
        cursor = end
    SUBTITLE_FILE.write_text("\\n".join(lines), encoding="utf-8")

def make_video():
    image_paths = sorted(
        [p for p in IMAGES_DIR.iterdir()
         if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}]
    )
    if not image_paths:
        raise FileNotFoundError("Add at least one JPG/PNG/WebP image to assets/images.")

    audio = AudioFileClip(str(VOICE_FILE))
    seconds_per_image = audio.duration / len(image_paths)
    clips = []
    for path in image_paths:
        clip = (ImageClip(str(path))
                .with_duration(seconds_per_image)
                .resized(height=VIDEO_SIZE[1]))
        # Center-crop to 16:9 frame.
        w, h = clip.size
        if w < VIDEO_SIZE[0]:
            clip = clip.resized(width=VIDEO_SIZE[0])
            w, h = clip.size
        x1 = max(0, (w - VIDEO_SIZE[0]) // 2)
        y1 = max(0, (h - VIDEO_SIZE[1]) // 2)
        clip = clip.cropped(x1=x1, y1=y1,
                            x2=x1 + VIDEO_SIZE[0], y2=y1 + VIDEO_SIZE[1])
        clips.append(clip)

    video = concatenate_videoclips(clips, method="compose")
    video = video.with_audio(audio).with_duration(audio.duration)

    if MUSIC_FILE.exists():
        music = AudioFileClip(str(MUSIC_FILE)).with_volume_scaled(0.12)
        if music.duration < audio.duration:
            # Loop music to cover narration length.
            from moviepy import concatenate_audioclips
            repeats = int(audio.duration // music.duration) + 1
            music = concatenate_audioclips([music] * repeats)
        music = music.subclipped(0, audio.duration)
        mixed = CompositeAudioClip([audio, music])
        video = video.with_audio(mixed)

    video.write_videofile(
        str(VIDEO_FILE), fps=FPS, codec="libx264",
        audio_codec="aac", preset="medium"
    )
    make_srt(split_sentences(read_script()), audio.duration)
    audio.close()
    video.close()
    print(f"Done! Video: {VIDEO_FILE}")
    print(f"Subtitles: {SUBTITLE_FILE}")

async def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
    script = read_script()
    print("Creating Hindi voice-over...")
    await make_voice(script)
    print("Creating documentary video...")
    make_video()

if __name__ == "__main__":
    asyncio.run(main())
