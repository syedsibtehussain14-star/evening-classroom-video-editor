import os
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

import json
import os
import re
import subprocess
import time
import wave
import numpy as np
import whisper
from gpu_utils import resolve_raw_video

AUDIO_DIR = os.path.join(PROJECT_ROOT, ".cache", "raw_audio")
OUT_DIR = os.path.join(PROJECT_ROOT, ".cache", "transcripts")
os.makedirs(OUT_DIR, exist_ok=True)


def get_speech_intervals(wav_path: str, noise_db: int = -36, min_sil: float = 0.45, pad: float = 0.15):
    cmd = [
        "ffmpeg", "-i", wav_path,
        "-af", f"silencedetect=noise={noise_db}dB:d={min_sil}",
        "-f", "null", "-"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    stderr = res.stderr

    m_dur = re.search(r"Duration:\s*(\d+):(\d+):([0-9.]+)", stderr)
    total_dur = int(m_dur.group(1)) * 3600 + int(m_dur.group(2)) * 60 + float(m_dur.group(3))

    starts = [float(x) for x in re.findall(r"silence_start:\s*([0-9.]+)", stderr)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([0-9.]+)", stderr)]

    silences = []
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else total_dur
        silences.append((s, e))

    speeches = []
    cur = 0.0
    for s, e in silences:
        if s > cur + 0.05:
            speeches.append((max(0.0, cur - pad), min(total_dur, s + pad)))
        cur = e
    if cur < total_dur - 0.05:
        speeches.append((max(0.0, cur - pad), total_dur))

    merged = []
    for s, e in speeches:
        if merged and s <= merged[-1][1] + 0.3:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))
    return total_dur, merged


def load_wav_float32(wav_path: str):
    with wave.open(wav_path, "rb") as wf:
        sr = wf.getframerate()
        frames = wf.readframes(wf.getnframes())
        audio = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0
    return sr, audio


def build_compact_audio(sr: int, audio: np.ndarray, intervals, gap_sec: float = 0.35):
    gap = np.zeros(int(gap_sec * sr), dtype=np.float32)
    pieces = []
    mapping = []  # (compact_start, compact_end, orig_start, orig_end)
    cur_c = 0.0
    for s, e in intervals:
        chunk = audio[int(s * sr):int(e * sr)]
        if len(chunk) < int(0.2 * sr):
            continue
        dur = len(chunk) / sr
        pieces.append(chunk)
        mapping.append((cur_c, cur_c + dur, s, s + dur))
        cur_c += dur
        pieces.append(gap)
        cur_c += gap_sec
    if not pieces:
        return np.zeros(0, dtype=np.float32), []
    return np.concatenate(pieces), mapping


def map_time(t: float, mapping):
    for cs, ce, os_, oe in mapping:
        if t <= ce:
            offset = max(0.0, min(t - cs, oe - os_))
            return round(os_ + offset, 3)
    if mapping:
        return round(mapping[-1][3], 3)
    return 0.0


def main():
    os.makedirs(AUDIO_DIR, exist_ok=True)
    for name in ["IMG_6799", "IMG_6800", "IMG_6801"]:
        wav_path = os.path.join(AUDIO_DIR, f"{name}.wav")
        if not os.path.exists(wav_path):
            src_mov = resolve_raw_video(name)
            print(f"Extracting 16kHz audio from {src_mov}...", flush=True)
            subprocess.run([
                "ffmpeg", "-y", "-i", src_mov, "-vn",
                "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1", wav_path
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    t_all = time.time()
    print("Loading whisper medium on cuda...", flush=True)
    model = whisper.load_model("medium", device="cuda")

    for name in ["IMG_6799", "IMG_6800", "IMG_6801"]:
        t0 = time.time()
        wav_path = os.path.join(AUDIO_DIR, f"{name}.wav")
        total_dur, intervals = get_speech_intervals(wav_path)
        sr, audio = load_wav_float32(wav_path)
        compact, mapping = build_compact_audio(sr, audio, intervals)
        print(f"{name}: {len(mapping)} speech chunks -> compact {len(compact)/sr:.1f}s (from {total_dur:.1f}s)", flush=True)

        # Save compact wav for reference
        compact_wav = os.path.join(OUT_DIR, f"{name}_compact.wav")
        with wave.open(compact_wav, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes((np.clip(compact, -1.0, 1.0) * 32767.0).astype(np.int16).tobytes())

        res = model.transcribe(
            compact,
            fp16=True,
            condition_on_previous_text=False,
            no_speech_threshold=0.6,
        )
        segments_out = []
        for seg in res.get("segments", []):
            txt = seg["text"].strip()
            if not txt:
                continue
            segments_out.append({
                "compact_start": round(seg["start"], 3),
                "compact_end": round(seg["end"], 3),
                "start": map_time(seg["start"], mapping),
                "end": map_time(seg["end"], mapping),
                "text": txt,
                "no_speech_prob": round(seg.get("no_speech_prob", 0.0), 3),
            })

        out_json = os.path.join(OUT_DIR, f"{name}.json")
        with open(out_json, "w", encoding="utf-8") as f:
            json.dump({
                "clip": name,
                "duration": round(total_dur, 3),
                "speech_duration": round(sum(e - s for _, _, s, e in mapping), 3),
                "language": res.get("language"),
                "mapping": [[round(a, 3), round(b, 3), round(c, 3), round(d, 3)] for a, b, c, d in mapping],
                "segments": segments_out,
            }, f, ensure_ascii=False, indent=2)

        out_txt = os.path.join(OUT_DIR, f"{name}.txt")
        with open(out_txt, "w", encoding="utf-8") as f:
            for seg in segments_out:
                f.write(f"[{seg['start']:7.2f} -> {seg['end']:7.2f}] {seg['text']}\n")

        print(f"Done {name}: {len(segments_out)} segments, lang={res.get('language')} in {time.time()-t0:.1f}s", flush=True)

    print(f"ALL DONE in {time.time()-t_all:.1f}s", flush=True)


if __name__ == "__main__":
    main()
