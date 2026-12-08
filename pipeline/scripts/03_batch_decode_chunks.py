import json
import os
import re
import subprocess
import time
import wave
import numpy as np
import torch
import whisper

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
AUDIO_DIR = os.path.join(PROJECT_ROOT, ".cache", "raw_audio")
TRANS_DIR = os.path.join(PROJECT_ROOT, ".cache", "transcripts")


def ensure_fine_intervals(fine_path: str):
    if os.path.exists(fine_path):
        return
    out = {}
    for name in ["IMG_6799", "IMG_6800", "IMG_6801"]:
        p = os.path.join(AUDIO_DIR, f"{name}.wav")
        res = subprocess.run(
            ["ffmpeg", "-i", p, "-af", "silencedetect=noise=-36dB:d=0.28", "-f", "null", "-"],
            capture_output=True, text=True
        )
        m_dur = re.search(r"Duration:\s*(\d+):(\d+):([0-9.]+)", res.stderr)
        dur = int(m_dur.group(1)) * 3600 + int(m_dur.group(2)) * 60 + float(m_dur.group(3))
        starts = [float(x) for x in re.findall(r"silence_start:\s*([0-9.]+)", res.stderr)]
        ends = [float(x) for x in re.findall(r"silence_end:\s*([0-9.]+)", res.stderr)]
        sils = [(s, ends[i] if i < len(ends) else dur) for i, s in enumerate(starts)]
        sp, cur = [], 0.0
        for s, e in sils:
            if s > cur + 0.05:
                sp.append([round(max(0.0, cur - 0.08), 3), round(min(dur, s + 0.08), 3)])
            cur = e
        if cur < dur - 0.05:
            sp.append([round(max(0.0, cur - 0.08), 3), round(dur, 3)])
        merged = []
        for s, e in sp:
            if merged and s <= merged[-1][1] + 0.12:
                merged[-1][1] = max(merged[-1][1], e)
            else:
                merged.append([s, e])
        out[name] = {
            "duration": round(dur, 3),
            "intervals": merged,
            "speech_total": round(sum(e - s for s, e in merged), 3),
        }
    with open(fine_path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)


def load_wav(path):
    with wave.open(path, "rb") as wf:
        sr = wf.getframerate()
        data = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    return sr, data


def main():
    t0 = time.time()
    fine_path = os.path.join(TRANS_DIR, "fine_intervals.json")
    ensure_fine_intervals(fine_path)
    fine = json.load(open(fine_path, "r", encoding="utf-8"))
    model = whisper.load_model("base", device="cuda")
    options = whisper.DecodingOptions(language="ur", fp16=True, without_timestamps=True)

    results = {}
    for clip in ["IMG_6799", "IMG_6800", "IMG_6801"]:
        tc = time.time()
        sr, audio = load_wav(os.path.join(AUDIO_DIR, f"{clip}.wav"))
        intervals = fine[clip]["intervals"]
        mels = []
        valid_indices = []
        for idx, (s, e) in enumerate(intervals):
            seg = audio[int(s * sr):int(e * sr)]
            if len(seg) < int(0.25 * sr):
                continue
            peak = np.max(np.abs(seg)) + 1e-6
            if peak < 0.35:
                seg = np.clip(seg * (0.45 / peak), -1.0, 1.0)
            seg_pad = whisper.pad_or_trim(torch.from_numpy(seg))
            mel = whisper.log_mel_spectrogram(seg_pad, n_mels=model.dims.n_mels)
            mels.append(mel)
            valid_indices.append(idx)

        decoded = {}
        batch_size = 8
        for b in range(0, len(mels), batch_size):
            batch_mels = torch.stack(mels[b:b + batch_size]).to("cuda")
            res = whisper.decode(model, batch_mels, options)
            for j, r in enumerate(res):
                idx = valid_indices[b + j]
                decoded[idx] = {
                    "text": r.text.strip(),
                    "no_speech_prob": round(r.no_speech_prob, 3),
                    "avg_logprob": round(r.avg_logprob, 3),
                }

        clip_rows = []
        for idx, (s, e) in enumerate(intervals):
            d = decoded.get(idx, {"text": "", "no_speech_prob": 1.0, "avg_logprob": -9.9})
            clip_rows.append({
                "idx": idx,
                "start": s,
                "end": e,
                "dur": round(e - s, 3),
                **d,
            })
        results[clip] = clip_rows
        print(f"{clip}: decoded {len(clip_rows)} chunks in {time.time()-tc:.1f}s", flush=True)

    out_json = os.path.join(TRANS_DIR, "per_chunk_medium.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    out_txt = os.path.join(TRANS_DIR, "per_chunk_medium.txt")
    with open(out_txt, "w", encoding="utf-8") as f:
        for clip, rows in results.items():
            f.write(f"\n=== {clip} ({len(rows)} chunks) ===\n")
            for r in rows:
                f.write(f"  {r['idx']:03d} [{r['start']:7.2f} -> {r['end']:7.2f}] ({r['dur']:4.2f}s) nsp={r['no_speech_prob']:.2f}: {r['text']}\n")

    print(f"ALL DONE in {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
