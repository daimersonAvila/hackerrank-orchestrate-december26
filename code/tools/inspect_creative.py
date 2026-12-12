"""inspect_creative: look at an ad's copy, image(s) or video frames with the `vision` profile.

Uses only get_client("vision") and the neutral llm types, so the provider/model is chosen in
config/models.yaml. Every observation carries a citable reference:
  "copy" | "cta" | "image 2/8" | "00:03.5" (video time from the start of the original file).
Audio is not analysed (frames only); results say so for videos.
"""
from __future__ import annotations

import re
import shutil
import subprocess
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from llm import ImagePart, Message, TextPart, get_client

from .dataset import connect, media_paths

VISION_PROFILE = "vision"
DEFAULT_QUESTION = ("Describe what a viewer sees: people, product, setting, on-screen text, offer and call to action, "
                    "and when the product or key action first appears.")
SYSTEM = ("You inspect advertising creatives for a marketing analyst. Report only what is visible in the frames "
          "or written in the copy; never guess what happens between frames or what the audio says. "
          "Start every observation with the exact reference label shown before the image it comes from "
          "(for example 00:03.0 or image 2/8), or 'copy' / 'cta' for the text.")
_IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
_VIDEO_EXT = {".mp4", ".mov", ".m4v", ".webm"}


# ----------------------------------------------------------------------------- tool schema
class InspectCreativeArgs(BaseModel):
    ad_id: str = Field(description="Ad id from the ad catalog, e.g. ad_13")
    question: str = Field(DEFAULT_QUESTION, description="What to look for in the creative")
    timestamps_s: list[float] | None = Field(None, description="Video only: exact seconds to inspect")
    window_start_s: float | None = Field(None, description="Video only: start of a segment to inspect (seconds)")
    window_end_s: float | None = Field(None, description="Video only: end of that segment (seconds)")
    max_frames: int = Field(6, ge=1, le=12, description="Most frames/images to send")


class Observation(BaseModel):
    reference: str = Field(description="Label of the frame/image ('00:03.0', 'image 2/8') or 'copy' / 'cta'")
    detail: str


class VisionFindings(BaseModel):
    """What the vision model must return."""
    observations: list[Observation]
    answer: str = Field(description="Direct answer to the question, citing references")


class CreativeInspection(BaseModel):
    ad_id: str
    brand: str
    media_kind: Literal["image", "carousel", "video", "text_only"]
    ad_copy: str | None
    cta: str | None
    inspected: list[str] = Field(description="Reference labels actually shown to the vision model")
    video_duration_s: float | None = None
    observations: list[Observation]
    answer: str
    limitations: list[str] = Field(default_factory=list)


# ----------------------------------------------------------------------------- entry point
def inspect_creative(ad_id: str, question: str = DEFAULT_QUESTION, timestamps_s: list[float] | None = None,
                     window_start_s: float | None = None, window_end_s: float | None = None,
                     max_frames: int = 6) -> CreativeInspection:
    ad = _load_ad(ad_id)
    files = media_paths(ad["media_path"])
    missing = [str(p) for p in files if not p.exists()]
    if missing:
        raise FileNotFoundError(f"Media for {ad_id} not found: {missing}")
    base = dict(ad_id=ad_id, brand=ad["brand"], ad_copy=ad["ad_copy"], cta=ad["cta"])
    limitations: list[str] = []

    if not files:
        obs = [Observation(reference="copy", detail=ad["ad_copy"] or "(no copy)")]
        if ad["cta"]:
            obs.append(Observation(reference="cta", detail=ad["cta"]))
        return CreativeInspection(**base, media_kind="text_only", inspected=[], observations=obs,
                                  answer="Text-only ad: no image or video attached; judge it from the copy and CTA.",
                                  limitations=["no media attached"])

    duration = None
    if all(p.suffix.lower() in _IMAGE_EXT for p in files):
        kind = "image" if len(files) == 1 else "carousel"
        if len(files) > max_frames:
            limitations.append(f"only the first {max_frames} of {len(files)} carousel images were inspected")
        frames = [ImagePart.from_path(p, source_ref=(f"image {i}/{len(files)}" if kind == "carousel" else "image"))
                  for i, p in enumerate(files[:max_frames], 1)]
    elif len(files) == 1 and files[0].suffix.lower() in _VIDEO_EXT:
        kind = "video"
        duration = video_duration(files[0])
        times = pick_timestamps(duration, timestamps_s, window_start_s, window_end_s, max_frames)
        frames = [ImagePart.from_bytes(extract_frame(files[0], t), source_ref=fmt_ts(t)) for t in times]
        limitations.append("audio not analysed; only the listed frames were seen")
    else:
        raise ValueError(f"Unsupported media for {ad_id}: {[p.name for p in files]}")

    findings = _ask_vision(ad, kind, frames, question)
    return CreativeInspection(**base, media_kind=kind, inspected=[f.source_ref or "" for f in frames],
                              video_duration_s=duration, observations=findings.observations,
                              answer=findings.answer, limitations=limitations)


def _ask_vision(ad, kind: str, frames: list[ImagePart], question: str) -> VisionFindings:
    parts: list[TextPart | ImagePart] = [TextPart(text=(
        f"Ad {ad['ad_id']} by {ad['brand']} ({kind}).\n"
        f"copy: {ad['ad_copy'] or '(none)'}\ncta: {ad['cta'] or '(none)'}\n"
        f"{len(frames)} {'frame(s)' if kind == 'video' else 'image(s)'} follow, each preceded by its reference label."))]
    for f in frames:
        parts += [TextPart(text=f"[{f.source_ref}]"), f]
    parts.append(TextPart(text=f"Question: {question}"))
    resp = get_client(VISION_PROFILE).chat([Message.system(SYSTEM), Message.user(*parts)], response_schema=VisionFindings)
    return resp.parsed


def _load_ad(ad_id: str):
    with connect("ads") as conn:
        row = conn.execute("SELECT ad_id, brand, ad_copy, cta, media_path FROM ads WHERE ad_id = ?", (ad_id,)).fetchone()
    if row is None:
        raise ValueError(f"Unknown ad_id {ad_id!r}")
    return row


# ----------------------------------------------------------------------------- video helpers
@lru_cache(maxsize=1)
def ffmpeg_exe() -> str:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg  # bundled binary, works on Windows/macOS without a system ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError as e:
        raise RuntimeError("ffmpeg not found: install it or `pip install imageio-ffmpeg`") from e


@lru_cache(maxsize=256)
def video_duration(path: Path) -> float:
    out = subprocess.run([ffmpeg_exe(), "-hide_banner", "-i", str(path)], capture_output=True, text=True).stderr
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", out)
    if not m:
        raise RuntimeError(f"Could not read video duration of {path.name}")
    h, mnt, s = m.groups()
    return int(h) * 3600 + int(mnt) * 60 + float(s)


def pick_timestamps(duration: float, timestamps: list[float] | None, start: float | None, end: float | None,
                    max_frames: int) -> list[float]:
    """Explicit timestamps win; else spread frames across the window (or the whole video)."""
    last = max(duration - 0.05, 0.0)
    if timestamps:
        return sorted({round(min(max(t, 0.0), last), 2) for t in timestamps})[:max_frames]
    lo = min(max(start or 0.0, 0.0), last)
    hi = min(end if end is not None else duration, duration)
    if hi <= lo:
        return [round(lo, 2)]
    step = (hi - lo) / max_frames
    return [round(lo + step * (i + 0.5), 2) for i in range(max_frames)]


def extract_frame(path: Path, t: float, width: int = 768) -> bytes:
    cmd = [ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(path),
           "-frames:v", "1", "-vf", f"scale={width}:-2", "-f", "image2pipe", "-vcodec", "mjpeg", "-q:v", "4", "-"]
    out = subprocess.run(cmd, capture_output=True, check=True).stdout
    if not out:
        raise RuntimeError(f"No frame at {t:.2f}s in {path.name}")
    return out


def fmt_ts(t: float) -> str:
    m, s = divmod(t, 60)
    return f"{int(m):02d}:{s:04.1f}"
