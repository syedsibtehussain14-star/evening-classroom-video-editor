"""
v3 Step 2: Upscale All 23 Unique B-Roll Images to Crisp 4K (3840x2160) & Provide Exact-Duration Ken Burns Renderer.

- Collects all 10 v2 + 13 v3 generated images from the conversation artifact directory
  (falling back to existing `Raw photages/Images/*.png` if source JPGs are absent).
- Upscales every image cleanly using `lanczos+accurate_rnd` + gentle detail `unsharp`
  to 3840x2160 (`4K`) PNGs in `Raw photages/Images/` so Ken Burns pans/zooms at
  1920x1080 benefit from 2x supersampling with zero pixelation.
- Provides `render_exact_broll(...)` so Step 4 can render each B-roll MP4 to the
  EXACT second/frame span of the spoken clause it illustrates.
"""

import os
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
sys.path.insert(0, str(SCRIPT_DIR))

import gpu_utils  # noqa: E402

_env_src = os.environ.get("BROLL_SOURCE_DIR", "").strip()
BRAIN_DIR = Path(_env_src) if _env_src else None
IMAGES_DIR = PROJECT_ROOT / "Raw photages" / "Images"
VIDEO_DIR = PROJECT_ROOT / "Raw photages" / "Video"

IMAGE_STEMS = [
    "01_intro_diverse_people",
    "02_cricket_stadium_crowd",
    "03_art_gallery_exhibition",
    "04_anarkali_bazaar_vs_boutique",
    "05_burger_cafe_lifestyle",
    "06_pakistan_cultural_tapestry",
    "07_cinema_blockbuster_crowd",
    "08_civic_movement_posters",
    "09_agrarian_harvest_fields",
    "10_samosa_cricket_chai_table",
    "11_culture_norms_greetings",
    "12_multilingual_friends_pakistan",
    "17_awards_show_stage_glam",
    "18_literature_festival_auditorium",
    "22_pakistan_provinces_map_collage",
    "23_eid_moon_lantern_celebration",
    "24_minority_festivals_coexistence",
    "29_functionalism_gears_community",
    "30_conflict_divide_wall",
    "31_modern_urban_school_summer",
    "32_smartphone_emojis_social_media",
    "33_fresh_tomatoes_karahi_kitchen",
    "34_globalization_kpop_neon_world",
]


def find_latest_source(stem: str) -> Path:
    if BRAIN_DIR and BRAIN_DIR.exists():
        matches = sorted(BRAIN_DIR.glob(f"{stem}_*.jpg"))
        if matches:
            return matches[-1]
    for ext in ("png", "jpg", "jpeg"):
        cand = IMAGES_DIR / f"{stem}.{ext}"
        if cand.exists():
            return cand
    raise FileNotFoundError(f"No source image found for {stem} in {IMAGES_DIR}")


def probe_size(path: Path) -> tuple[int, int]:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=width,height",
            "-of",
            "csv=p=0:s=x",
            str(path),
        ],
        text=True,
    ).strip()
    w, h = out.split("x")
    return int(w), int(h)


def upscale_all_to_4k(force: bool = False) -> dict[str, Path]:
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    result: dict[str, Path] = {}
    for stem in IMAGE_STEMS:
        dst_png = IMAGES_DIR / f"{stem}.png"
        if dst_png.exists() and not force:
            w, h = probe_size(dst_png)
            if w >= 3840 and h >= 2160:
                print(f"  [skip-4k] {dst_png.name} ({w}x{h})")
                result[stem] = dst_png
                continue

        src = find_latest_source(stem)
        sw, sh = probe_size(src)
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-hide_banner",
                "-loglevel",
                "error",
                "-i",
                str(src),
                "-vf",
                (
                    "scale=3840:2160:force_original_aspect_ratio=increase:"
                    "flags=lanczos+accurate_rnd+full_chroma_int,"
                    "crop=3840:2160,unsharp=5:5:0.70:3:3:0.0,setsar=1"
                ),
                "-frames:v",
                "1",
                str(dst_png),
            ],
            check=True,
        )
        print(f"  [4K-up]   {src.name} ({sw}x{sh}) -> {dst_png.name} (3840x2160)")
        result[stem] = dst_png
    return result


def render_exact_broll(
    stem: str,
    dur_sec: float,
    motion_idx: int,
    out_mp4: Path,
    encode_args: list[str],
    force: bool = False,
) -> Path:
    """Render a smooth 1080p30 Ken Burns B-roll MP4 matching exact `dur_sec` from 4K PNG source."""
    if out_mp4.exists() and not force and out_mp4.stat().st_size > 20_000:
        return out_mp4

    src_png = IMAGES_DIR / f"{stem}.png"
    frames = max(30, int(round(dur_sec * 30)))
    # Smooth zoom & pan expressions directly on the 4K (3840x2160) supersampled canvas
    mode = motion_idx % 4
    if mode == 0:
        z_expr = "min(zoom+0.0010,1.14)"
        x_expr = "iw/2-(iw/zoom/2)"
        y_expr = "ih/2-(ih/zoom/2)"
    elif mode == 1:
        z_expr = "if(lte(on,1),1.12,max(1.00,zoom-0.0010))"
        x_expr = "iw/2-(iw/zoom/2)"
        y_expr = "ih/2-(ih/zoom/2)"
    elif mode == 2:
        z_expr = "1.10"
        x_expr = f"(iw-iw/zoom)*on/{frames}"
        y_expr = "ih/2-(ih/zoom/2)"
    else:
        z_expr = "1.10"
        x_expr = f"(iw-iw/zoom)*(1-on/{frames})"
        y_expr = "(ih-ih/zoom)*0.45"

    vf = (
        f"zoompan=z='{z_expr}':x='{x_expr}':y='{y_expr}':"
        f"d={frames}:s=1920x1080:fps=30,"
        f"format=yuv420p,setsar=1"
    )
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-loop",
            "1",
            "-i",
            str(src_png),
            "-vf",
            vf,
            "-frames:v",
            str(frames),
            "-r",
            "30",
            "-an",
            *encode_args,
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-colorspace",
            "bt709",
            str(out_mp4),
        ],
        check=True,
    )
    return out_mp4


if __name__ == "__main__":
    force_flag = "--force" in sys.argv
    print("[v3_02] Upscaling all 23 unique images to crisp 4K (3840x2160)...")
    upscaled = upscale_all_to_4k(force=force_flag)
    print(f"[v3_02] Ready: {len(upscaled)} 4K PNG images in {IMAGES_DIR}")
