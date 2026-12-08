import os
import subprocess

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def resolve_raw_video(clip_name: str) -> str:
    """Locate raw .MOV/.MP4 clip in Raw photages/Video/ or fallback to Raw photages/."""
    for folder in (os.path.join(PROJECT_ROOT, "Raw photages", "Video"), os.path.join(PROJECT_ROOT, "Raw photages")):
        for ext in (".MOV", ".mov", ".MP4", ".mp4"):
            cand = os.path.join(folder, f"{clip_name}{ext}")
            if os.path.exists(cand):
                return cand
    raise FileNotFoundError(f"Could not find raw clip {clip_name} in Raw photages/Video or Raw photages/")


def detect_gpu_ffmpeg() -> tuple[list[str], list[str], str]:
    """Probe CUDA decoding and best available H.264 encoder (nvenc -> h264_mf -> libx264)."""
    decode_args: list[str] = []
    try:
        sample = resolve_raw_video("IMG_6799")
        r = subprocess.run(
            ["ffmpeg", "-y", "-hwaccel", "cuda", "-ss", "4", "-t", "0.5", "-i", sample, "-f", "null", "-"],
            capture_output=True, text=True, timeout=15
        )
        if r.returncode == 0:
            decode_args = ["-hwaccel", "cuda"]
    except Exception:
        pass

    # 1. Try NVIDIA NVENC directly
    r_nv = subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=black:s=1280x720:d=0.2:r=30",
         "-pix_fmt", "yuv420p", "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "16", "-b:v", "0",
         "-f", "null", "-"],
        capture_output=True, text=True, timeout=15
    )
    if r_nv.returncode == 0:
        return decode_args, ["-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "16", "-b:v", "0"], "h264_nvenc"

    # 2. Try Windows MediaFoundation hardware-backed H.264 encoder
    r_mf = subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=black:s=1280x720:d=0.2:r=30",
         "-pix_fmt", "yuv420p", "-c:v", "h264_mf", "-rate_control", "u_vbr", "-quality", "88", "-b:v", "12M",
         "-f", "null", "-"],
        capture_output=True, text=True, timeout=15
    )
    if r_mf.returncode == 0:
        return decode_args, ["-c:v", "h264_mf", "-rate_control", "u_vbr", "-quality", "88", "-b:v", "12M"], "h264_mf"

    # 3. CPU fallback
    return decode_args, ["-c:v", "libx264", "-preset", "veryfast", "-crf", "15"], "libx264"
