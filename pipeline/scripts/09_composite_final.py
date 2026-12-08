import os
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

import json
import os
import re
import subprocess
import time
from gpu_utils import detect_gpu_ffmpeg

DECODE_ARGS, ENCODE_ARGS, ENCODER_NAME = detect_gpu_ffmpeg()
print(f"09_composite_final GPU config: decode={DECODE_ARGS or ['cpu']}, encode={ENCODER_NAME}", flush=True)

AROLL_DIR = os.path.join(PROJECT_ROOT, ".cache", "beats_aroll")
OV_DIR = os.path.join(PROJECT_ROOT, ".cache", "overlays")
SFX_DIR = os.path.join(PROJECT_ROOT, ".cache", "sfx")
COMP_DIR = os.path.join(PROJECT_ROOT, ".cache", "beats_comp")
OUT_FINAL = os.path.join(PROJECT_ROOT, "Export", "Cultures_Subcultures_Final.mp4")
os.makedirs(COMP_DIR, exist_ok=True)
os.makedirs(os.path.dirname(OUT_FINAL), exist_ok=True)


def probe_duration(path: str) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path],
        capture_output=True, text=True, check=True
    )
    return round(float(res.stdout.strip()), 3)


def main():
    t_all = time.time()
    manifest = json.load(open(os.path.join(AROLL_DIR, "aroll_manifest.json"), "r", encoding="utf-8"))
    schedule = json.load(open(os.path.join(OV_DIR, "overlay_schedule.json"), "r", encoding="utf-8"))

    by_beat = {}
    for job in schedule:
        by_beat.setdefault(job["beat"], []).append(job)

    wipe_path = os.path.join(OV_DIR, "diagonal_wipe.mov")
    wipe_dur = probe_duration(wipe_path)

    sfx_events = []  # (global_time_sec, "pop"|"whoosh")
    comp_files = []
    cum_t = 0.0

    # 3A: Composite transparent overlays onto each Beat MKV
    for b in manifest["beats"]:
        bid = b["beat_id"]
        in_mkv = b["mkv_path"]
        dur = b["actual_dur"]
        out_mkv = os.path.join(COMP_DIR, f"{bid}_comp.mkv")

        ovs = []
        for job in by_beat.get(bid, []):
            ov_file = os.path.join(OV_DIR, f"{job['id']}.mov")
            ov_dur = probe_duration(ov_file)
            off = min(job["offsetSec"], max(0.2, dur - ov_dur - (0.6 if b["has_wipe"] else 0.1)))
            off = round(max(0.15, off), 3)
            ovs.append((ov_file, off, ov_dur))
            sfx_events.append((round(cum_t + off, 3), job.get("sfx", "pop")))

        if b["has_wipe"]:
            w_off = round(max(0.0, dur - wipe_dur), 3)
            ovs.append((wipe_path, w_off, wipe_dur))
            sfx_events.append((round(cum_t + w_off, 3), "whoosh"))

        if not ovs:
            comp_files.append(in_mkv)
        else:
            cmd = ["ffmpeg", "-y", "-i", in_mkv]
            for ov_file, _, _ in ovs:
                cmd.extend(["-i", ov_file])

            fparts = []
            prev = "[0:v]"
            for idx, (_, off, ov_dur) in enumerate(ovs, start=1):
                end_t = round(off + ov_dur, 3)
                fparts.append(f"[{idx}:v]setpts=PTS-STARTPTS+{off}/TB[ov{idx}]")
                out_lbl = f"[v{idx}]"
                fparts.append(
                    f"{prev}[ov{idx}]overlay=0:0:format=auto:eof_action=pass:enable='between(t,{off},{end_t})'{out_lbl}"
                )
                prev = out_lbl

            fc = ";".join(fparts)
            cmd.extend([
                "-filter_complex", fc,
                "-map", prev, "-map", "0:a",
                *ENCODE_ARGS,
                "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "copy",
                out_mkv,
            ])
            t0 = time.time()
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode != 0:
                print(f"Composite error on {bid}:\n{res.stderr[-1000:]}")
                raise RuntimeError(bid)
            print(f"Composited {bid} ({len(ovs)} overlays) in {time.time()-t0:.1f}s", flush=True)
            comp_files.append(out_mkv)

        cum_t = round(cum_t + dur, 3)

    # Prepare EndCard with silent 48kHz stereo audio track matching video profile
    end_src = os.path.join(OV_DIR, "end_card.mp4")
    end_dur = probe_duration(end_src)
    end_mkv = os.path.join(COMP_DIR, "end_card.mkv")
    subprocess.run([
        "ffmpeg", "-y", "-i", end_src, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
        "-t", str(end_dur),
        *ENCODE_ARGS, "-pix_fmt", "yuv420p", "-r", "30",
        "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2",
        "-shortest", end_mkv
    ], capture_output=True, text=True, check=True)
    comp_files.append(end_mkv)
    sfx_events.append((round(cum_t + 0.05, 3), "pop"))

    # 3B: Concatenate all composited beats + EndCard into video master + raw dialogue WAV
    concat_list = os.path.join(COMP_DIR, "concat_list.txt")
    with open(concat_list, "w", encoding="utf-8") as f:
        for p in comp_files:
            p_fwd = p.replace("\\", "/")
            f.write(f"file '{p_fwd}'\n")

    master_vid = os.path.join(COMP_DIR, "master_video.mkv")
    raw_dlg = os.path.join(COMP_DIR, "dialogue_raw.wav")
    print("Concatenating 21 beats + EndCard...", flush=True)
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_list,
        "-c:v", "copy", "-an", master_vid
    ], capture_output=True, text=True, check=True)
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_list,
        "-vn", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", raw_dlg
    ], capture_output=True, text=True, check=True)

    # 3C: 2-Pass Loudnorm (-14.2 LUFS, TP -1.5 dBTP) + highpass=80 + gentle vocal compression
    pre_chain = "highpass=f=80,acompressor=threshold=-20dB:ratio=2.2:attack=10:release=120"
    print("Running loudnorm Pass 1 on full dialogue...", flush=True)
    p1 = subprocess.run([
        "ffmpeg", "-y", "-i", raw_dlg,
        "-af", f"{pre_chain},loudnorm=I=-14.2:LRA=5.0:TP=-1.5:print_format=json",
        "-f", "null", "-"
    ], capture_output=True, text=True, check=True)
    m_json = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.S)
    stats = json.loads(m_json.group(0))
    print("Loudnorm input stats:", stats["input_i"], "LUFS, TP:", stats["input_tp"])

    norm_dlg = os.path.join(COMP_DIR, "dialogue_norm.wav")
    ln_filter = (
        f"{pre_chain},loudnorm=I=-14.2:LRA=5.0:TP=-1.5:"
        f"measured_I={stats['input_i']}:measured_LRA={stats['input_lra']}:"
        f"measured_TP={stats['input_tp']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}"
    )
    subprocess.run([
        "ffmpeg", "-y", "-i", raw_dlg, "-af", ln_filter,
        "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", norm_dlg
    ], capture_output=True, text=True, check=True)

    # 3D: Mix SFX onto normalized dialogue + final H.264/AAC MP4 mux
    print(f"Mixing {len(sfx_events)} SFX triggers...", flush=True)
    whoosh_wav = os.path.join(SFX_DIR, "whoosh.wav")
    pop_wav = os.path.join(SFX_DIR, "pop.wav")

    mix_cmd = ["ffmpeg", "-y", "-i", norm_dlg]
    mix_parts = []
    mix_labels = ["[0:a]"]
    for idx, (t_sec, kind) in enumerate(sfx_events, start=1):
        sfx_file = whoosh_wav if kind == "whoosh" else pop_wav
        mix_cmd.extend(["-i", sfx_file])
        delay_ms = int(round(t_sec * 1000))
        mix_parts.append(f"[{idx}:a]adelay={delay_ms}|{delay_ms}[s{idx}]")
        mix_labels.append(f"[s{idx}]")

    n_mix = len(mix_labels)
    mix_fc = (
        ";".join(mix_parts)
        + f";{''.join(mix_labels)}amix=inputs={n_mix}:duration=first:normalize=0,"
        + "volume=-1.3dB,alimiter=limit=0.84:level=disabled:attack=5:release=50[aout]"
    )
    final_audio = os.path.join(COMP_DIR, "final_audio.wav")
    mix_cmd.extend([
        "-filter_complex", mix_fc, "-map", "[aout]",
        "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", final_audio
    ])
    subprocess.run(mix_cmd, capture_output=True, text=True, check=True)

    print("Muxing final MP4 ->", OUT_FINAL, flush=True)
    subprocess.run([
        "ffmpeg", "-y", "-i", master_vid, "-i", final_audio,
        "-map", "0:v", "-map", "1:a",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-movflags", "+faststart",
        OUT_FINAL
    ], capture_output=True, text=True, check=True)

    final_dur = probe_duration(OUT_FINAL)
    print(f"FINAL EXPORT COMPLETE: {OUT_FINAL} ({final_dur:.2f}s / {final_dur/60:.2f}m) in {time.time()-t_all:.1f}s")


if __name__ == "__main__":
    main()
