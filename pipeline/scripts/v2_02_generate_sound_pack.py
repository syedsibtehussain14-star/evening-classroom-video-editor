import os
import wave
import numpy as np

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SFX_DIR = os.path.join(PROJECT_ROOT, "Raw photages", "Sounds", "Slide opening and closing sounds")
os.makedirs(SFX_DIR, exist_ok=True)
SR = 48000


def save_stereo(path: str, left: np.ndarray, right: np.ndarray | None = None):
    if right is None:
        right = left
    stereo = np.column_stack([np.clip(left, -1.0, 1.0), np.clip(right, -1.0, 1.0)])
    pcm = (stereo * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def normalize_dbfs(sig: np.ndarray, peak_dbfs: float) -> np.ndarray:
    peak = np.max(np.abs(sig)) + 1e-9
    return sig * ((10.0 ** (peak_dbfs / 20.0)) / peak)


def make_slide_open(dur: float = 0.42) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(101)
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    # Bright ascending filtered air + gentle marimba harmonic chime (C5 -> G5)
    noise = rng.standard_normal(n)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    spec = np.fft.rfft(noise)
    band = np.exp(-0.5 * ((freqs - 1500.0) / 850.0) ** 2)
    band[freqs < 180.0] *= freqs[freqs < 180.0] / 180.0
    whoosh = np.fft.irfft(spec * band, n=n) * (np.sin(np.pi * t / dur) ** 1.4) * 0.45

    chime_env = np.exp(-t * 14.0) * (1.0 - np.exp(-t * 250.0))
    chime = (
        0.55 * np.sin(2 * np.pi * 523.25 * t)
        + 0.35 * np.sin(2 * np.pi * 783.99 * np.maximum(0.0, t - 0.04)) * (t >= 0.04)
    ) * chime_env

    sig = normalize_dbfs(whoosh + chime * 0.6, -15.0)
    return sig, sig * 0.96


def make_slide_close(dur: float = 0.32) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(202)
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    # Soft descending air + muted low wooden thump
    noise = rng.standard_normal(n)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    spec = np.fft.rfft(noise)
    band = np.exp(-0.5 * ((freqs - 650.0) / 420.0) ** 2)
    whoosh = np.fft.irfft(spec * band, n=n) * (np.sin(np.pi * t / dur) ** 1.5) * 0.5

    f_drop = 220.0 + 260.0 * np.exp(-t * 42.0)
    thump = np.sin(2 * np.pi * np.cumsum(f_drop) / SR) * np.exp(-t * 26.0) * (1.0 - np.exp(-t * 300.0))

    sig = normalize_dbfs(whoosh + thump * 0.55, -16.5)
    return sig, sig


def make_transition_wipe(dur: float = 0.50) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(303)
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    noise = rng.standard_normal(n)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    spec = np.fft.rfft(noise)
    band = np.exp(-0.5 * ((freqs - 900.0) / 650.0) ** 2) + 0.4 * np.exp(-0.5 * ((freqs - 280.0) / 150.0) ** 2)
    band[freqs < 90.0] *= freqs[freqs < 90.0] / 90.0
    air = np.fft.irfft(spec * band, n=n)
    env = np.sin(np.pi * (t / dur)) ** 1.5
    sub = np.sin(2 * np.pi * (90.0 + 70.0 * np.sin(np.pi * t / dur)) * t) * 0.2
    # Slight stereo sweep left -> right
    pan_l = np.cos(0.5 * np.pi * (t / dur) * 0.6)
    pan_r = np.sin(0.5 * np.pi * (0.4 + 0.6 * (t / dur)))
    base = air * env + sub * env
    l_sig = normalize_dbfs(base * pan_l, -14.5)
    r_sig = normalize_dbfs(base * pan_r, -14.5)
    return l_sig, r_sig


def make_vector_pop(dur: float = 0.16) -> tuple[np.ndarray, np.ndarray]:
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    freq = 280.0 + 520.0 * np.exp(-t * 52.0)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    tone = np.sin(phase) + 0.25 * np.sin(2 * phase)
    env = (1.0 - np.exp(-t * 480.0)) * np.exp(-t * 36.0)
    sig = normalize_dbfs(tone * env, -17.0)
    return sig, sig


def make_upbeat_music(dur: float = 28.0, fade_out: float = 2.0, peak_dbfs: float = -12.0) -> tuple[np.ndarray, np.ndarray]:
    """Synthesize a clean, catchy, warm marimba/pluck/percussion educational groove (116 BPM)."""
    bpm = 116.0
    beat_dur = 60.0 / bpm
    step_dur = beat_dur / 2.0  # 8th notes
    n = int(SR * dur)
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)

    # Catchy major-pentatonic / uplifting educational progression: Cmaj7 - Am7 - Fmaj7 - G6
    chords = [
        [261.63, 329.63, 392.00, 493.88],  # Cmaj7
        [220.00, 261.63, 329.63, 392.00],  # Am7
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [196.00, 246.94, 293.66, 329.63],  # G6
    ]
    bass_roots = [130.81, 110.00, 87.31, 98.00]
    arp_pattern = [0, 2, 1, 3, 2, 1, 3, 2]

    rng = np.random.default_rng(777)
    total_steps = int(dur / step_dur)

    for s_idx in range(total_steps):
        t0 = s_idx * step_dur
        start_i = int(t0 * SR)
        bar_idx = (s_idx // 8) % len(chords)
        step_in_bar = s_idx % 8

        # 1. Warm marimba pluck arp
        note_freq = chords[bar_idx][arp_pattern[step_in_bar]]
        note_len = min(int(0.32 * SR), n - start_i)
        if note_len > 10:
            nt = np.linspace(0.0, note_len / SR, note_len, endpoint=False)
            env = (1.0 - np.exp(-nt * 220.0)) * np.exp(-nt * 11.0)
            pluck = (np.sin(2 * np.pi * note_freq * nt) + 0.25 * np.sin(4 * np.pi * note_freq * nt)) * env * 0.28
            pan = 0.38 if (s_idx % 2 == 0) else 0.62
            left[start_i:start_i + note_len] += pluck * (1.0 - pan) * 1.4
            right[start_i:start_i + note_len] += pluck * pan * 1.4

        # 2. Warm sub bass on beats 0, 3, 4
        if step_in_bar in (0, 3, 4):
            b_freq = bass_roots[bar_idx]
            b_len = min(int(0.45 * SR), n - start_i)
            if b_len > 10:
                bt = np.linspace(0.0, b_len / SR, b_len, endpoint=False)
                b_env = (1.0 - np.exp(-bt * 120.0)) * np.exp(-bt * 6.0)
                bass = (np.sin(2 * np.pi * b_freq * bt) + 0.15 * np.sin(4 * np.pi * b_freq * bt)) * b_env * 0.34
                left[start_i:start_i + b_len] += bass
                right[start_i:start_i + b_len] += bass

        # 3. Soft kick on beats 0 & 4, crisp shaker on off-beats
        if step_in_bar in (0, 4):
            k_len = min(int(0.14 * SR), n - start_i)
            kt = np.linspace(0.0, k_len / SR, k_len, endpoint=False)
            kf = 52.0 + 110.0 * np.exp(-kt * 45.0)
            kick = np.sin(2 * np.pi * np.cumsum(kf) / SR) * np.exp(-kt * 24.0) * 0.38
            left[start_i:start_i + k_len] += kick
            right[start_i:start_i + k_len] += kick
        elif step_in_bar in (2, 6):
            # Soft snap / rim click
            c_len = min(int(0.06 * SR), n - start_i)
            ct = np.linspace(0.0, c_len / SR, c_len, endpoint=False)
            snap = rng.standard_normal(c_len) * np.exp(-ct * 65.0) * 0.12
            left[start_i:start_i + c_len] += snap * 0.9
            right[start_i:start_i + c_len] += snap * 1.1

    # Soft pad chord layer
    t_all = np.linspace(0.0, dur, n, endpoint=False)
    for b_idx in range(int(dur / (4 * beat_dur)) + 1):
        bar_start_t = b_idx * 4 * beat_dur
        s_i = int(bar_start_t * SR)
        e_i = min(n, int((bar_start_t + 4 * beat_dur) * SR))
        if e_i <= s_i:
            continue
        chord = chords[b_idx % len(chords)]
        seg_t = t_all[s_i:e_i] - bar_start_t
        pad_env = np.sin(np.pi * np.clip(seg_t / (4 * beat_dur), 0.0, 1.0)) ** 0.5
        pad = sum(np.sin(2 * np.pi * f * seg_t) for f in chord[:3]) * 0.045 * pad_env
        left[s_i:e_i] += pad
        right[s_i:e_i] += pad

    # Fade in 0.4s and fade out cleanly
    fi = int(0.4 * SR)
    fo = int(fade_out * SR)
    left[:fi] *= np.linspace(0.0, 1.0, fi)
    right[:fi] *= np.linspace(0.0, 1.0, fi)
    left[-fo:] *= np.linspace(1.0, 0.0, fo)
    right[-fo:] *= np.linspace(1.0, 0.0, fo)

    norm_scale = (10.0 ** (peak_dbfs / 20.0)) / (max(np.max(np.abs(left)), np.max(np.abs(right))) + 1e-9)
    return left * norm_scale, right * norm_scale


def main():
    files = {
        "slide_open.wav": make_slide_open(),
        "slide_close.wav": make_slide_close(),
        "transition_wipe.wav": make_transition_wipe(),
        "vector_pop.wav": make_vector_pop(),
        "intro_hook_music.wav": make_upbeat_music(dur=30.0, fade_out=2.5, peak_dbfs=-10.0),
        "outro_music.wav": make_upbeat_music(dur=10.0, fade_out=2.0, peak_dbfs=-10.0),
    }
    for fname, (l_sig, r_sig) in files.items():
        p = os.path.join(SFX_DIR, fname)
        save_stereo(p, l_sig, r_sig)
        print("Saved:", p)


if __name__ == "__main__":
    main()
