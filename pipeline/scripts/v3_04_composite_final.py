"""
v3 Step 4: Render Clause-Duration 4K->1080p B-Roll Clips, Composite All Beats,
Insert Intro & Outro, Score Sound Effects & Master Audio to Final v3 Export.

Reads `.cache/v3_beats_aroll/aroll_manifest.json` and `.cache/v3_cues_synced.json`,
renders every exact-duration Ken Burns B-roll via `v3_02_upscale_prepare_broll`,
composites all beats cleanly with GPU encoding, masters dialogue (-14.0 LUFS),
and exports `Export/EveningClassroom_Cultures_v3_Final.mp4`.
"""

import json
import re
import subprocess
import sys
import time
import wave
from pathlib import Path

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
sys.path.insert(0, str(SCRIPT_DIR))

import gpu_utils  # noqa: E402
import v3_02_upscale_prepare_broll as v3_broll  # noqa: E402

AROLL_MANIFEST = PROJECT_ROOT / ".cache" / "v3_beats_aroll" / "aroll_manifest.json"
CUES_PLAN = PROJECT_ROOT / ".cache" / "v3_cues_synced.json"
COMP_DIR = PROJECT_ROOT / ".cache" / "v3_beats_comp"
EXPORT_PATH = PROJECT_ROOT / "Export" / "EveningClassroom_Cultures_v3_Final.mp4"

INTRO_VIDEO = PROJECT_ROOT / "Raw photages" / "Intro Folder" / "EveningClassroom_IndiaPakistan_Intro.mp4"
OUTRO_VIDEO = PROJECT_ROOT / "Raw photages" / "vector animatons" / "V08_EveningClassroom_Outro.mp4"
WIPE_MOV = PROJECT_ROOT / ".cache" / "overlays" / "diagonal_wipe.mov"
SND_DIR = PROJECT_ROOT / "Raw photages" / "Sounds" / "Slide opening and closing sounds"

WIPE_PAD_SEC = 14.0 / 30.0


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


def normalize_standalone_video(src: Path, dst: Path, encode_args: list[str]) -> float:
    if not dst.exists() or dst.stat().st_size < 50_000:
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
                "fps=30,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1,format=yuv420p",
                "-an",
                *encode_args,
                "-color_primaries",
                "bt709",
                "-color_trc",
                "bt709",
                "-colorspace",
                "bt709",
                str(dst),
            ],
            check=True,
        )
    return probe_duration(dst)


def composite_beat_video(
    beat_info: dict,
    cues: list[dict],
    out_mkv: Path,
    encode_args: list[str],
    force: bool = False,
) -> tuple[float, list[tuple[float, str]]]:
    src_mkv = PROJECT_ROOT / beat_info["path"]
    actual_dur = float(beat_info["actual_dur"])
    has_wipe = bool(beat_info["has_wipe_pad"])
    speech_dur = float(beat_info["speech_dur"])
    safe_max = max(0.5, speech_dur - 0.05)

    local_sfx: list[tuple[float, str]] = []
    valid_cues: list[tuple[float, float, str, Path]] = []

    for c in cues:
        st = float(c["start"])
        en = min(float(c["end"]), safe_max)
        if en - st < 0.35:
            continue
        asset_path = PROJECT_ROOT / c["path"]
        if not asset_path.exists():
            raise FileNotFoundError(f"Missing scheduled asset: {asset_path}")
        valid_cues.append((st, en, c["kind"], asset_path))
        sfx_kind = c.get("sfx", "none")
        if sfx_kind == "pop":
            local_sfx.append((st, "pop"))
        elif sfx_kind == "slide":
            local_sfx.append((st, "slide_open"))
            close_t = en - 0.14
            if close_t > st + 0.45:
                local_sfx.append((close_t, "slide_close"))

    wipe_st = max(0.0, actual_dur - WIPE_PAD_SEC)
    if has_wipe:
        local_sfx.append((wipe_st, "wipe"))

    if out_mkv.exists() and not force and out_mkv.stat().st_size > 100_000:
        return probe_duration(out_mkv), local_sfx

    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(src_mkv)]
    filter_parts: list[str] = []
    prev_v = "0:v"
    in_idx = 1

    for idx, (st, end_t, kind, path) in enumerate(valid_cues):
        cmd += ["-i", str(path)]
        ov_lbl = f"ov{idx}"
        out_lbl = f"vstage{idx}"
        target_dur = round(end_t - st, 4)
        native_dur = probe_duration(path)

        if kind == "full":
            pad_tail = max(0.0, target_dur - native_dur)
            pad_filt = f",tpad=stop_mode=clone:stop_duration={pad_tail:.4f}" if pad_tail > 0.02 else ""
            filter_parts.append(
                f"[{in_idx}:v]fps=30,scale=1920:1080:force_original_aspect_ratio=increase,"
                f"crop=1920:1080,setsar=1{pad_filt},trim=0:{target_dur:.4f},"
                f"setpts=PTS-STARTPTS+{st:.4f}/TB[{ov_lbl}]"
            )
            filter_parts.append(
                f"[{prev_v}][{ov_lbl}]overlay=0:0:eof_action=pass:"
                f"enable='between(t,{st:.4f},{end_t:.4f})'[{out_lbl}]"
            )
        else:
            filter_parts.append(
                f"[{in_idx}:v]fps=30,setpts=PTS-STARTPTS+{st:.4f}/TB[{ov_lbl}]"
            )
            filter_parts.append(
                f"[{prev_v}][{ov_lbl}]overlay=0:0:format=auto:eof_action=pass:"
                f"enable='between(t,{st:.4f},{end_t:.4f})'[{out_lbl}]"
            )
        prev_v = out_lbl
        in_idx += 1

    if has_wipe:
        cmd += ["-i", str(WIPE_MOV)]
        filter_parts.append(f"[{in_idx}:v]fps=30,setpts=PTS-STARTPTS+{wipe_st:.4f}/TB[vwipe]")
        filter_parts.append(
            f"[{prev_v}][vwipe]overlay=0:0:format=auto:eof_action=pass:"
            f"enable='between(t,{wipe_st:.4f},{actual_dur:.4f})'[v_final_pre]"
        )
        prev_v = "v_final_pre"

    if filter_parts:
        filter_parts.append(f"[{prev_v}]format=yuv420p[vout]")
        cmd += ["-filter_complex", ";".join(filter_parts), "-map", "[vout]"]
    else:
        cmd += ["-map", "0:v", "-vf", "format=yuv420p"]

    cmd += [
        "-an",
        *encode_args,
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "bt709",
        str(out_mkv),
    ]
    subprocess.run(cmd, check=True)
    return probe_duration(out_mkv), local_sfx


def _extract_wav_48k_stereo(src: Path, dst_wav: Path) -> np.ndarray:
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(src),
            "-vn",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-c:a",
            "pcm_s16le",
            str(dst_wav),
        ],
        check=True,
    )
    return _read_wav_f32(dst_wav)


def _read_wav_f32(wav_path: Path) -> np.ndarray:
    with wave.open(str(wav_path), "rb") as wf:
        ch = wf.getnchannels()
        sw = wf.getsampwidth()
        sr = wf.getframerate()
        frames = wf.readframes(wf.getnframes())
    if sr != 48000 or ch != 2 or sw != 2:
        tmp = COMP_DIR / f"_conv_{wav_path.stem}.wav"
        return _extract_wav_48k_stereo(wav_path, tmp)
    arr = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0
    return arr.reshape(-1, 2)


def _write_wav_i16(wav_path: Path, arr: np.ndarray) -> None:
    clipped = np.clip(arr, -1.0, 0.999969)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(48000)
        wf.writeframes(pcm.tobytes())


def _write_wav_i32_headroom(wav_path: Path, arr: np.ndarray, headroom_scale: float = 0.25) -> None:
    scaled = np.clip(arr * headroom_scale, -0.999, 0.999)
    pcm = (scaled * 2147483647.0).astype(np.int32)
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(4)
        wf.setframerate(48000)
        wf.writeframes(pcm.tobytes())


def _apply_fades(arr: np.ndarray, fade_in_s: float, fade_out_s: float, sr: int = 48000) -> np.ndarray:
    out = arr.copy()
    n = out.shape[0]
    fi = min(n, int(round(fade_in_s * sr)))
    fo = min(n, int(round(fade_out_s * sr)))
    if fi > 0:
        out[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 0:
        out[n - fo :] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    return out


def build_dialogue_track(timeline_segments: list[dict], out_norm_wav: Path) -> float:
    sr = 48000
    concat_wav = COMP_DIR / "dialogue_concat.wav"
    proc_wav = COMP_DIR / "dialogue_proc.wav"
    chunks: list[np.ndarray] = []

    for seg in timeline_segments:
        target_n = int(round(seg["dur"] * sr))
        if seg["type"] == "beat":
            seg_wav = COMP_DIR / f"_dlg_{seg['id']}.wav"
            arr = _extract_wav_48k_stereo(PROJECT_ROOT / seg["aroll_path"], seg_wav)
            if arr.shape[0] >= target_n:
                chunks.append(arr[:target_n])
            else:
                pad = np.zeros((target_n - arr.shape[0], 2), dtype=np.float32)
                chunks.append(np.vstack([arr, pad]))
            seg_wav.unlink(missing_ok=True)
        else:
            chunks.append(np.zeros((target_n, 2), dtype=np.float32))

    _write_wav_i16(concat_wav, np.vstack(chunks))
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(concat_wav),
            "-af",
            "highpass=f=80,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2.8:attack=10:release=120:makeup=2",
            "-c:a",
            "pcm_s16le",
            "-ar",
            "48000",
            "-ac",
            "2",
            str(proc_wav),
        ],
        check=True,
    )

    p1 = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            str(proc_wav),
            "-af",
            "loudnorm=I=-14.0:TP=-1.5:LRA=5.0:print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.DOTALL)
    if not m:
        raise RuntimeError(f"Could not parse loudnorm Pass 1 JSON:\n{p1.stderr[-600:]}")
    stats = json.loads(m.group(0))
    print(
        f"[v3_04] Dialogue Pass 1 -> input_i={stats['input_i']} LUFS, "
        f"input_tp={stats['input_tp']} dBTP, input_lra={stats['input_lra']}"
    )

    af2 = (
        f"loudnorm=I=-14.0:TP=-1.5:LRA=5.0:linear=true:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(proc_wav),
            "-af",
            af2,
            "-c:a",
            "pcm_s16le",
            "-ar",
            "48000",
            "-ac",
            "2",
            str(out_norm_wav),
        ],
        check=True,
    )
    return probe_duration(out_norm_wav)


def _overlay_audio(buf: np.ndarray, clip: np.ndarray, start_sample: int, gain: float) -> None:
    if start_sample >= buf.shape[0]:
        return
    avail = min(clip.shape[0], buf.shape[0] - start_sample)
    if avail > 0:
        buf[start_sample : start_sample + avail] += clip[:avail] * gain


def build_music_sfx_and_master(
    dialogue_wav: Path,
    total_dur: float,
    t_intro_start: float,
    intro_dur: float,
    t_outro_start: float,
    outro_dur: float,
    global_sfx: list[tuple[float, str]],
    master_wav: Path,
) -> None:
    sr = 48000
    buf = _read_wav_f32(dialogue_wav)
    target_n = int(round(total_dur * sr))
    if buf.shape[0] < target_n:
        buf = np.vstack([buf, np.zeros((target_n - buf.shape[0], 2), dtype=np.float32)])
    else:
        buf = buf[:target_n]

    hook_raw = _read_wav_f32(SND_DIR / "intro_hook_music.wav")
    hook_n = min(hook_raw.shape[0], int(round(t_intro_start * sr)))
    hook_seg = _apply_fades(hook_raw[:hook_n], 0.30, 0.45, sr)
    _overlay_audio(buf, hook_seg, 0, 0.11)

    intro_wav_tmp = COMP_DIR / "_intro_aud.wav"
    intro_raw = _extract_wav_48k_stereo(INTRO_VIDEO, intro_wav_tmp)
    intro_n = min(intro_raw.shape[0], int(round(intro_dur * sr)))
    intro_seg = _apply_fades(intro_raw[:intro_n], 0.05, 0.12, sr)
    _overlay_audio(buf, intro_seg, int(round(t_intro_start * sr)), 0.88)
    intro_wav_tmp.unlink(missing_ok=True)

    outro_raw = _read_wav_f32(SND_DIR / "outro_music.wav")
    outro_n = min(outro_raw.shape[0], int(round(outro_dur * sr)))
    outro_seg = _apply_fades(outro_raw[:outro_n], 0.25, 0.90, sr)
    _overlay_audio(buf, outro_seg, int(round(t_outro_start * sr)), 0.52)

    sfx_map = {
        "pop": (_read_wav_f32(SND_DIR / "vector_pop.wav"), 0.30),
        "slide_open": (_read_wav_f32(SND_DIR / "slide_open.wav"), 0.26),
        "slide_close": (_read_wav_f32(SND_DIR / "slide_close.wav"), 0.24),
        "wipe": (_read_wav_f32(SND_DIR / "transition_wipe.wav"), 0.34),
    }
    all_sfx = list(global_sfx) + [(t_outro_start, "slide_open")]
    for t_sec, kind in all_sfx:
        clip, vol = sfx_map[kind]
        _overlay_audio(buf, clip, max(0, int(round(t_sec * sr))), vol)

    headroom_wav = COMP_DIR / "master_headroom.wav"
    _write_wav_i32_headroom(headroom_wav, buf, headroom_scale=0.25)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(headroom_wav),
            "-af",
            "volume=4.0,alimiter=limit=0.84:attack=3:release=50:level=disabled",
            "-c:a",
            "pcm_s16le",
            "-ar",
            "48000",
            "-ac",
            "2",
            str(master_wav),
        ],
        check=True,
    )


def main() -> None:
    COMP_DIR.mkdir(parents=True, exist_ok=True)
    EXPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    manifest = json.loads(AROLL_MANIFEST.read_text(encoding="utf-8"))
    plan = json.loads(CUES_PLAN.read_text(encoding="utf-8"))
    _, encode_args, encoder_name = gpu_utils.detect_gpu_ffmpeg()
    print(f"[v3_04] GPU Encoder: {encoder_name}")

    force_all = "--force" in sys.argv
    t0 = time.time()

    # Step 1: Render exact-duration Ken Burns B-roll MP4s from the 4K PNGs
    print(f"[v3_04] Preparing {len(plan['broll_jobs'])} clause-synced 4K->1080p B-roll clips...")
    for bj in plan["broll_jobs"]:
        v3_broll.render_exact_broll(
            stem=bj["stem"],
            dur_sec=float(bj["dur_sec"]),
            motion_idx=int(bj["motion_idx"]),
            out_mp4=PROJECT_ROOT / bj["output_mp4"],
            encode_args=encode_args,
            force=force_all,
        )

    # Step 2: Standalone Intro & Outro
    intro_mkv = COMP_DIR / "SEG_00_INTRO.mkv"
    outro_mkv = COMP_DIR / "SEG_99_OUTRO.mkv"
    intro_dur = normalize_standalone_video(INTRO_VIDEO, intro_mkv, encode_args)
    outro_dur = normalize_standalone_video(OUTRO_VIDEO, outro_mkv, encode_args)
    print(f"[v3_04] Intro={intro_dur:.3f}s | Outro={outro_dur:.3f}s")

    # Step 3: Composite every beat cleanly at exact post-render timestamps
    timeline_segments: list[dict] = []
    global_sfx: list[tuple[float, str]] = []
    video_concat_files: list[Path] = []
    cursor = 0.0
    t_intro_start = 0.0

    for beat in manifest:
        bid = beat["beat_id"]
        cues = plan["beat_cues"].get(bid, [])
        comp_mkv = COMP_DIR / f"comp_{bid}.mkv"
        bt = time.time()
        dur, local_sfx = composite_beat_video(beat, cues, comp_mkv, encode_args, force=force_all)
        for local_t, kind in local_sfx:
            global_sfx.append((cursor + local_t, kind))

        timeline_segments.append(
            {
                "type": "beat",
                "id": bid,
                "aroll_path": beat["path"],
                "comp_path": str(comp_mkv.relative_to(PROJECT_ROOT)),
                "start": round(cursor, 4),
                "dur": round(dur, 4),
            }
        )
        video_concat_files.append(comp_mkv)
        print(
            f"  [comp] {bid}: start={cursor:.2f}s dur={dur:.2f}s cues={len(cues)} "
            f"sfx={len(local_sfx)} ({time.time() - bt:.1f}s)"
        )
        cursor += dur

        if bid == "B01":
            t_intro_start = cursor
            timeline_segments.append(
                {
                    "type": "intro",
                    "id": "INTRO",
                    "start": round(cursor, 4),
                    "dur": round(intro_dur, 4),
                }
            )
            video_concat_files.append(intro_mkv)
            print(f"  [seq]  INTRO inserted at {cursor:.2f}s ({intro_dur:.2f}s)")
            cursor += intro_dur

    t_outro_start = cursor
    timeline_segments.append(
        {"type": "outro", "id": "OUTRO", "start": round(cursor, 4), "dur": round(outro_dur, 4)}
    )
    video_concat_files.append(outro_mkv)
    cursor += outro_dur
    print(f"  [seq]  OUTRO appended at {t_outro_start:.2f}s ({outro_dur:.2f}s) | Total={cursor:.2f}s")

    (COMP_DIR / "v3_timeline.json").write_text(json.dumps(timeline_segments, indent=2), encoding="utf-8")

    # Step 4: Concatenate video stream cleanly
    concat_txt = COMP_DIR / "video_concat.txt"
    with open(concat_txt, "w", encoding="utf-8") as f:
        for p in video_concat_files:
            f.write(f"file '{p.as_posix()}'\n")
    video_master_mkv = COMP_DIR / "video_master.mkv"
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
            str(concat_txt),
            "-c:v",
            "copy",
            str(video_master_mkv),
        ],
        check=True,
    )
    video_total_dur = probe_duration(video_master_mkv)
    print(f"[v3_04] Concatenated video_master.mkv ({video_total_dur:.3f}s)")

    # Step 5: Audio mastering & final mux
    dialogue_norm_wav = COMP_DIR / "dialogue_norm.wav"
    build_dialogue_track(timeline_segments, dialogue_norm_wav)

    master_wav = COMP_DIR / "master_audio.wav"
    print(f"[v3_04] Mixing {len(global_sfx) + 1} SFX events + hook/intro/outro music...")
    build_music_sfx_and_master(
        dialogue_wav=dialogue_norm_wav,
        total_dur=video_total_dur,
        t_intro_start=t_intro_start,
        intro_dur=intro_dur,
        t_outro_start=t_outro_start,
        outro_dur=outro_dur,
        global_sfx=global_sfx,
        master_wav=master_wav,
    )

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(video_master_mkv),
            "-i",
            str(master_wav),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-movflags",
            "+faststart",
            str(EXPORT_PATH),
        ],
        check=True,
    )
    print(f"[v3_04] DONE in {time.time() - t0:.1f}s -> {EXPORT_PATH}")


if __name__ == "__main__":
    main()
