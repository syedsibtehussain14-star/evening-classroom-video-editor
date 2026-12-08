import os
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

import json, os, subprocess
from gpu_utils import detect_gpu_ffmpeg, resolve_raw_video

DECODE_ARGS, _, _ = detect_gpu_ffmpeg()

EDL_PATH = os.path.join(PROJECT_ROOT, ".cache", "edl_cultures.json")
THUMBS_DIR = os.path.join(PROJECT_ROOT, "Storyboards", "thumbs")
os.makedirs(THUMBS_DIR, exist_ok=True)

with open(EDL_PATH, "r", encoding="utf-8") as f:
    edl = json.load(f)

for b in edl["beats"]:
    bid = b["beat_id"]
    clip = b["clip"]
    first = b["merged_clips"][0]
    t = round((first["start"] + first["end"]) / 2.0, 2)
    src = resolve_raw_video(clip)
    dst = os.path.join(THUMBS_DIR, f"{bid}.jpg")
    subprocess.run([
        "ffmpeg", "-y", *DECODE_ARGS, "-ss", str(t), "-i", src,
        "-frames:v", "1", "-vf", "scale=480:270", "-q:v", "4",
        dst
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    print(f"{bid}: {clip} @ {t}s -> {dst}")
