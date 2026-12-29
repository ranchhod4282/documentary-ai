import subprocess, shutil
from pathlib import Path

def render_video(clips, narration_path, srt_path, output_path, aspect="16:9"):
    if not shutil.which("ffmpeg"):
        raise RuntimeError("FFmpeg not found. Install FFmpeg and add it to PATH.")
    clips = [str(x) for x in clips if x and Path(x).exists() and str(x).lower().endswith(".mp4")]
    if not clips:
        raise RuntimeError("No downloaded MP4 clips found. Add clips to assets/footage or use Pexels search.")
    out = Path(output_path); out.parent.mkdir(parents=True, exist_ok=True)
    work = out.parent / "render_parts"; work.mkdir(exist_ok=True)
    normalized = []
    for i, clip in enumerate(clips):
        part = work / f"part_{i:03}.mp4"
        vf = "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=24,format=yuv420p"
        cmd = ["ffmpeg","-y","-i",clip,"-t","7","-vf",vf,"-an","-c:v","libx264","-preset","veryfast","-crf","23",str(part)]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        normalized.append(part)
    concat = work / "concat.txt"
    concat.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in normalized), encoding="utf-8")
    silent = work / "silent.mp4"
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy",str(silent)],check=True)
    cmd = ["ffmpeg","-y","-i",str(silent)]
    if narration_path and Path(narration_path).exists():
        cmd += ["-i",str(narration_path)]
    if srt_path and Path(srt_path).exists():
        cmd += ["-vf",f"subtitles={Path(srt_path).resolve().as_posix()}"]
    if narration_path and Path(narration_path).exists():
        cmd += ["-map","0:v:0","-map","1:a:0","-shortest","-c:a","aac","-b:a","192k"]
    cmd += ["-c:v","libx264","-preset","medium","-crf","21","-pix_fmt","yuv420p",str(out)]
    subprocess.run(cmd, check=True)
    return str(out)
