"""Visual-entropy ingestion and a conservative hybrid randomness source.

Visual frames are treated as additional input, never as a replacement for OS entropy.
The byte-frequency statistic is diagnostic only; it is not a min-entropy estimate.
"""
from __future__ import annotations

import hashlib
import hmac
import io
import os
from dataclasses import dataclass
from typing import Iterable

import numpy as np
from PIL import Image


@dataclass(frozen=True)
class VisualEntropyReport:
    digest_hex: str
    frames_processed: int
    bytes_processed: int
    empirical_byte_entropy: float
    unique_byte_fraction: float
    duplicate_frame_fraction: float
    source_label: str

    def to_dict(self) -> dict:
        return {
            "digest_hex": self.digest_hex,
            "frames_processed": self.frames_processed,
            "bytes_processed": self.bytes_processed,
            "empirical_byte_entropy_bits_per_byte": round(self.empirical_byte_entropy, 4),
            "unique_byte_fraction": round(self.unique_byte_fraction, 4),
            "duplicate_frame_fraction": round(self.duplicate_frame_fraction, 4),
            "source_label": self.source_label,
            "warning": "Diagnostic statistics only; not a validated min-entropy estimate.",
        }


def _normalise_frame(frame: Image.Image) -> bytes:
    image = frame.convert("RGB")
    image.thumbnail((256, 256))
    return image.tobytes()


def analyse_image_uploads(image_payloads: Iterable[bytes], source_label: str = "uploaded images") -> tuple[bytes, VisualEntropyReport]:
    """Decode uploaded image files, hash normalized pixels and report diagnostics."""
    frames: list[bytes] = []
    for payload in image_payloads:
        if not payload:
            continue
        with Image.open(io.BytesIO(payload)) as image:
            frames.append(_normalise_frame(image.copy()))
    return _analyse_frames(frames, source_label)


def analyse_video_upload(
    payload: bytes,
    max_frames: int = 120,
    filename: str = "upload.mp4",
) -> tuple[bytes, VisualEntropyReport]:
    """Sample frames from an uploaded video using PyAV (already used by Streamlit)."""

    try:
        import av
    except ImportError as exc:
        raise RuntimeError("Video support is unavailable because PyAV is not installed.") from exc

    frames: list[bytes] = []
    try:
        with av.open(io.BytesIO(payload)) as container:
            video_stream = next((s for s in container.streams if s.type == "video"), None)
            if video_stream is None:
                raise ValueError("The uploaded file does not contain a video stream.")
            total = int(video_stream.frames or 0)
            step = max(1, total // max_frames) if total else 1
            # PyAV indexes the `video=` argument within the video-stream collection,
            # not by the container-wide stream index. OGV files may place audio
            # first, so video_stream.index can be 1 (or higher) even when this
            # is the first video stream; passing it directly can raise
            # IndexError: tuple index out of range. We selected the first video
            # stream above, therefore decode video stream position 0.
            for index, frame in enumerate(container.decode(video=0)):
                if index % step == 0:
                    frames.append(_normalise_frame(frame.to_image()))
                    if len(frames) >= max_frames:
                        break
    except Exception as exc:
        if isinstance(exc, ValueError):
            raise
        raise ValueError(f"Could not decode this video: {exc}") from exc
    if not frames:
        raise ValueError("No readable frames were found in this video.")
    return _analyse_frames(frames, "uploaded video")


def _analyse_frames(frames: list[bytes], source_label: str) -> tuple[bytes, VisualEntropyReport]:
    if not frames:
        raise ValueError("Provide at least one readable image or video frame.")
    digest = hashlib.sha256()
    digest.update(b"Q-CRYPTONIX-VISUAL-ENTROPY-v1")
    for index, frame in enumerate(frames):
        digest.update(index.to_bytes(4, "big"))
        digest.update(len(frame).to_bytes(8, "big"))
        digest.update(frame)
        if index:
            previous = frames[index - 1]
            delta = bytes(a ^ b for a, b in zip(frame, previous)) if len(frame) == len(previous) else frame
            digest.update(delta)

    sample = b"".join(frames)
    counts = np.bincount(np.frombuffer(sample, dtype=np.uint8), minlength=256)
    probabilities = counts[counts > 0] / counts.sum()
    entropy = float(-(probabilities * np.log2(probabilities)).sum())
    unique_fraction = float(np.count_nonzero(counts) / 256)
    unique_frames = len({hashlib.sha256(frame).digest() for frame in frames})
    duplicate_fraction = 1.0 - unique_frames / len(frames)
    visual_digest = digest.digest()
    report = VisualEntropyReport(
        digest_hex=visual_digest.hex(),
        frames_processed=len(frames),
        bytes_processed=len(sample),
        empirical_byte_entropy=entropy,
        unique_byte_fraction=unique_fraction,
        duplicate_frame_fraction=duplicate_fraction,
        source_label=source_label,
    )
    return visual_digest, report


class HybridCryptoRandom:
    """HMAC-SHA-256 counter stream keyed from OS entropy plus optional visual input.

    This is a compact educational PRF-based generator, not a certified DRBG.
    OS entropy is always mandatory. The visual digest is only supplemental input.
    """

    def __init__(self, visual_digest: bytes | None = None):
        os_entropy = os.urandom(32)
        context = b"Q-CRYPTONIX-HYBRID-RNG-v1" + (visual_digest or b"")
        self._key = hmac.new(os_entropy, context, hashlib.sha256).digest()
        self._counter = 0
        self._buffer = bytearray()

    def _read(self, count: int) -> bytes:
        while len(self._buffer) < count:
            block = hmac.new(
                self._key, self._counter.to_bytes(16, "big"), hashlib.sha256
            ).digest()
            self._counter += 1
            self._buffer.extend(block)
        output = bytes(self._buffer[:count])
        del self._buffer[:count]
        return output

    def _randbelow(self, upper: int) -> int:
        if upper <= 0:
            raise ValueError("upper bound must be positive")
        limit = (1 << 64) - ((1 << 64) % upper)
        while True:
            value = int.from_bytes(self._read(8), "big")
            if value < limit:
                return value % upper

    def random(self, size=None):
        if size is None:
            return int.from_bytes(self._read(8), "big") / 2**64
        count = int(np.prod(size)) if isinstance(size, tuple) else int(size)
        values = np.fromiter(
            (int.from_bytes(self._read(8), "big") / 2**64 for _ in range(count)),
            dtype=float, count=count
        )
        return values.reshape(size) if isinstance(size, tuple) else values

    def integers(self, low: int, high: int | None = None, size=None):
        if high is None:
            low, high = 0, low
        width = high - low
        if width <= 0:
            raise ValueError("high must be greater than low")
        if size is None:
            return low + self._randbelow(width)
        count = int(np.prod(size)) if isinstance(size, tuple) else int(size)
        values = np.fromiter(
            (low + self._randbelow(width) for _ in range(count)),
            dtype=np.int64, count=count
        )
        return values.reshape(size) if isinstance(size, tuple) else values

    def choice(self, values, size=None, replace=True):
        if isinstance(values, (int, np.integer)):
            candidates = np.arange(int(values))
        else:
            candidates = np.asarray(values)
        if size is None:
            return candidates[self._randbelow(len(candidates))]
        count = int(np.prod(size)) if isinstance(size, tuple) else int(size)
        if not replace and count > len(candidates):
            raise ValueError("Cannot take a larger sample than the population")
        if replace:
            indices = [self._randbelow(len(candidates)) for _ in range(count)]
        else:
            pool = list(range(len(candidates)))
            for i in range(count):
                j = i + self._randbelow(len(pool) - i)
                pool[i], pool[j] = pool[j], pool[i]
            indices = pool[:count]
        result = candidates[np.asarray(indices, dtype=int)]
        return result.reshape(size) if isinstance(size, tuple) else result
