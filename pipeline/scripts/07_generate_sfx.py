import os
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

import os
import wave
import numpy as np

SFX_DIR = os.path.join(PROJECT_ROOT, ".cache", "sfx")
os.makedirs(SFX_DIR, exist_ok=True)
SR = 48000


def save_stereo_wav(path: str, mono: np.ndarray):
    mono = np.clip(mono, -1.0, 1.0)
    stereo = np.column_stack([mono, mono])
    pcm = (stereo * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def make_whoosh(dur: float = 0.45, peak_dbfs: float = -16.0):
    rng = np.random.default_rng(42)
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    # White noise -> smooth moving lowpass / bandpass sweep via FFT
    noise = rng.standard_normal(n)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    spec = np.fft.rfft(noise)
    # Warm airy curve: emphasize 250Hz - 2200Hz, roll off harsh highs
    band = np.exp(-0.5 * ((freqs - 750.0) / 550.0) ** 2) + 0.35 * np.exp(-0.5 * ((freqs - 240.0) / 140.0) ** 2)
    band[freqs < 80.0] *= (freqs[freqs < 80.0] / 80.0)
    warm = np.fft.irfft(spec * band, n=n)

    # Smooth bell envelope peaking at ~45% through
    env = np.sin(np.pi * (t / dur)) ** 1.6
    # Add gentle sub air swell
    sub = np.sin(2.0 * np.pi * (95.0 + 60.0 * np.sin(np.pi * t / dur)) * t) * 0.18
    sig = warm * env + sub * env
    peak = np.max(np.abs(sig)) + 1e-9
    target_amp = 10.0 ** (peak_dbfs / 20.0)
    return sig * (target_amp / peak)


def make_pop(dur: float = 0.16, peak_dbfs: float = -18.0):
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    # Crisp pitch-dropping wooden/UI pop (620Hz -> 240Hz)
    freq = 240.0 + 420.0 * np.exp(-t * 48.0)
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    tone = np.sin(phase) + 0.25 * np.sin(2.0 * phase)
    env = (1.0 - np.exp(-t * 450.0)) * np.exp(-t * 36.0)
    sig = tone * env
    peak = np.max(np.abs(sig)) + 1e-9
    target_amp = 10.0 ** (peak_dbfs / 20.0)
    return sig * (target_amp / peak)


if __name__ == "__main__":
    save_stereo_wav(os.path.join(SFX_DIR, "whoosh.wav"), make_whoosh())
    save_stereo_wav(os.path.join(SFX_DIR, "pop.wav"), make_pop())
    print("Generated SFX in", SFX_DIR)
