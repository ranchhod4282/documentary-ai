# Hindi Mystery Documentary AI

A starter web app that turns a topic into a researched documentary plan, scene prompts, narration, stock visuals, subtitles, and an MP4 edit.

## What it does
1. Searches sources with Tavily (optional but recommended).
2. Uses Claude to draft a fact-aware Hindi/English documentary script and scene plan.
3. Finds relevant stock photos/videos from Pexels (optional).
4. Generates Hindi narration with ElevenLabs (optional).
5. Creates SRT subtitles and assembles an MP4 with FFmpeg.

**Important:** AI-generated scenes and stock clips are illustrative, not proof or archival footage. Review all claims and sources before publishing. The app does not claim a generated reconstruction is authentic historical footage.

## Requirements
- Python 3.10+
- FFmpeg installed and available on PATH
- API keys for the services you choose:
  - Anthropic: Claude scripting
  - Tavily: web research
  - Pexels: stock photos/videos
  - ElevenLabs: narration
- You can still use the app without optional keys, but the corresponding step will be skipped.

## Setup (Windows)
1. Extract this ZIP.
2. Install Python 3.10 or newer and FFmpeg.
3. Open Command Prompt in this folder.
4. Run:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   copy .env.example .env
   ```
5. Open `.env` in Notepad and add your API keys.
6. Run:
   ```bash
   streamlit run app.py
   ```
7. Open the local address Streamlit prints (usually `http://localhost:8501`).

## Setup (macOS / Linux)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Add API keys to .env
streamlit run app.py
```

## API key notes
- Never paste API keys into public chats, screenshots, GitHub, or videos.
- Keep keys only in `.env`; this file is ignored by Git.
- API providers may charge for usage. Check pricing and usage limits before enabling them.
- Ask a parent/guardian to help with provider accounts and billing if needed.

## Current limits
- Claude creates the research-based script and scene list; Tavily supplies search results.
- Pexels supplies licensed stock media under its terms; results may not match the historical period exactly.
- ElevenLabs creates narration from the final script.
- FFmpeg assembles downloaded clips into a simple documentary draft with narration and subtitles.
- This starter does not generate bespoke AI video clips. Add a video-generation provider later if you have access and credentials.

## Project structure
```text
app.py
documentary/
  research.py
  planner.py
  media.py
  voice.py
  render.py
  subtitles.py
assets/
output/
.env.example
requirements.txt
```
