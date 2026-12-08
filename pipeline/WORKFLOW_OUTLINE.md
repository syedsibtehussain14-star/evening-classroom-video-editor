# AI Video Editing Pipeline — Text Outline & Iteration Log

## Project v1: Cultures, Subcultures & Countercultures (Crash Course Sociology — Urdu)
- **Date:** 2026-12-06
- **Source Footage (`Raw photages/`):**
  - `IMG_6799.MOV` (`344.02s`, `1920x1080`, `30 fps`, HEVC + AAC 48kHz stereo)
  - `IMG_6800.MOV` (`942.97s`, `1920x1080`, `30 fps`, HEVC + AAC 48kHz stereo)
  - `IMG_6801.MOV` (`1219.00s`, `1920x1080`, `30 fps`, HEVC + AAC 48kHz stereo)
  - **Total Raw Duration:** `2506.0s` (`41m 46s`), mean dialogue volume `-36.1 dB` to `-36.3 dB`.
- **Style Profile:** `Brand Kit/brand-kit.md` (derived from `References/Crash Course Sociology Preview.mp4`).
- **Final Output:** `Export/Cultures_Subcultures_Final.mp4` (`703.53s` / `11m 43.5s`, `1920x1080`, `30 fps`, `H.264`, `AAC 192 kbps`, `469.8 MB`, `-14.07 LUFS`, `-1.29 dBTP`).

---

## Step-by-Step Outline of What We Did

### Phase 1: Audio Extraction & Compact Speech Transcription
1. **Silence Scan (`FFmpeg silencedetect`):** Discovered ~67% of the raw footage consisted of reading pauses (`~28 min` silence out of `41.8 min` total).
2. **Compact Speech Transcription (`pipeline/scripts/01_transcribe_speech.py`):**
   - Extracted `16 kHz` mono PCM WAVs into `.cache/raw_audio/`.
   - Concatenated non-silent speech segments (`noise=-36dB:d=0.45`, `0.15s` padding) with `0.35s` gaps and a timestamp map (`compact_time -> original_time`), avoiding Whisper's 30s padding overhead per tiny chunk.
   - Transcribed with OpenAI Whisper `medium` on CUDA (`GTX 1060 6GB`).
3. **Noisy Region Clarification (`pipeline/scripts/02_clarify_regions.py`):**
   - Re-transcribed 4 noisy/English-mixed intervals (`IMG_6800` `208-268s`, `690-785s`; `IMG_6801` `15-115s`, `408-445s`) with forced `language="ur"` and peak-boosted audio.
4. **Fine-Grained Per-Chunk Decode (`pipeline/scripts/03_batch_decode_chunks.py`):**
   - Ran `silencedetect` at `noise=-36dB:d=0.28` with `0.08s` breath padding (`434` speech intervals).
   - Batch-decoded all `434` chunks on GPU (`Whisper base`, `batch_size=8` to fit 6 GB VRAM) to isolate every false start, cough, duplicate retake, and off-camera interruption.

### Phase 2: Curation, EDL & Storyboard Review
5. **Edit Decision List (`pipeline/scripts/04_build_edl.py`):**
   - Curated **21 story beats** and **287 merged clean clips** (`.cache/edl_cultures.json`), merging adjacent phrases with `<= 0.18s` gaps.
   - Removed all off-camera interruptions (`"Action"`, `"Mehdi darwaza band kar do"`, `"Aap ne light change toh nahi ki thi?"`, `"Band karo!"`, `"Ye thoda ghatiya bolna padega / Clap cut hua"`, `"Aakhri line"`, `"Shukriya bhai"`) and false starts.
6. **Interactive Storyboard Dashboard (`05_extract_beat_thumbs.py` + `06_build_storyboard_html.py`):**
   - Extracted `480x270` preview frames into `Storyboards/thumbs/B01.jpg ... B21.jpg`.
   - Generated `Storyboards/Cultures_Subcultures_Storyboard.html` with beat timecodes, zoom tiers, graphic cues, removed-outtakes log, and `[Approve]` / `[Reject]` / `[Notes]` controls (`localStorage`).

### Phase 3: SFX Synthesis, A-Roll Assembly & Remotion Overlays
7. **Studio SFX Synthesis (`pipeline/scripts/07_generate_sfx.py`):**
   - Generated `48 kHz` stereo `.cache/sfx/whoosh.wav` (`0.45s`, `-16 dBFS`) and `.cache/sfx/pop.wav` (`0.16s`, `-18 dBFS`).
8. **A-Roll Beat Assembly (`pipeline/scripts/08_render_aroll.py`):**
   - Sliced each kept interval using accurate pre-seek + `trim`/`atrim`, `fps=30`, `12 ms` audio fade-in/fade-out on every cut, and subtle studio contrast/saturation grade (`eq=contrast=1.04..1.06`).
   - Applied **3-Tier Punch-In Zooms** alternating on cut boundaries (~every `4.2s+`):
     - Tier 1 (`1.00x`): Full `1920x1080`
     - Tier 2 (`1.18x`): `crop=1628:916:146:130` -> `1920x1080` (removes ceiling gap)
     - Tier 3 (`1.38x`): `crop=1392:783:230:230` -> `1920x1080` (tight emphasis, crops side flare/wall)
   - Added `14-frame` (`0.467s`) cloned video + silence holds at the end of the 10 beats ending with a diagonal stripe wipe.
9. **Programmatic Motion Graphics (`remotion/src/CulturesOverlays.tsx` + `remotion/render_overlays.mjs`):**
   - Built Crash Course-style overlays (`opening`, `lower-third`, `concept`, `split`, `pills`), `DiagonalWipe` (4 parallel angled stripes `#F8FAFC`, `#E6483C`, `#38BDF8`, `#A3E635`), and `EndCard`.
   - Rendered overlays to **ProRes 4444 with alpha (`proResProfile: '4444'`, `pixelFormat: 'yuva444p10le'`, `imageFormat: 'png'`)** into `.cache/overlays/`.

### Phase 4: Compositing, Loudness Mastering & Verification
10. **Final Composite & Audio Master (`pipeline/scripts/09_composite_final.py`):**
    - Alpha-composited overlays onto each Beat (`overlay=0:0:format=auto:eof_action=pass:enable='between(t,...)'`).
    - Concatenated all 21 composited Beats + `end_card.mp4`.
    - Applied `highpass=f=80`, gentle compression (`acompressor`), 2-pass `loudnorm`, mixed 35 SFX triggers (`amix=normalize=0`), trimmed `-1.3 dB` with `alimiter=level=disabled`, and muxed final `H.264 / AAC 192k` MP4 (`Export/Cultures_Subcultures_Final.mp4`).

---

## Lessons Learned & Technical Gotchas Fixed in v1
- **Whisper 30s Padding Trap:** Calling `whisper.transcribe()` on hundreds of 1–3s chunks individually pads every chunk to 30s. Always batch speech into a compact WAV with a timestamp map, or use `whisper.decode()` batched tensors (`batch_size=8` on 6 GB VRAM).
- **Remotion Capitalization Gotcha:** `@remotion/renderer` requires **`proResProfile: '4444'`** (capital `R`); lowercase `proresProfile` silently drops alpha to `yuv444p10le`.
- **FFmpeg `alimiter` Auto-Gain Gotcha:** `alimiter` defaults to `level=true` (normalizing output up to `0 dBFS`). Pass `level=disabled` to preserve `-14.0 LUFS` and `<= -1.0 dBTP`.
- **FFmpeg `amix` Volume Halving:** Always pass `normalize=0` to `amix` when mixing SFX over mastered dialogue.
- **Visual Frame QA:** Always inspect extracted frames from the final MP4 (`verify2_*.jpg`) — this caught the missing alpha channel immediately.

---

## How to Run / Share This Pipeline on Another Computer
### Prerequisites
1. **FFmpeg / FFprobe** on `PATH` (tested with FFmpeg `9.0` with `libx264`).
2. **Python 3.12+** with `openai-whisper`, `torch` (CUDA optional/recommended), and `numpy` (e.g., `.venv-whisper`).
3. **Node.js 20+** and **Google Chrome** (or Remotion Headless Shell). Run `npm install` inside `remotion/`.

### Execution Order
```bash
# 1. Transcribe & build fine-grained per-chunk index
python pipeline/scripts/01_transcribe_speech.py
python pipeline/scripts/02_clarify_regions.py
python pipeline/scripts/03_batch_decode_chunks.py

# 2. Generate EDL & interactive Storyboard Review Dashboard
python pipeline/scripts/04_build_edl.py
python pipeline/scripts/05_extract_beat_thumbs.py
python pipeline/scripts/06_build_storyboard_html.py
# -> Open Storyboards/Cultures_Subcultures_Storyboard.html to review/approve

# 3. Generate SFX, render A-roll beats & Remotion overlays, and export final MP4
python pipeline/scripts/07_generate_sfx.py
python pipeline/scripts/08_render_aroll.py
cd remotion && node render_overlays.mjs && cd ..
python pipeline/scripts/09_composite_final.py
```

---

## Ideas for Next Iteration (v2 Improvements)
- Replace hard jump-cut zoom steps with smooth `6-frame` ease-in/ease-out zoom or dynamic B-roll cutaways/illustrations during examples (Cricket, Maula Jatt vs Joyland, Samosay/Chai/Cricket).
- Add subtle room de-reverb / noise reduction (`arnndn` or spectral denoise) and slight highlight/glare tone-down on right-side door flare.
- Add bilingual/Roman-Urdu kinetic punch captions or animated Crash Course-style vector illustrations (`HyperFrames` / `Remotion`) for key examples.
- Generalize `04_build_edl.py` so any new folder of raw `.MOV`/`.MP4` clips can auto-propose candidate cuts via an LLM pass rather than hardcoded beat indices.

---

## GPU Acceleration Audit & Fix (NVIDIA GeForce GTX 1060 6GB · Driver 581.57)
- **Root Cause Found:**
  1. FFmpeg `9.0` requires **NVENC API `13.1` (Driver `>= 610.00`)**, whereas Driver `581.57` on GTX 1060 exposes **NVENC API `13.0`**, causing direct `-c:v h264_nvenc` to fail with error `-40`.
  2. Remotion's Chrome headless browser defaulted to CPU SwiftShader instead of Direct3D11 ANGLE GPU rasterization.
- **Fixes Applied (`pipeline/scripts/gpu_utils.py` + Remotion scripts):**
  - **CUDA Hardware Decoding (`-hwaccel cuda`):** Enabled for all `.MOV` HEVC decoding across `05_extract_beat_thumbs.py` and `08_render_aroll.py`.
  - **Smart GPU Encoder Auto-Detection (`detect_gpu_ffmpeg()`):** Probes `h264_nvenc` (used automatically on compatible drivers/machines) → falls back to **`h264_mf`** (`Windows MediaFoundation`, hardware-backed H.264 encoder running at `~103–109 fps` / `3.5×` real-time) → falls back to `libx264` only if neither is available.
  - **Remotion GPU Rasterization:** Added `chromiumOptions: { gl: 'angle' }` and `concurrency: 4` to `render_overlays.mjs`, `render_vectors_v2.mjs`, and `render_cultural_intro.mjs`.
  - **Whisper CUDA:** Confirmed running on `device="cuda"`.

---

## v2 Full Remake Summary & Export Verification (`EveningClassroom_Cultures_v2_Final.mp4`)

Following v1 (`Export/Cultures_Subcultures_Final.mp4`), the full episode was remade for the **Evening Classroom** brand (`Brand Kit/brand-kit.md` v2) using external mic replacement, GPU-accelerated rendering, rich visual cutaways, and scored sound design:

1. **External Mic Sync & A-Roll (`pipeline/scripts/v2_01_sync_mic_audio.py`, `v2_04_render_aroll_mic.py`):**
   - Replaced camera audio across all 21 beats (`B01..B21`, `287` merged cuts, `706.74s` A-roll) with drift-compensated `Raw photages/Sounds/Mic Recorded Audio/*.aac` tracks (`corr >= 0.91`).
   - Decoded HEVC `.MOV` with `-hwaccel cuda` and encoded `1080p30 bt709` MKVs via `h264_mf` (`gpu_utils.py`).
2. **Channel Hook, India/Pakistan Intro & Visual Composite (`pipeline/scripts/v2_05_composite_v2_final.py`):**
   - **Hook (`B01`, `0.00s–20.07s`):** Opens with `V09_Popup_WorldOfCultures.mov`, `broll_01`, `broll_06`, `V02_CultureA_vs_B.mp4`, and ducked `intro_hook_music.wav` under mic narration.
   - **India/Pakistan Vector Intro (`20.07s–28.57s`):** Inserts standalone `8.50s` [`EveningClassroom_IndiaPakistan_Intro.mp4`](file:///e:/Claude%20Video%20Editor/Raw%20photages/Intro%20Folder/EveningClassroom_IndiaPakistan_Intro.mp4) featuring the custom cut-out teacher character and 4 cultural scenes + diagonal multi-stripe wipe.
   - **Body (`B02..B21`, `28.57s–715.33s`):** Integrates `10` Ken Burns B-roll MP4s, `V02..V07` Remotion vector slides, `V10..V14` alpha popups/corner badges, non-Crash-Course `B*.mov` beat cards, `diagonal_wipe.mov` transitions, and `103` sample-accurate SFX hits (`vector_pop`, `slide_open`, `slide_close`, `transition_wipe`).
   - **Outro (`715.33s–720.83s`):** Appends [`V08_EveningClassroom_Outro.mp4`](file:///e:/Claude%20Video%20Editor/Raw%20photages/vector%20animatons/V08_EveningClassroom_Outro.mp4) (`5.50s`) scored with `outro_music.wav`.
3. **Final Verified Export (`Export/EveningClassroom_Cultures_v2_Final.mp4`):**
   - **Video:** `H.264`, `1920x1080`, `30/1 fps`, `720.827s` (`12m 00.8s`), `~10.44 Mbps`, `940.92 MB`
   - **Audio:** `AAC LC`, `48000 Hz`, `stereo`, dialogue enhanced (`HPF 80Hz`, `3.2kHz` presence boost, compression) + 2-pass `loudnorm` -> measured final loudness **`-14.04 LUFS`**, True Peak **`-1.30 dBTP`**, `LRA 2.60 LU`.
   - **Visual Spot-Check Frames (`.cache/v2_verify/*.jpg`):** Verified hook alpha popup, hook B-roll, hook vector slide, India/Pakistan classroom intro, cricket stadium B-roll, `SOCIAL CLASS` badge, `High vs Popular Culture` vector slide, and Evening Classroom outro.

---

## v3 Speech-Locked & Upscaled Remake (`EveningClassroom_Cultures_v3_Final.mp4`)

Incorporates all post-v2 creative, framing, resolution, definition, and sync refinements:

1. **Tight Studio Framing Within Ceiling (`pipeline/scripts/v3_01_render_aroll_framed.py`):**
   - Capped all A-roll crop/punch-in scales below `3.391x` (`339.1%` limit): cycles `1.95x` / `2.35x` / `2.85x` on `B01`–`B20` (centered cleanly on the presenter against the curtain backdrop, removing ceiling/door margins) and shifts `B21` framing left (`x_frac=0.66`, `1.95x–2.20x`) for the split-screen recap sidebar.
   - Executed natively in single-pass GPU mode (`-hwaccel cuda` + `h264_mf`, `302.7s` total across all `21` beats) and logged exact post-encode beat-local sub-clip timestamps (`clips_timeline`) into `.cache/v3_beats_aroll/aroll_manifest.json`.
2. **Zero-Repetition 4K Upscaled B-Roll (`pipeline/scripts/v3_02_upscale_prepare_broll.py`):**
   - Combined `10` existing + `13` newly generated distinct `16:9` scenes (`23` total unique images) and upscaled every source to `3840x2160` (`4K` PNGs via `lanczos` + subtle `unsharp`) in `Raw photages/Images/`.
   - Rendered every B-roll clip at its exact spoken clause duration (`Raw photages/Video/broll_v3_*/broll_*.mp4`), with zero image repetition across the entire episode.
3. **All Spoken Definitions + Whole-Lecture Overview Outline (`remotion/src/EveningClassroomV3Slides.tsx`, `render_v3_slides.mjs`):**
   - Authored **`20`** full-screen Kinetic Definition Slides (`D01`–`D19`, including `Eurocentrism` & `Afrocentrism`) matching the attached reference typography/gradient aesthetic while rotating across all **Evening Classroom Brand Kit** radial palettes (`crimson`, `electric`, `teal`, `orange`, `charcoal`, `indigo`).
   - Added **`OV01_LectureRoadmap`** (opening episode overview right after `EveningClassroom_IndiaPakistan_Intro.mp4` at the start of `B02`) and **`OV02_YouLearnedAbout.mov`** (ProRes 4444 alpha right-side split-screen sidebar in `B21` highlighting each of the 5 lecture modules as spoken).
4. **Speech-Locked Cue Sync & Verified Final Export (`v3_03_build_synced_cues.py`, `v3_04_composite_final.py`):**
   - Generated `.cache/v3_cues_synced.json` directly from rendered sub-clip timestamps (`clips_timeline`), eliminating early/late graphic drift and clause mismatches (`124` synced SFX hits + hook/intro/outro music).
   - **Verified Export (`Export/EveningClassroom_Cultures_v3_Final.mp4`):**
     - **Size / Streams:** `898.38 MB`, `1920x1080`, `30/1 fps`, `H.264` (`720.827s`, `~9.97 Mbps`), `AAC 48kHz stereo`
     - **Loudness:** Integrated **`-14.04 LUFS`**, True Peak **`-1.16 dBTP`**, `LRA 2.60 LU`
     - **Visual Spot-Checks (`.cache/v3_verify/*.jpg`):** Confirmed `<= 339.1%` studio framing, 4K-upscaled B-roll sharpness, multi-color definition slides across Brand Kit palettes, Lecture Overview opener, `B21` split-screen `YOU LEARNED ABOUT` sidebar, and branded outro.
