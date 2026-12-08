# Evening Classroom — Automated Video Editor Pipeline

An AI-assisted, GPU-accelerated lecture video editing and motion-graphics pipeline combining Python/FFmpeg (dialogue transcription, EDL generation, external mic synchronization, audio mastering, and 4K->1080p compositing) with Remotion/React (brand intros, kinetic definition slides, lecture overview cards, and transparent alpha overlays).

## Included Files (Shareable Core)
- `CLAUDE.md` — Project architecture rules and editing standards.
- `Brand Kit/brand-kit.md` — Evening Classroom palette, typography, audio LUFS targets, and graphic specs.
- `pipeline/` — Python pipeline scripts (`pipeline/scripts/`) and documented workflow outlines (`WORKFLOW_OUTLINE.md`, `V2_ANALYSIS_AND_PLAN.md`).
- `remotion/` — React/Remotion compositions (`src/`) and headless renderers (`render_cultural_intro.mjs`, `render_vectors_v2.mjs`, `render_v3_slides.mjs`).
- `Raw photages/` — Brand assets (Logo, India/Pakistan Channel Intro, Sound Effects/Music pack) plus placeholder directories for raw footage, mic audio, B-roll images, and vector outputs.

## Prerequisites (Target Machine)
1. **FFmpeg 8/9+** available on `PATH` (supports NVIDIA `h264_nvenc`, Windows `h264_mf`, or CPU `libx264` automatically via `pipeline/scripts/gpu_utils.py`).
2. **Python 3.12+**
3. **Node.js 20+** and **Google Chrome** (for Remotion rendering).

## Quick Setup
```powershell
# 1. Create Python environment and install dependencies
python -m venv .venv-whisper
.\.venv-whisper\Scripts\pip install -r requirements.txt

# 2. Install Remotion dependencies
cd remotion
npm install
cd ..
```

## Usage
1. Place raw camera recordings (`.MOV` / `.mp4`) inside `Raw photages/Video/`.
2. *(Optional)* Place external microphone audio (`.aac` / `.wav`) inside `Raw photages/Sounds/Mic Recorded Audio/`.
3. Place any B-roll images in `Raw photages/Images/`.
4. Run the pipeline in order:
   - Transcription & EDL: `pipeline/scripts/01_transcribe_speech.py` -> `04_build_edl.py`
   - Mic alignment: `pipeline/scripts/v2_01_sync_mic_audio.py`
   - Studio framing + 4K upscaling + speech-locked cues + final render:
     ```powershell
     .\.venv-whisper\Scripts\python.exe pipeline\scripts\v3_01_render_aroll_framed.py
     .\.venv-whisper\Scripts\python.exe pipeline\scripts\v3_02_upscale_prepare_broll.py
     .\.venv-whisper\Scripts\python.exe pipeline\scripts\v3_03_build_synced_cues.py
     cd remotion && node render_v3_slides.mjs && cd ..
     .\.venv-whisper\Scripts\python.exe pipeline\scripts\v3_04_composite_final.py
     ```

## Sharing via Git / GitHub (Option B)
`.gitignore` is already configured to exclude `.cache/`, `.venv-whisper/`, `remotion/node_modules/`, `Export/`, and large raw footage files:
```powershell
git init
git add .
git commit -m "Evening Classroom video editor v3 pipeline"
git remote add origin <your-github-repo-url>
git push -u origin main
```
