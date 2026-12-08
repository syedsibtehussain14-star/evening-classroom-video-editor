import os
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

import json
import os
import subprocess
import time
from gpu_utils import detect_gpu_ffmpeg, resolve_raw_video

DECODE_ARGS, ENCODE_ARGS, ENCODER_NAME = detect_gpu_ffmpeg()
print(f'08_render_aroll GPU config: decode={DECODE_ARGS or ["cpu"]}, encode={ENCODER_NAME}', flush=True)

EDL_PATH = os.path.join(PROJECT_ROOT, ".cache", "edl_cultures.json")
OUT_DIR = os.path.join(PROJECT_ROOT, ".cache", "beats_aroll")
os.makedirs(OUT_DIR, exist_ok=True)

ZOOM_FILTERS = {
    1: "fps=30,scale=1920:1080:flags=lanczos,eq=contrast=1.04:saturation=1.06:brightness=0.01,setsar=1,format=yuv420p",
    2: "fps=30,crop=1628:916:146:130,scale=1920:1080:flags=lanczos,eq=contrast=1.05:saturation=1.06:brightness=0.01,setsar=1,format=yuv420p",
    3: "fps=30,crop=1392:783:230:230,scale=1920:1080:flags=lanczos,eq=contrast=1.06:saturation=1.07:brightness=0.01,setsar=1,format=yuv420p",
}

# Beat-specific tier patterns (cycled/paced every ~4.5s on cut boundaries)
BEAT_PATTERNS = {
    "B01": [1, 2, 3],
    "B02": [2, 1, 2],
    "B03": [2, 3, 2, 3],
    "B04": [2, 3],
    "B05": [1, 2, 1, 2],
    "B06": [2, 3, 2],
    "B07": [1, 2, 3, 2],
    "B08": [2, 3, 2],
    "B09": [1, 2, 1],
    "B10": [2, 3, 2],
    "B11": [1, 3, 2],
    "B12": [2, 1, 2],
    "B13": [2, 3, 2],
    "B14": [1, 2, 3, 2],
    "B15": [2, 3, 1, 2],
    "B16": [2, 3, 2],
    "B17": [2, 3, 2, 3],
    "B18": [1, 2, 3, 2],
    "B19": [2, 1, 2],
    "B20": [2, 3, 2],
    "B21": [1, 2],
}


def pick_tiers(beat_id: str, clips: list[dict]) -> list[int]:
    pattern = BEAT_PATTERNS.get(beat_id, [1, 2])
    tiers = []
    p_idx = 0
    since_switch = 0.0
    for i, c in enumerate(clips):
        if i > 0 and since_switch >= 4.2:
            p_idx = (p_idx + 1) % len(pattern)
            since_switch = 0.0
        tiers.append(pattern[p_idx])
        since_switch += c["dur"]
    # For B04, B11, B21 end punch/emphasis
    if beat_id == "B04" and len(tiers) >= 2:
        tiers[-1] = 3
        tiers[-2] = 3
    if beat_id == "B21" and len(tiers) >= 2:
        tiers[-1] = 2
        tiers[-2] = 2
    return tiers


def probe_duration(path: str) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path],
        capture_output=True, text=True, check=True
    )
    return round(float(res.stdout.strip()), 3)


def render_beat(beat: dict):
    bid = beat["beat_id"]
    clip_name = beat["clip"]
    src_path = resolve_raw_video(clip_name)
    out_path = os.path.join(OUT_DIR, f"{bid}.mp4")

    clips = beat["merged_clips"]
    tiers = pick_tiers(bid, clips)
    has_wipe = "Diagonal Stripe Wipe" in beat["transition_out"]

    cmd = ["ffmpeg", "-y"]
    filter_parts = []
    concat_inputs = []

    for i, c in enumerate(clips):
        s = c["start"]
        e = c["end"]
        dur_frames = max(6, round((e - s) * 30.0))
        dur_f = round(dur_frames / 30.0, 6)
        pre_seek = max(0.0, round(s - 1.8, 3))
        trim_s = round(s - pre_seek, 6)
        read_dur = round(trim_s + dur_f + 0.5, 3)

        cmd.extend([*DECODE_ARGS, "-ss", str(pre_seek), "-t", str(read_dur), "-i", src_path])

        zf = ZOOM_FILTERS[tiers[i]]
        fade_out_st = max(0.02, round(dur_f - 0.012, 6))
        filter_parts.append(
            f"[{i}:v]trim=start={trim_s}:duration={dur_f},setpts=PTS-STARTPTS,{zf}[v{i}];"
            f"[{i}:a]atrim=start={trim_s}:duration={dur_f},asetpts=PTS-STARTPTS,"
            f"aformat=sample_rates=48000:channel_layouts=stereo,"
            f"afade=t=in:st=0:d=0.012,afade=t=out:st={fade_out_st}:d=0.012[a{i}]"
        )
        concat_inputs.append(f"[v{i}][a{i}]")

    n = len(clips)
    fc = ";".join(filter_parts) + f";{''.join(concat_inputs)}concat=n={n}:v=1:a=1[vcat][acat]"

    if has_wipe:
        # Add 0.45s (14 frames -> 0.466667s) clean transition hold at the end of beat
        wipe_dur = round(14 / 30.0, 6)
        fc += (
            f";[vcat]tpad=stop_mode=clone:stop_duration={wipe_dur}[vout]"
            f";[acat]apad=pad_dur={wipe_dur}[aout]"
        )
        vmap, amap = "[vout]", "[aout]"
    else:
        vmap, amap = "[vcat]", "[acat]"

    cmd.extend([
        "-filter_complex", fc,
        "-map", vmap, "-map", amap,
        *ENCODE_ARGS,
        "-pix_fmt", "yuv420p", "-r", "30",
        "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        out_path,
    ])
    # Note: MP4 container doesn't support pcm_s16le cleanly in all players, use .mkv or aac 320k for intermediate!
    # Let's use .mkv for lossless/high-quality intermediate with PCM audio!
    out_mkv = out_path.replace(".mp4", ".mkv")
    cmd[-1] = out_mkv

    t0 = time.time()
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"ERROR on {bid}:\n{res.stderr[-1000:]}")
        raise RuntimeError(f"Failed {bid}")

    actual_dur = probe_duration(out_mkv)
    print(f"Rendered {bid}: {n} cuts, wipe={has_wipe}, dur={actual_dur:.3f}s in {time.time()-t0:.1f}s", flush=True)
    return {
        "beat_id": bid,
        "mkv_path": out_mkv,
        "actual_dur": actual_dur,
        "has_wipe": has_wipe,
        "tiers": tiers,
    }


def main():
    t_all = time.time()
    with open(EDL_PATH, "r", encoding="utf-8") as f:
        edl = json.load(f)

    manifest = []
    cum = 0.0
    for b in edl["beats"]:
        info = render_beat(b)
        info["out_start"] = round(cum, 3)
        cum = round(cum + info["actual_dur"], 3)
        info["out_end"] = cum
        manifest.append(info)

    man_path = os.path.join(OUT_DIR, "aroll_manifest.json")
    with open(man_path, "w", encoding="utf-8") as f:
        json.dump({"total_dur": cum, "beats": manifest}, f, indent=2)
    print(f"ALL 21 BEATS A-ROLL RENDERED: {cum:.2f}s ({cum/60:.2f}m) in {time.time()-t_all:.1f}s", flush=True)


if __name__ == "__main__":
    main()
