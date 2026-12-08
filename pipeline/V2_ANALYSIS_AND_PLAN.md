# Evening Classroom (v2) — Reference 2 Analysis & Production Plan

**Channel:** **Evening Classroom** (`Raw photages/Logo/Evening Classroom 2.png`)  
**Reference Analyzed:** `References/reference 2 video.mp4` (`1280×720`, `23.976 fps`, `581.52s`, `-19.2 dB` RMS, `70` scene cuts / `~8.3s` avg)  
**Updated Brand Kit:** `Brand Kit/brand-kit.md`

---

## 1. Deep Analysis of `reference 2 video.mp4` vs Our v1 Edit

| Dimension | What We Had in v1 | What `reference 2 video.mp4` Does (Target for v2) |
| :--- | :--- | :--- |
| **Opening & Hook** | Jumps straight into talking head + lower banner | **0:00–0:40 Hook Sequence:** A-roll hook + neon word popup (`WORLD OF PEOPLE`) -> rapid B-roll montage with upbeat music -> hook payoff -> animated multi-tile **Brand Title Sequence** -> multi-stripe diagonal wipe |
| **Color Palette** | Dark navy (`#0F172A`) glassmorphic cards only | **Catchy High-Contrast Slides** (`#00A8E8` Electric Blue, `#E6483C` Coral/Red, `#1AD19B` Mint Emerald, `#2BB59B` Isometric Teal, `#22C55E` Green Outro) paired with Evening Classroom's **Signal Orange `#FF6B00`** & **Charcoal `#2B2D2F`** |
| **Visual Variety** | Talking head + bottom-third overlays only | **4 Visual Modes Rotating Constantly:** (1) A-roll punch-ins, (2) Real-world **Images & B-Roll Video**, (3) Full-screen **Animated Vector Scenes** (icons, 3D isometric rings, kinetic quote slides), (4) **Corner Badges & Kinetic Word Popups** |
| **Sound Design** | Basic whoosh + pop only, no music | **Full Sound Layer:** Upbeat **Intro Hook Music** & **Outro Music** (ducked under voice), crisp **`slide_open` / `slide_close`** chimes, **`transition_wipe`** swooshes, and **`vector_pop`** hits |
| **Voice Audio** | Camera mic (`-35.6 dB` RMS, `-54.9 dB` noise floor) | **Dedicated Mic Audio (`Mic Recorded Audio/*.aac`)** (`-29.5 dB` RMS, **`-89.7 dB` noise floor** — ~35 dB cleaner!) |

---

## 2. Dedicated Mic Audio Sync Verification (`v2_01_sync_mic_audio.py`)

Using 500 Hz speech-envelope FFT cross-correlation (`mic_t = cam_t + offset`), all 3 `.aac` recordings lock onto the `.MOV` timelines with `> 91%` correlation and negligible drift:

| Video Clip | Dedicated Mic File | Head Offset | Tail Offset | Drift | Env. Correlation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `IMG_6799.MOV` | `20260328_012709.aac` | `+8.4340s` | `+8.4320s` | `-0.0020s` | `0.929` |
| `IMG_6800.MOV` | `20260328_013420.aac` | `+3.0640s` | `+3.0560s` | `-0.0080s` | `0.910` |
| `IMG_6801.MOV` | `20260328_015111.aac` | `+0.5520s` | `+0.5399s` | `-0.0121s` | `0.926` |

---

## 3. Generated Assets Inventory (Placed in `Raw photages/` Subfolders)

### A. `Raw photages/Images/` (10 bespoke `1920×1080` PNG visuals)
1. `01_intro_diverse_people.png` — Pakistani students & vibrant street/campus life (Intro Hook)
2. `02_cricket_stadium_crowd.png` — Floodlit Pakistani cricket stadium crowd
3. `03_art_gallery_exhibition.png` — Contemporary fine art painting exhibition
4. `04_anarkali_bazaar_vs_boutique.png` — Traditional Anarkali bazaar fabric stalls
5. `05_burger_cafe_lifestyle.png` — Urban café table with iced latte, headphones & laptop
6. `06_pakistan_cultural_tapestry.png` — Truck art, Ajrak/Phulkari & northern peaks mosaic
7. `07_cinema_blockbuster_crowd.png` — Packed cinema auditorium with projector beams
8. `08_civic_movement_posters.png` — Stylized colorful civic protest placards illustration
9. `09_agrarian_harvest_fields.png` — Sun-drenched golden Pakistani wheat harvest fields
10. `10_samosa_cricket_chai_table.png` — Overhead flat-lay of chai, samosas & cricket ball

### B. `Raw photages/Video/` (10 smooth `1920×1080 @ 30fps` Ken Burns Motion B-Roll Clips)
- `broll_01_intro_diverse_people.mp4` ... `broll_10_samosa_cricket_chai_table.mp4` (`4.0s` each, subtle zoom/pan + editorial grade + soft vignette; original `IMG_6799/6800/6801.MOV` untouched).

### C. `Raw photages/Intro Folder/` (India & Pakistan Cultural Vector Intro)
- `EveningClassroom_IndiaPakistan_Intro.mp4` (`8.50s`, `1920×1080 @ 30fps`, `H.264 + AAC 192k`): 4-scene animated flat-vector sequence mirroring `reference 2 video.mp4` with India/Pakistan cultural theme & [Pakistani Teacher with Book Gesture.png](file:///e:/Claude%20Video%20Editor/References/Reference%20Character/Pakistani%20Teacher%20with%20Book%20Gesture.png):
  1. Diverse India & Pakistan vector crowd wall + **Evening Classroom** center badge
  2. South Asian classroom + Pakistani teacher character cutout + popping speech bubbles
  3. Whip-pan into South Asian metro/train coach with commuters & speech bubbles
  4. Auditorium lecture stage featuring your character, logo, and final diagonal multi-stripe wipe (scored with `intro_hook_music.wav`, `slide_open.wav`, `vector_pop.wav`, and `transition_wipe.wav`).

### D. `Raw photages/vector animatons/` (14 Remotion Vector Animations)
- **Full-Screen Animated Slides (`1920×1080 @ 30fps`, H.264):**
  - `V01_EveningClassroomIntro.mp4` (`4.5s`) — Multi-color icon grid + `Evening Classroom 2.png` lockup
  - `V02_CultureA_vs_B.mp4` (`4.5s`) — Electric Blue `Norms / Symbols / Languages -> Culture A ≠ Culture B`
  - `V03_HighVsLowCulture_Slide.mp4` (`5.0s`) — Coral split diagram comparing Mass vs Elite taste
  - `V04_Subculture_Burger_Icons.mp4` (`5.0s`) — Mint canvas with popping vector material-culture cards
  - `V05_Society_Isometric_Grid.mp4` (`5.0s`) — 3D tilted isometric concentric society rings
  - `V06_Kinetic_Quote_Thesis.mp4` (`4.5s`) — Crimson kinetic thesis slide (*"CULTURE IS THE FABRIC..."*)
  - `V07_Cultural_Diffusion_Flow.mp4` (`5.0s`) — Indigo/Cyan diffusion flow cards (`Samosay`, `Cricket`, `Chai`, `Burgers & K-Pop`)
  - `V08_EveningClassroom_Outro.mp4` (`5.5s`) — Bright green Evening Classroom recap & Subscribe End Card
- **Transparent Alpha A-Roll Overlays (`yuva444p10le` ProRes 4444 `.mov`):**
  - `V09_Popup_WorldOfCultures.mov`, `V10_Popup_Ethnocentrism.mov`, `V11_Popup_Multiculturalism.mov`
  - `V12_Badge_SocialClass.mov`, `V13_Badge_Counterculture.mov`, `V14_Badge_CulturalLag.mov`

### E. `Raw photages/Sounds/Slide opening and closing sounds/` (6 Studio Audio Assets)
- `intro_hook_music.wav` (`30.0s`, upbeat 116 BPM marimba/pluck/bass groove)
- `outro_music.wav` (`10.0s`, warm upbeat outro bed)
- `slide_open.wav` (`0.42s`, ascending air + harmonic chime)
- `slide_close.wav` (`0.32s`, descending swoosh + muted wooden click)
- `transition_wipe.wav` (`0.50s`, stereo multi-layer diagonal wipe swoosh)
- `vector_pop.wav` (`0.16s`, crisp bouncy UI pop)

---

## 4. Further Plan for v2 Render (Next Step Upon Your Go-Ahead)

1. **Assemble v2 Timeline (`pipeline/scripts/v2_04_render_v2_edit.py`):**
   - **Swap Voice Audio:** Extract synced `Mic Recorded Audio/*.aac` segments (`head_offset_sec` calibrated) instead of noisy camera audio, with `highpass=80`, `+2 dB @ 3.2 kHz` clarity boost, and `-14.0 LUFS` mastering.
   - **Intro Hook Sequence (`0:00–0:26`):**
     - `0:00–0:07`: Hook speech (`"Duniya mein kitne cultures hain..."`) + `V09_Popup_WorldOfCultures.mov` + `intro_hook_music.wav` ducked `-18 dB`
     - `0:07–0:13`: B-roll montage (`broll_01_intro_diverse_people.mp4` + `broll_06_pakistan_cultural_tapestry.mp4`) over dialogue + music swell
     - `0:13–0:18`: Hook payoff on A-roll (`"kaunsi cheez Culture A hai aur kaunsi Culture B"`)
     - `0:18–0:22.5`: `V01_EveningClassroomIntro.mp4` (music full volume `-14 LUFS`) -> `diagonal_wipe.mov` + `transition_wipe.wav`!
   - **Body Visual Cutaway Schedule (Replacing static talking head across Beats `B01–B21`):**
     - `B01/B02`: `V02_CultureA_vs_B.mp4` cutaway (`slide_open` / `slide_close`)
     - `B03`: `broll_02_cricket_stadium_crowd.mp4` + `broll_03_art_gallery_exhibition.mp4` + `broll_04_anarkali_bazaar_vs_boutique.mp4`
     - `B04`: `V12_Badge_SocialClass.mov` corner badge (`vector_pop`)
     - `B05/B06`: `V03_HighVsLowCulture_Slide.mp4` + `broll_07_cinema_blockbuster_crowd.mp4`
     - `B07/B08`: `broll_05_burger_cafe_lifestyle.mp4` + `V04_Subculture_Burger_Icons.mp4` + `V05_Society_Isometric_Grid.mp4`
     - `B09/B10`: `broll_06_pakistan_cultural_tapestry.mp4`
     - `B11/B13`: `V10_Popup_Ethnocentrism.mov` + `V11_Popup_Multiculturalism.mov`
     - `B15`: `V13_Badge_Counterculture.mov` + `broll_08_civic_movement_posters.mp4`
     - `B16`: `V14_Badge_CulturalLag.mov` + `broll_09_agrarian_harvest_fields.mp4`
     - `B18/B19`: `broll_10_samosa_cricket_chai_table.mp4` + `V07_Cultural_Diffusion_Flow.mp4`
     - `B20`: `V06_Kinetic_Quote_Thesis.mp4`
     - `B21 + Outro`: `V08_EveningClassroom_Outro.mp4` + `outro_music.wav`
2. **Quality Verification & Final Export:**
   - Save final v2 render to `Export/EveningClassroom_Cultures_v2_Final.mp4`.
   - Verify `ffprobe`, `-14.0 LUFS / <= -1.0 dBTP` loudness, mic lip-sync, and visual frames across intro hook, B-roll, vector slides, and end card.
