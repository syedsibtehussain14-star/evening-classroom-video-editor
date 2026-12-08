import os
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

import json, os, wave
import numpy as np
import whisper

TRANS_DIR = os.path.join(PROJECT_ROOT, ".cache", "transcripts")
AUDIO_DIR = os.path.join(PROJECT_ROOT, ".cache", "raw_audio")

def load_wav(path):
    with wave.open(path, "rb") as wf:
        sr = wf.getframerate()
        data = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    return sr, data

def main():
    model = whisper.load_model("medium", device="cuda")
    targets = [
        ("IMG_6800", [(208, 268), (690, 785)]),
        ("IMG_6801", [(15, 115), (408, 445)]),
    ]
    pieces = []
    mapping = []
    cur_c = 0.0
    sr_ref = 16000
    gap = np.zeros(int(0.4 * sr_ref), dtype=np.float32)

    for clip, ranges in targets:
        with open(os.path.join(TRANS_DIR, f"{clip}.json"), "r", encoding="utf-8") as f:
            meta = json.load(f)
        sr, audio = load_wav(os.path.join(AUDIO_DIR, f"{clip}.wav"))
        for r_s, r_e in ranges:
            for _, _, os_, oe in meta["mapping"]:
                if oe > r_s and os_ < r_e:
                    seg = audio[int(os_*sr):int(oe*sr)]
                    if len(seg) < int(0.4 * sr):
                        continue
                    peak = np.max(np.abs(seg)) + 1e-6
                    if peak < 0.35:
                        seg = np.clip(seg * (0.45 / peak), -1.0, 1.0)
                    dur = len(seg) / sr
                    pieces.append(seg)
                    mapping.append((clip, cur_c, cur_c + dur, os_, oe))
                    cur_c += dur
                    pieces.append(gap)
                    cur_c += 0.4

    compact = np.concatenate(pieces)
    print(f"Compact clarifying audio: {len(compact)/sr_ref:.1f}s ({len(mapping)} chunks)", flush=True)
    res = model.transcribe(compact, language="ur", fp16=True, condition_on_previous_text=False)
    out = []
    for seg in res.get("segments", []):
        cs, ce = seg["start"], seg["end"]
        matched = [m for m in mapping if m[2] > cs - 0.05 and m[1] < ce + 0.05]
        clip_name = matched[0][0] if matched else "?"
        orig_s = matched[0][3] if matched else 0
        orig_e = matched[-1][4] if matched else 0
        out.append({
            "clip": clip_name,
            "start": orig_s,
            "end": orig_e,
            "text": seg["text"].strip(),
        })
    out_path = os.path.join(TRANS_DIR, "clarified_regions.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("Saved", out_path, len(out), "segments")

if __name__ == "__main__":
    main()
