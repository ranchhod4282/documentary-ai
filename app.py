import os, json
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv
from documentary.research import research_topic
from documentary.planner import make_plan
from documentary.media import pexels_search
from documentary.voice import generate_voice
from documentary.subtitles import write_srt
from documentary.render import render_video

load_dotenv()
BASE = Path(__file__).parent
ASSETS = BASE / "assets"
OUT = BASE / "output"
(ASSETS / "footage").mkdir(parents=True, exist_ok=True)
OUT.mkdir(exist_ok=True)

st.set_page_config(page_title="Documentary AI Studio", page_icon="🎬", layout="wide")
st.title("🎬 Documentary AI Studio")
st.caption("Research → Claude Script → Visuals → ElevenLabs Voice → Subtitles → MP4")

with st.sidebar:
    st.header("API status")
    keys = {
        "Claude": os.getenv("ANTHROPIC_API_KEY"),
        "Tavily Research": os.getenv("TAVILY_API_KEY"),
        "Pexels Media": os.getenv("PEXELS_API_KEY"),
        "ElevenLabs Voice": os.getenv("ELEVENLABS_API_KEY"),
    }
    for k, v in keys.items():
        st.write(("🟢 " if v else "⚪ ") + k)
    st.info("API keys are read from your local .env file. Do not share that file.")

topic = st.text_input("Documentary topic", "The mystery of ancient Dwarka")
c1, c2, c3 = st.columns(3)
language = c1.selectbox("Language", ["Hindi", "Gujarati", "English"])
duration = c2.slider("Target duration (minutes)", 1, 15, 3)
ratio = c3.selectbox("Video format", ["16:9", "9:16"])

if st.button("1. Research + create documentary plan", type="primary", use_container_width=True):
    try:
        with st.spinner("Researching sources and asking Claude to build the documentary..."):
            research = research_topic(topic, os.getenv("TAVILY_API_KEY", ""))
            plan = make_plan(topic, language, duration, ratio, research,
                             os.getenv("ANTHROPIC_API_KEY", ""),
                             os.getenv("CLAUDE_MODEL", "claude-3-7-sonnet-latest"))
        st.session_state["research"] = research
        st.session_state["plan"] = plan
        st.success("Documentary plan created.")
    except Exception as e:
        st.error(str(e))

if "plan" in st.session_state:
    plan = st.session_state["plan"]
    st.subheader(plan.get("title", "Documentary plan"))
    st.write(plan.get("logline", ""))
    with st.expander("Research notes and claims to verify", expanded=True):
        st.write(plan.get("research_notes", []))
        st.write(plan.get("claims_to_verify", []))
    with st.expander("Research source links"):
        for item in st.session_state.get("research", []):
            if item.get("url"):
                st.markdown(f"- [{item.get('title','Source')}]({item['url']})")
    st.subheader("Scene-by-scene plan")
    for scene in plan.get("scenes", []):
        with st.expander(f"{scene.get('id','Scene')} · {scene.get('duration_seconds',0)} sec"):
            st.write("**Narration:**", scene.get("narration", ""))
            st.write("**Visual prompt:**", scene.get("visual_prompt", ""))
            st.write("**Pexels search:**", scene.get("pexels_query", ""))
            st.write("**Ambience:**", scene.get("ambience", ""))

    st.download_button("Download documentary plan JSON",
        json.dumps(plan, ensure_ascii=False, indent=2),
        file_name="documentary_plan.json", mime="application/json")

    if st.button("2. Download scene visuals from Pexels", use_container_width=True):
        if not os.getenv("PEXELS_API_KEY"):
            st.warning("Add PEXELS_API_KEY to .env first.")
        else:
            paths = []
            progress = st.progress(0)
            scenes = plan.get("scenes", [])
            for i, scene in enumerate(scenes):
                q = scene.get("pexels_query") or topic
                try:
                    p = pexels_search(q, os.getenv("PEXELS_API_KEY"), ASSETS / "footage", "video")
                    if p: paths.append(p)
                except Exception as e:
                    st.warning(f"{q}: {e}")
                progress.progress((i+1)/max(1,len(scenes)))
            st.session_state["clips"] = paths
            st.success(f"Downloaded {len(paths)} video clips.")

    if st.button("3. Generate Hindi / selected-language voice", use_container_width=True):
        try:
            narration = "\n\n".join(s.get("narration","") for s in plan.get("scenes", []))
            voice_path = OUT / "narration.mp3"
            generate_voice(narration, os.getenv("ELEVENLABS_API_KEY",""),
                           os.getenv("ELEVENLABS_VOICE_ID",""), voice_path)
            st.session_state["voice_path"] = str(voice_path)
            st.audio(str(voice_path))
            st.success("Voice-over generated.")
        except Exception as e:
            st.error(str(e))

    if st.button("4. Create subtitles (SRT)", use_container_width=True):
        try:
            srt = write_srt(plan.get("scenes", []), OUT / "subtitles.srt")
            st.session_state["srt_path"] = str(srt)
            st.download_button("Download SRT", Path(srt).read_bytes(),
                               file_name="documentary_subtitles.srt")
        except Exception as e:
            st.error(str(e))

    st.divider()
    st.subheader("5. Assemble MP4")
    st.caption("Uses downloaded Pexels MP4 clips. You can also copy your own licensed MP4 clips into assets/footage.")
    if st.button("Render documentary MP4", type="primary", use_container_width=True):
        try:
            clips = st.session_state.get("clips", [])
            if not clips:
                clips = sorted((ASSETS / "footage").glob("*.mp4"))
            if not st.session_state.get("srt_path"):
                st.session_state["srt_path"] = write_srt(plan.get("scenes", []), OUT / "subtitles.srt")
            result = render_video(clips, st.session_state.get("voice_path"),
                                  st.session_state.get("srt_path"), OUT / "documentary.mp4", ratio)
            st.session_state["video_path"] = result
            st.success("Draft video rendered.")
            st.video(result)
            st.download_button("Download MP4", Path(result).read_bytes(),
                               file_name="documentary.mp4", mime="video/mp4")
        except Exception as e:
            st.error(str(e))

st.divider()
st.caption("Fact-check every claim. Generated imagery is a reconstruction, not archival evidence. Check Pexels and provider licences before publishing.")
