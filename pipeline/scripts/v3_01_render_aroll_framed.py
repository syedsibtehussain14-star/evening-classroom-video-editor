"""
v3 Step 1: Render Tightly-Framed Mic-Synced A-Roll Beats (Strict Scale <= 339.1%).

Reads `.cache/edl_cultures.json`, `.cache/mic_sync/mic_sync.json`, and
`.cache/transcripts/per_chunk_medium.json`, applies studio framing inside the
user's <= 339.1% zoom ceiling (1.95x / 2.35x / 2.85x on B01..B20, left-shifted
1.95x on B21 for the split-screen Lecture Overview sidebar), encodes via GPU
(`gpu_utils`), and logs exact post-render beat-local sub-clip timestamps into
`.cache/v3_beats_aroll/aroll_manifest.json`.
"""

import json
import subprocess
import sys
import time
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
sys.path.insert(0, str(SCRIPT_DIR))

import gpu_utils  # noqa: E402

EDL_PATH = PROJECT_ROOT / ".cache" / "edl_cultures.json"
MIC_SYNC_PATH = PROJECT_ROOT / ".cache" / "mic_sync" / "mic_sync.json"
PER_CHUNK_PATH = PROJECT_ROOT / ".cache" / "transcripts" / "per_chunk_medium.json"
MIC_DIR = PROJECT_ROOT / "Raw photages" / "Sounds" / "Mic Recorded Audio"
OUT_DIR = PROJECT_ROOT / ".cache" / "v3_beats_aroll"
MANIFEST_PATH = OUT_DIR / "aroll_manifest.json"

WIPE_PAD_SEC = 14.0 / 30.0  # 0.4667s exact match for 14-frame diagonal_wipe.mov
MAX_ALLOWED_SCALE = 3.391   # User limit: SCALE <= 339.1

# All tiers strictly inside <= 3.391x, eliminating ceiling wall & side door
TIER_PARAMS = {
    1.95: (0.47, 0.68),
    2.35: (0.47, 0.66),
    2.85: (0.47, 0.63),
}
TIER_CYCLE = [1.95, 2.35, 1.95, 2.85, 2.35, 1.95, 2.85, 2.35]


def compute_mic_start(cam_start: float, sync_info: dict) -> float:
    head = sync_info["head_offset_sec"]
    tail = sync_info["tail_offset_sec"]
    cam_dur = sync_info["cam_dur_sec"]
    ratio = 1.0 + ((tail - head) / max(1.0, cam_dur - 180.0))
    return max(0.0, cam_start * ratio + head)


def build_video_filter(idx: int, zoom: float, x_frac: float, y_frac: float) -> str:
    assert zoom <= MAX_ALLOWED_SCALE, f"Zoom {zoom} exceeds {MAX_ALLOWED_SCALE}"
    return (
        f"[{idx}:v]fps=30,scale=1920:1080:force_original_aspect_ratio=increase,"
        f"crop=1920:1080,"
        f"crop=iw/{zoom:.2f}:ih/{zoom:.2f}:"
        f"(iw-iw/{zoom:.2f})*{x_frac:.3f}:(ih-ih/{zoom:.2f})*{y_frac:.3f},"
        f"scale=1920:1080:flags=lanczos,setsar=1,"
        f"eq=contrast=1.05:saturation=1.08:brightness=0.01:gamma=1.02,format=yuv420p"
    )


def build_audio_filter(idx: int, dur: float) -> str:
    fade_out_st = max(0.0, dur - 0.012)
    return (
        f"[{idx}:a]aresample=48000,"
        f"aformat=sample_rates=48000:channel_layouts=stereo,"
        f"afade=t=in:st=0:d=0.012,"
        f"afade=t=out:st={fade_out_st:.4f}:d=0.012"
    )


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def _crop_for_beat_cut(bid: str, cut_idx: int) -> tuple[float, float, float]:
    if bid == "B21":
        # Shift crop right so presenter aligns cleanly in left 58% beside Recap Sidebar
        z = 1.95 if cut_idx % 2 == 0 else 2.20
        return z, 0.66, 0.67
    z = TIER_CYCLE[cut_idx % len(TIER_CYCLE)]
    xf, yf = TIER_PARAMS[z]
    return z, xf, yf


def render_beat_single_pass(
    beat: dict,
    video_path: str,
    mic_path: Path,
    sync_info: dict,
    out_path: Path,
    hw_input_args: list[str],
    encode_args: list[str],
) -> None:
    bid = beat["beat_id"]
    clips = beat["merged_clips"]
    has_wipe = "Diagonal Stripe Wipe" in beat.get("transition_out", "")
    n = len(clips)

    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
    filter_parts = []
    v_labels = []
    a_labels = []

    for i, c in enumerate(clips):
        cam_start = float(c["start"])
        cam_end = float(c["end"])
        dur = round(max(0.10, cam_end - cam_start), 4)
        mic_start = compute_mic_start(cam_start, sync_info)
        zoom, xf, yf = _crop_for_beat_cut(bid, i)

        v_in_idx = 2 * i
        a_in_idx = 2 * i + 1

        cmd += [*hw_input_args, "-ss", f"{cam_start:.4f}", "-t", f"{dur:.4f}", "-i", video_path]
        cmd += ["-ss", f"{mic_start:.4f}", "-t", f"{dur:.4f}", "-i", str(mic_path)]

        v_lbl = f"v{i}"
        a_lbl = f"a{i}"
        filter_parts.append(f"{build_video_filter(v_in_idx, zoom, xf, yf)}[{v_lbl}]")
        filter_parts.append(f"{build_audio_filter(a_in_idx, dur)}[{a_lbl}]")
        v_labels.append(f"[{v_lbl}]")
        a_labels.append(f"[{a_lbl}]")

    v_concat_in = "".join(v_labels)
    a_concat_in = "".join(a_labels)

    if has_wipe:
        filter_parts.append(f"{v_concat_in}concat=n={n}:v=1:a=0[vc_raw]")
        filter_parts.append(f"[vc_raw]tpad=stop_mode=clone:stop_duration={WIPE_PAD_SEC:.4f}[vout]")
        filter_parts.append(f"{a_concat_in}concat=n={n}:v=0:a=1[ac_raw]")
        filter_parts.append(f"[ac_raw]apad=pad_dur={WIPE_PAD_SEC:.4f}[aout]")
    else:
        filter_parts.append(f"{v_concat_in}concat=n={n}:v=1:a=0[vout]")
        filter_parts.append(f"{a_concat_in}concat=n={n}:v=0:a=1[aout]")

    cmd += [
        "-filter_complex",
        ";".join(filter_parts),
        "-map",
        "[vout]",
        "-map",
        "[aout]",
        *encode_args,
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "bt709",
        "-c:a",
        "pcm_s16le",
        "-ar",
        "48000",
        "-ac",
        "2",
        str(out_path),
    ]
    subprocess.run(cmd, check=True)


def render_beat_per_cut_fallback(
    beat: dict,
    video_path: str,
    mic_path: Path,
    sync_info: dict,
    out_path: Path,
    hw_input_args: list[str],
    encode_args: list[str],
) -> list[float]:
    bid = beat["beat_id"]
    clips = beat["merged_clips"]
    has_wipe = "Diagonal Stripe Wipe" in beat.get("transition_out", "")
    tmp_dir = OUT_DIR / f"_tmp_{bid}"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    seg_files: list[Path] = []
    seg_durs: list[float] = []

    for i, c in enumerate(clips):
        cam_start = float(c["start"])
        cam_end = float(c["end"])
        dur = round(max(0.10, cam_end - cam_start), 4)
        mic_start = compute_mic_start(cam_start, sync_info)
        zoom, xf, yf = _crop_for_beat_cut(bid, i)
        is_last = i == (len(clips) - 1)

        seg_path = tmp_dir / f"seg_{i:03d}.mkv"
        vf = build_video_filter(0, zoom, xf, yf)
        af = build_audio_filter(1, dur)

        if has_wipe and is_last:
            fc = (
                f"{vf},tpad=stop_mode=clone:stop_duration={WIPE_PAD_SEC:.4f}[vout];"
                f"{af},apad=pad_dur={WIPE_PAD_SEC:.4f}[aout]"
            )
        else:
            fc = f"{vf}[vout];{af}[aout]"

        cmd = [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            *hw_input_args,
            "-ss",
            f"{cam_start:.4f}",
            "-t",
            f"{dur:.4f}",
            "-i",
            video_path,
            "-ss",
            f"{mic_start:.4f}",
            "-t",
            f"{dur:.4f}",
            "-i",
            str(mic_path),
            "-filter_complex",
            fc,
            "-map",
            "[vout]",
            "-map",
            "[aout]",
            *encode_args,
            "-c:a",
            "pcm_s16le",
            "-ar",
            "48000",
            "-ac",
            "2",
            str(seg_path),
        ]
        subprocess.run(cmd, check=True)
        seg_files.append(seg_path)
        seg_durs.append(probe_duration(seg_path))

    list_file = tmp_dir / "concat.txt"
    with open(list_file, "w", encoding="utf-8") as f:
        for p in seg_files:
            f.write(f"file '{p.as_posix()}'\n")

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(list_file),
            "-c",
            "copy",
            str(out_path),
        ],
        check=True,
    )
    for p in seg_files:
        p.unlink(missing_ok=True)
    list_file.unlink(missing_ok=True)
    tmp_dir.rmdir()
    return seg_durs


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    edl = json.loads(EDL_PATH.read_text(encoding="utf-8"))
    mic_sync = json.loads(MIC_SYNC_PATH.read_text(encoding="utf-8"))
    per_chunk = json.loads(PER_CHUNK_PATH.read_text(encoding="utf-8"))

    hw_input_args, encode_args, encoder_name = gpu_utils.detect_gpu_ffmpeg()
    print(f"[v3_01] GPU Encoder: {encoder_name} | Max Scale Cap: {MAX_ALLOWED_SCALE}x")

    force_all = "--force" in sys.argv
    manifest = []
    t_total = time.time()

    for beat in edl["beats"]:
        bid = beat["beat_id"]
        clip_name = beat["clip"]
        video_path = gpu_utils.resolve_raw_video(clip_name)
        sync_info = mic_sync[clip_name]
        mic_path = MIC_DIR / sync_info["mic_file"]
        out_path = OUT_DIR / f"{bid}.mkv"
        has_wipe = "Diagonal Stripe Wipe" in beat.get("transition_out", "")
        raw_durs = [round(max(0.10, float(c["end"]) - float(c["start"])), 4) for c in beat["merged_clips"]]
        speech_sum = sum(raw_durs)

        seg_durs = None
        if out_path.exists() and not force_all and out_path.stat().st_size > 100_000:
            actual_dur = probe_duration(out_path)
            print(f"  [skip] {bid}: cached ({actual_dur:.2f}s)")
        else:
            t0 = time.time()
            try:
                render_beat_single_pass(
                    beat, video_path, mic_path, sync_info, out_path, hw_input_args, encode_args
                )
            except subprocess.CalledProcessError as exc:
                print(f"  [fallback] {bid}: single-pass failed ({exc}), rendering per-cut...")
                seg_durs = render_beat_per_cut_fallback(
                    beat, video_path, mic_path, sync_info, out_path, hw_input_args, encode_args
                )
            actual_dur = probe_duration(out_path)
            print(
                f"  [ok] {bid} ({len(raw_durs)} cuts): "
                f"edl={speech_sum:.2f}s -> actual={actual_dur:.2f}s in {time.time() - t0:.1f}s"
            )

        # Build exact post-render sub-clip timeline aligned strictly to rendered speech span
        actual_speech_span = max(0.5, actual_dur - (WIPE_PAD_SEC if has_wipe else 0.0))
        if seg_durs:
            # last seg includes WIPE_PAD_SEC if has_wipe
            adj_durs = list(seg_durs)
            if has_wipe and adj_durs:
                adj_durs[-1] = max(0.08, adj_durs[-1] - WIPE_PAD_SEC)
            scale_factor = actual_speech_span / max(0.1, sum(adj_durs))
            used_durs = [d * scale_factor for d in adj_durs]
        else:
            scale_factor = actual_speech_span / max(0.1, speech_sum)
            used_durs = [d * scale_factor for d in raw_durs]

        chunks_by_idx = {c["idx"]: c for c in per_chunk[clip_name]}
        clips_timeline = []
        t_cur = 0.0
        for mc, d in zip(beat["merged_clips"], used_durs):
            idxs = mc["indices"]
            txt = " ".join(chunks_by_idx[i]["text"].strip() for i in idxs if i in chunks_by_idx)
            clips_timeline.append(
                {
                    "indices": idxs,
                    "start": round(t_cur, 4),
                    "end": round(t_cur + d, 4),
                    "dur": round(d, 4),
                    "urdu": txt,
                }
            )
            t_cur += d

        manifest.append(
            {
                "beat_id": bid,
                "path": str(out_path.relative_to(PROJECT_ROOT)),
                "clip": clip_name,
                "mic_file": sync_info["mic_file"],
                "cuts": len(raw_durs),
                "speech_dur": round(actual_speech_span, 4),
                "has_wipe_pad": has_wipe,
                "actual_dur": round(actual_dur, 4),
                "clips_timeline": clips_timeline,
            }
        )

    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[v3_01] Completed {len(manifest)} beats in {time.time() - t_total:.1f}s -> {MANIFEST_PATH}")


if __name__ == "__main__":
    main()
