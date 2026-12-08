# Brand Kit & Editing Profile — Evening Classroom (v2)

**Channel:** **Evening Classroom**  
**Logo Asset:** [Evening Classroom 2.png](file:///e:/Claude%20Video%20Editor/Raw%20photages/Logo/Evening%20Classroom%202.png)  
**Derived From:** [reference 2 video.mp4](file:///e:/Claude%20Video%20Editor/References/reference%202%20video.mp4) (`1280×720`, `23.976 fps`, `581.5s`, `-19.2 dB` RMS) & [Crash Course Sociology Preview.mp4](file:///e:/Claude%20Video%20Editor/References/Crash%20Course%20Sociology%20Preview.mp4)  
**Rendering Stack:** FFmpeg `9.0` · Whisper CUDA · Remotion `4.0` · `image-generator` B-Roll · Dedicated Mic Audio Sync

---

## 1. Visual Tone & Catchy Color Palette (Evening Classroom + Reference 2)

Moving away from muted dark-only graphics toward **Evening Classroom's signature Signal Orange** paired with **Reference 2's vibrant, high-contrast edutainment slides** (Electric Blue, Vermilion Coral, Mint Emerald, Bright Amber, and Deep Indigo):

| Role | Hex | Usage |
| :--- | :--- | :--- |
| **Brand Primary (Signal Orange)** | `#FF6B00` | Evening Classroom logo accent, primary hook ribbons, key highlights |
| **Brand Ink (Charcoal)** | `#2B2D2F` | Logo linework, light-card headlines, clean contrast borders |
| **Electric Slide Blue** | `#00A8E8` | Full-screen concept/diagram explainer slides & active highlights |
| **Vermilion / Coral Pop** | `#E6483C` | Kinetic quote slides, "VS" badges, conflict/counterculture callouts |
| **Mint Emerald** | `#1AD19B` | Vector icon scenes, diffusion slides, positive social-cohesion visuals |
| **Isometric Teal** | `#2BB59B` | 3D concentric society/norm grid diagrams |
| **Warm Amber Pop** | `#FACC15` | High-energy keyword highlights, thesis words, Subscribe CTA |
| **Neon Lime Accent** | `#A3E635` | Kinetic A-roll word popups (e.g., *WORLD OF PEOPLE*) & stripe wipes |
| **Deep Studio Navy** | `#0F172A` | Lower-third glassmorphic backplates & high-contrast overlays |
| **Clean White** | `#F8FAFC` | Slide headlines, vector strokes, light-card ground |

### Color Grading (FFmpeg)
- **A-Roll Studio Footage:** Crisp contrast & natural warm skin (`eq=contrast=1.05:saturation=1.08:brightness=0.01`, `bt709`, `yuv420p`).
- **Editorial B-Roll Images & Motion Videos:** Rich saturation (`eq=contrast=1.08:saturation=1.12`) with subtle Ken Burns pan/zoom (`1.00x -> 1.08x`) and gentle edge vignette (`vignette=PI/6`).
- **Full-Screen Vector Slides:** Flat vivid fills (`0` vignette, razor-sharp vector typography).

---

## 2. Structural Blueprint (Learned from `reference 2 video.mp4`)

1. **0:00–0:26 — Introductory Hook + Upbeat Music:**
   - **0:00–0:08:** Fast A-roll hook with zoom cut + neon lime kinetic keyword popup directly over live A-roll.
   - **0:08–0:18:** Rapid real-world **B-roll photo/video montage** (`1.5s–2.5s` cuts with slow zoom/pan) driven by upbeat `116 BPM` marimba/pluck **intro hook music** (`-20 LUFS` under dialogue, swelling to `-14 LUFS` during visual-only beats).
   - **0:18–0:24:** Quick A-roll hook payoff.
   - **0:24–0:29:** **Evening Classroom Animated Vector Title Sequence** (grid of colorful vector tiles + [Evening Classroom 2.png](file:///e:/Claude%20Video%20Editor/Raw%20photages/Logo/Evening%20Classroom%202.png) center badge) -> **Multi-Stripe Diagonal Wipe** (`transition_wipe.wav`) into Chapter 1!
2. **Body Visual Rhythm (Pattern Interrupt Every `4s–7s`, Full Visual Cutaway Every `20s–35s`):**
   - **3-Tier A-Roll Punch-Ins:** `1.00x` Wide, `1.18x` Medium, `1.38x` Tight.
   - **B-Roll Images (`Raw photages/Images/`) & Motion Video Clips (`Raw photages/Video/`):** Cut away full-screen over A-roll dialogue (J/L cuts) during real-world Pakistani examples (Cricket vs Art Gallery, Anarkali vs Luxury Boutique, Maula Jatt, Burger Café, Cultural Tapestry, Aurat March, Agrarian Harvest, Samosa/Chai).
   - **Full-Screen Animated Vector Slides (`Raw photages/vector animatons/`):** Bright multi-color explainer slides (`Culture A vs B`, `High vs Low Culture`, `Burger Subculture Icons`, `3D Isometric Society Grid`, `Kinetic Thesis Quote`, `Cultural Diffusion Map`) with **`slide_open.wav`** on entrance and **`slide_close.wav`** on exit!
   - **Floating Corner Badges & Kinetic Word Popups:** Animated corner badge + tracked uppercase A-roll word popups with **`vector_pop.wav`**.
3. **Outro Sequence:**
   - Branded emerald-green **Evening Classroom End Card** featuring [Evening Classroom 2.png](file:///e:/Claude%20Video%20Editor/Raw%20photages/Logo/Evening%20Classroom%202.png), 4-item recap list, Subscribe CTA, and **`outro_music.wav`**.

---

## 3. Audio Enhancement & Mixing Spec
- **Primary Voice Source:** Dedicated **`Raw photages/Sounds/Mic Recorded Audio/*.aac`** synced via cross-correlation to camera `.MOV` timelines (replacing noisier camera mic audio: `-89.7 dB` vs `-54.9 dB` noise floor).
- **Voice Processing:** `highpass=f=80`, gentle presence boost (`+2 dB @ 3.2 kHz`), gentle compression (`ratio=2.2`), mastered to **`-14.0 LUFS`**, True Peak **`<= -1.0 dBTP`**.
- **SFX (`Raw photages/Sounds/Slide opening and closing sounds/`):**
  - `slide_open.wav` (`-15 dBFS` peak) / `slide_close.wav` (`-16.5 dBFS` peak)
  - `transition_wipe.wav` (`-14.5 dBFS` peak) / `vector_pop.wav` (`-17 dBFS` peak)
- **Intro / Outro Music:** `intro_hook_music.wav` & `outro_music.wav` ducked `-18 dB` under dialogue (`sidechaincompress` / envelope ducking) and swelling smoothly during B-roll montage & title sequence.
