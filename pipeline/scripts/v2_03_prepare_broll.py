import glob
import os
import subprocess
import time
from gpu_utils import detect_gpu_ffmpeg

_, ENCODE_ARGS, ENCODER_NAME = detect_gpu_ffmpeg()
print(f"v2_03_prepare_broll GPU encoder: {ENCODER_NAME}", flush=True)

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
IMG_DIR = os.path.join(PROJECT_ROOT, "Raw photages", "Images")
VID_DIR = os.path.join(PROJECT_ROOT, "Raw photages", "Video")
os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(VID_DIR, exist_ok=True)

# Optional external source directory for raw .jpg imports; falls back to Raw photages/Images
ARTIFACT_DIR = os.environ.get("BROLL_SOURCE_DIR", "")

STEMS = [
    ("01_intro_diverse_people", "in"),
    ("02_cricket_stadium_crowd", "pan_right"),
    ("03_art_gallery_exhibition", "in"),
    ("04_anarkali_bazaar_vs_boutique", "pan_left"),
    ("05_burger_cafe_lifestyle", "in"),
    ("06_pakistan_cultural_tapestry", "out"),
    ("07_cinema_blockbuster_crowd", "in"),
    ("08_civic_movement_posters", "pan_right"),
    ("09_agrarian_harvest_fields", "pan_left"),
    ("10_samosa_cricket_chai_table", "out"),
]


def import_and_render():
    t0 = time.time()
    for stem, motion in STEMS:
        dst_png = os.path.join(IMG_DIR, f"{stem}.png")
        if not os.path.exists(dst_png):
            matches = sorted(glob.glob(os.path.join(ARTIFACT_DIR, f"{stem}*.jpg")))
            if not matches:
                raise FileNotFoundError(f"Missing generated image for {stem}")
            src_jpg = matches[-1]
            subprocess.run([
                "ffmpeg", "-y", "-i", src_jpg,
                "-vf", "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080",
                dst_png
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print("Saved 1080p PNG:", dst_png)

        # Render smooth 4.0s (120 frames) Ken Burns motion B-roll clip into Raw photages/Video/
        dst_mp4 = os.path.join(VID_DIR, f"broll_{stem}.mp4")
        # Upscale 2x before zoompan to eliminate jitter on slow pans
        if motion == "in":
            zp = "zoompan=z='min(zoom+0.0008,1.10)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=120:s=1920x1080:fps=30"
        elif motion == "out":
            zp = "zoompan=z='if(lte(on,1),1.10,max(1.00,zoom-0.0008))':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=120:s=1920x1080:fps=30"
        elif motion == "pan_right":
            zp = "zoompan=z='1.08':x='(iw-iw/zoom)*(on/120)':y='ih/2-(ih/zoom/2)':d=120:s=1920x1080:fps=30"
        else:
            zp = "zoompan=z='1.08':x='(iw-iw/zoom)*(1-on/120)':y='ih/2-(ih/zoom/2)':d=120:s=1920x1080:fps=30"

        vf = (
            f"scale=3840:2160,{zp},"
            "eq=contrast=1.07:saturation=1.10,"
            "vignette=angle=PI/6,"
            "format=yuv420p"
        )
        subprocess.run([
            "ffmpeg", "-y", "-i", dst_png, "-vf", vf,
            *ENCODE_ARGS,
            "-r", "30", "-t", "4.0", "-movflags", "+faststart",
            dst_mp4
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("Rendered B-roll video:", dst_mp4, flush=True)

    print(f"Prepared 10 Images + 10 B-Roll Videos in {time.time()-t0:.1f}s")


if __name__ == "__main__":
    import_and_render()
