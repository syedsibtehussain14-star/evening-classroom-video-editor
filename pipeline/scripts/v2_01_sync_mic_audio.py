import json
import os
import subprocess
import wave
import numpy as np

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
VIDEO_DIR = os.path.join(PROJECT_ROOT, "Raw photages", "Video")
MIC_DIR = os.path.join(PROJECT_ROOT, "Raw photages", "Sounds", "Mic Recorded Audio")
CACHE_DIR = os.path.join(PROJECT_ROOT, ".cache", "mic_sync")
os.makedirs(CACHE_DIR, exist_ok=True)

PAIRS = [
    ("IMG_6799", "20260328_012709.aac"),
    ("IMG_6800", "20260328_013420.aac"),
    ("IMG_6801", "20260328_015111.aac"),
]


def to_mono_8k(src_path: str, out_wav: str):
    if os.path.exists(out_wav):
        return
    subprocess.run([
        "ffmpeg", "-y", "-i", src_path, "-vn",
        "-acodec", "pcm_s16le", "-ar", "8000", "-ac", "1", out_wav
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def load_wav(path: str):
    with wave.open(path, "rb") as wf:
        sr = wf.getframerate()
        arr = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    return sr, arr


def to_envelope(arr: np.ndarray, sr: int, env_hz: int = 100) -> np.ndarray:
    step = sr // env_hz
    n_frames = len(arr) // step
    trimmed = arr[:n_frames * step].reshape(n_frames, step)
    env = np.sqrt(np.mean(trimmed ** 2, axis=1))
    # Smooth slightly with 5-tap boxcar
    kernel = np.ones(5, dtype=np.float32) / 5.0
    return np.convolve(env, kernel, mode="same")


def find_env_offset(cam_env: np.ndarray, mic_env: np.ndarray, env_hz: int = 100, max_lag_sec: float = 45.0):
    n_cam = len(cam_env)
    n_mic = len(mic_env)
    n_fft = 1 << (n_cam + n_mic - 1).bit_length()

    c = cam_env - np.mean(cam_env)
    m = mic_env - np.mean(mic_env)

    corr = np.fft.irfft(np.fft.rfft(m, n_fft) * np.conj(np.fft.rfft(c, n_fft)), n_fft)
    max_s = int(max_lag_sec * env_hz)

    pos_corr = corr[:max_s]
    neg_corr = corr[n_fft - max_s:]

    bi_pos = int(np.argmax(pos_corr))
    bi_neg = int(np.argmax(neg_corr))

    if pos_corr[bi_pos] >= neg_corr[bi_neg]:
        lag = bi_pos
        pk = float(pos_corr[bi_pos])
    else:
        lag = -(max_s - bi_neg)
        pk = float(neg_corr[bi_neg])

    norm = float(np.sqrt(np.sum(c ** 2) * np.sum(m ** 2)) + 1e-9)
    return round(lag / env_hz, 3), round(pk / norm, 4)


def refine_offset_local(cam: np.ndarray, mic: np.ndarray, sr: int, rough_offset: float) -> tuple[float, float]:
    # Check +/- 0.15s around rough_offset on first 180s at 8kHz using envelope at 500 Hz
    env_hz = 500
    c_env = to_envelope(cam[:min(len(cam), 240 * sr)], sr, env_hz)
    m_env = to_envelope(mic[:min(len(mic), 260 * sr)], sr, env_hz)

    center = int(round(rough_offset * env_hz))
    win = int(0.30 * env_hz)
    best_lag = center
    best_corr = -1.0
    for lag in range(center - win, center + win + 1):
        if lag >= 0:
            m_seg = m_env[lag:]
            L = min(len(c_env), len(m_seg))
            if L < 500:
                continue
            cs, ms = c_env[:L], m_seg[:L]
        else:
            c_seg = c_env[-lag:]
            L = min(len(c_seg), len(m_env))
            if L < 500:
                continue
            cs, ms = c_seg[:L], m_env[:L]
        cz = cs - np.mean(cs)
        mz = ms - np.mean(ms)
        val = float(np.sum(cz * mz) / (np.sqrt(np.sum(cz ** 2) * np.sum(mz ** 2)) + 1e-9))
        if val > best_corr:
            best_corr = val
            best_lag = lag
    return round(best_lag / env_hz, 4), round(best_corr, 4)


def check_tail_offset(cam: np.ndarray, mic: np.ndarray, sr: int, rough_offset: float) -> tuple[float, float]:
    # Check sync on the last 180s to detect any sample clock drift
    env_hz = 500
    t_start = max(0.0, len(cam) / sr - 180.0)
    s_c = int(t_start * sr)
    s_m = max(0, int((t_start + rough_offset - 1.0) * sr))
    c_env = to_envelope(cam[s_c:], sr, env_hz)
    m_env = to_envelope(mic[s_m:min(len(mic), s_m + 185 * sr)], sr, env_hz)

    best_lag = int(1.0 * env_hz)
    best_corr = -1.0
    for lag in range(int(0.4 * env_hz), int(1.6 * env_hz)):
        m_seg = m_env[lag:]
        L = min(len(c_env), len(m_seg))
        if L < 500:
            continue
        cs, ms = c_env[:L], m_seg[:L]
        cz = cs - np.mean(cs)
        mz = ms - np.mean(ms)
        val = float(np.sum(cz * mz) / (np.sqrt(np.sum(cz ** 2) * np.sum(mz ** 2)) + 1e-9))
        if val > best_corr:
            best_corr = val
            best_lag = lag
    actual_mic_t = (s_m / sr) + (best_lag / env_hz)
    tail_offset = round(actual_mic_t - t_start, 4)
    return tail_offset, round(best_corr, 4)


def main():
    sync_map = {}
    for vid_name, mic_name in PAIRS:
        vid_path = os.path.join(VIDEO_DIR, f"{vid_name}.MOV")
        mic_path = os.path.join(MIC_DIR, mic_name)

        cam_8k = os.path.join(CACHE_DIR, f"{vid_name}_cam8k.wav")
        mic_8k = os.path.join(CACHE_DIR, f"{vid_name}_mic8k.wav")
        to_mono_8k(vid_path, cam_8k)
        to_mono_8k(mic_path, mic_8k)

        sr, cam = load_wav(cam_8k)
        _, mic = load_wav(mic_8k)

        c_env = to_envelope(cam, sr, 100)
        m_env = to_envelope(mic, sr, 100)
        rough, rough_c = find_env_offset(c_env, m_env, 100)
        head_off, head_c = refine_offset_local(cam, mic, sr, rough)
        tail_off, tail_c = check_tail_offset(cam, mic, sr, head_off)
        drift = round(tail_off - head_off, 4)

        sync_map[vid_name] = {
            "mic_file": mic_name,
            "rough_offset_sec": rough,
            "rough_env_corr": rough_c,
            "head_offset_sec": head_off,
            "head_corr": head_c,
            "tail_offset_sec": tail_off,
            "tail_corr": tail_c,
            "clock_drift_sec": drift,
            "cam_dur_sec": round(len(cam) / sr, 3),
            "mic_dur_sec": round(len(mic) / sr, 3),
        }
        print(
            f"{vid_name} <-> {mic_name}: head={head_off:+.4f}s (corr={head_c:.3f}), "
            f"tail={tail_off:+.4f}s (corr={tail_c:.3f}), drift={drift:+.4f}s",
            flush=True
        )

    out_json = os.path.join(CACHE_DIR, "mic_sync.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(sync_map, f, indent=2)
    print("Saved", out_json)


if __name__ == "__main__":
    main()
