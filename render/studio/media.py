"""Reading and writing sound and picture for the studio kit: WAV files in numpy, and the FFmpeg measurements.

WAV is read and written here byte by byte (PCM 16/24/32 and float 32/64), so the numpy measurements never need a
tool. Everything else calls ``ffmpeg``, ``ffprobe`` or ``tesseract`` by name; ``STUDIO_FFMPEG``, ``STUDIO_FFPROBE``
and ``STUDIO_TESSERACT`` name another program. Each tool-backed function returns ``None`` when its tool is missing,
so a caller can report that check as ``not_measured`` rather than guess, and raises ``MediaError`` when the tool ran
and failed.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import struct
import subprocess
from collections.abc import Sequence
from pathlib import Path
from typing import Any, NamedTuple

import numpy as np

#: ffmpeg prints this for a block with no sound; it is the floor of every loudness value read here.
LUFS_FLOOR = -120.7
_TOOL_ENV = {"ffmpeg": "STUDIO_FFMPEG", "ffprobe": "STUDIO_FFPROBE", "tesseract": "STUDIO_TESSERACT"}
_PCM, _FLOAT, _EXTENSIBLE = 1, 3, 0xFFFE
_SAMPLE_FORMATS = {"s16": (_PCM, 16), "s24": (_PCM, 24), "s32": (_PCM, 32), "f32": (_FLOAT, 32), "f64": (_FLOAT, 64)}
_NUMBER = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+|inf|nan)"


class MediaError(RuntimeError):
    """A file that cannot be read, or a tool that ran and failed. The message says which and why."""


class Wav(NamedTuple):
    """A decoded WAV file: ``samples`` is float64 of shape (frames, channels) in -1..1, plus what its header said."""

    rate: int
    samples: np.ndarray
    sample_format: str  # one of the keys of _SAMPLE_FORMATS, e.g. "s24" or "f32"

    @property
    def duration_s(self) -> float:
        """Length in seconds."""
        return len(self.samples) / self.rate


# -- tools -----------------------------------------------------------------------------------------------------------

def tool(name: str) -> str | None:
    """The program to run for ``ffmpeg``, ``ffprobe`` or ``tesseract``, or ``None`` when it is not installed."""
    return shutil.which(os.environ.get(_TOOL_ENV.get(name, ""), name) or name)


def _run(name: str, args: Sequence[str], *, binary: bool = False) -> subprocess.CompletedProcess[Any] | None:
    """Run a tool and return what it printed, ``None`` when the tool is missing. Output is text unless ``binary``.

    Its input is empty, so ffmpeg never reads the caller's terminal: it cannot swallow keystrokes or stop a
    background job waiting for input."""
    program = tool(name)
    if program is None:
        return None
    return subprocess.run([program, *args], stdin=subprocess.DEVNULL, capture_output=True, text=not binary,
                          check=False)


def _ffmpeg_log(path: str | Path, audio_filter: str) -> str | None:
    """The log ffmpeg writes while running one audio filter over a file, or ``None`` without ffmpeg. The level is
    ``verbose`` because that is where ebur128 writes its framelog."""
    done = _run("ffmpeg", ["-hide_banner", "-nostats", "-v", "verbose", "-i", str(path), "-af", audio_filter,
                           "-f", "null", "-"])
    if done is None:
        return None
    if done.returncode != 0:
        raise MediaError(f"ffmpeg {audio_filter.split('=')[0]} failed on {path}: {done.stderr.strip()[-400:]}")
    return done.stderr


def _number(text: str) -> float:
    """A number as ffmpeg prints it, with ``-inf`` and ``nan`` read as the loudness floor so JSON stays finite."""
    value = float(text)
    return value if np.isfinite(value) else LUFS_FLOOR


# -- WAV -------------------------------------------------------------------------------------------------------------

def _chunks(data: bytes) -> dict[bytes, bytes]:
    """The chunks of a RIFF/WAVE file by id (the first of each id wins)."""
    if len(data) < 12 or data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise MediaError("not a RIFF/WAVE file")
    found: dict[bytes, bytes] = {}
    at = 12
    while at + 8 <= len(data):
        cid, size = data[at:at + 4], struct.unpack("<I", data[at + 4:at + 8])[0]
        found.setdefault(cid, data[at + 8:at + 8 + size])
        at += 8 + size + (size & 1)
    return found


def _sample_format(fmt: bytes) -> tuple[str, int, int]:
    """``(sample_format, channels, rate)`` from a ``fmt `` chunk, reading the sub-format of an extensible header."""
    if len(fmt) < 16:
        raise MediaError("WAV fmt chunk is too short")
    tag, channels, rate, _, _, bits = struct.unpack("<HHIIHH", fmt[:16])
    if tag == _EXTENSIBLE and len(fmt) >= 26:
        tag = struct.unpack("<H", fmt[24:26])[0]
    for name, (want_tag, want_bits) in _SAMPLE_FORMATS.items():
        if (tag, bits) == (want_tag, want_bits):
            return name, channels, rate
    raise MediaError(f"unsupported WAV sample format: tag {tag}, {bits} bits")


def _decode(raw: bytes, sample_format: str) -> np.ndarray:
    """Interleaved sample bytes as float64 in -1..1."""
    if sample_format == "s24":
        b = np.frombuffer(raw[:len(raw) - len(raw) % 3], dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        ints = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        return np.where(ints >= 1 << 23, ints - (1 << 24), ints) / float(1 << 23)
    dtype = {"s16": "<i2", "s32": "<i4", "f32": "<f4", "f64": "<f8"}[sample_format]
    width = np.dtype(dtype).itemsize
    values = np.frombuffer(raw[:len(raw) - len(raw) % width], dtype=dtype).astype(np.float64)
    return values if sample_format[0] == "f" else values / float(1 << (8 * width - 1))


def read_wav(path: str | Path) -> Wav:
    """Read a WAV file into float64 samples of shape (frames, channels), keeping its rate and sample format."""
    chunks = _chunks(Path(path).read_bytes())
    if b"fmt " not in chunks or b"data" not in chunks:
        raise MediaError(f"{path} has no fmt or data chunk")
    sample_format, channels, rate = _sample_format(chunks[b"fmt "])
    flat = _decode(chunks[b"data"], sample_format)
    return Wav(rate, flat[:len(flat) - len(flat) % channels].reshape(-1, channels), sample_format)


def _encode(samples: np.ndarray, sample_format: str) -> bytes:
    """Float samples as interleaved bytes; integer formats are clipped to full scale and rounded."""
    if sample_format[0] == "f":
        return samples.astype("<f4" if sample_format == "f32" else "<f8").tobytes()
    bits = _SAMPLE_FORMATS[sample_format][1]
    top = (1 << (bits - 1)) - 1
    ints = np.clip(np.round(samples * (top + 1)), -top - 1, top).astype(np.int64)
    if sample_format == "s24":
        ints &= 0xFFFFFF
        return np.stack([ints & 0xFF, (ints >> 8) & 0xFF, (ints >> 16) & 0xFF], axis=-1).astype(np.uint8).tobytes()
    return ints.astype("<i2" if bits == 16 else "<i4").tobytes()


def write_wav(path: str | Path, samples: np.ndarray, rate: int, sample_format: str = "f32") -> Path:
    """Write samples (frames, channels) or (frames,) as a WAV file in ``sample_format`` (s16, s24, s32, f32, f64)."""
    if sample_format not in _SAMPLE_FORMATS:
        raise MediaError(f"sample_format is one of {sorted(_SAMPLE_FORMATS)}")
    frames = np.asarray(samples, dtype=np.float64)
    frames = frames[:, None] if frames.ndim == 1 else frames
    tag, bits = _SAMPLE_FORMATS[sample_format]
    channels = frames.shape[1]
    data = _encode(frames.reshape(-1), sample_format)
    fmt = struct.pack("<HHIIHH", tag, channels, rate, rate * channels * bits // 8, channels * bits // 8, bits)
    body = b"WAVE" + b"fmt " + struct.pack("<I", len(fmt)) + fmt + b"data" + struct.pack("<I", len(data)) + data
    out = Path(path)
    out.write_bytes(b"RIFF" + struct.pack("<I", len(body) + (len(data) & 1)) + body + b"\0" * (len(data) & 1))
    return out


# -- FFmpeg readings -------------------------------------------------------------------------------------------------

def probe(path: str | Path) -> dict[str, Any] | None:
    """ffprobe's ``{format, streams}`` for a file, or ``None`` without ffprobe."""
    done = _run("ffprobe", ["-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)])
    if done is None:
        return None
    if done.returncode != 0:
        raise MediaError(f"ffprobe failed on {path}: {done.stderr.strip()[-400:]}")
    return json.loads(done.stdout)


def decode_errors(path: str | Path) -> list[str] | None:
    """Every error ffmpeg reports while decoding the whole file (empty when clean), or ``None`` without ffmpeg.

    A damaged packet can sound fine in one player and drop out in another, so a delivery is decoded end to end."""
    done = _run("ffmpeg", ["-v", "error", "-i", str(path), "-f", "null", "-"])
    if done is None:
        return None
    lines = [line for line in done.stderr.splitlines() if line.strip()]
    return lines if done.returncode == 0 or lines else [f"ffmpeg exited with {done.returncode}"]


def ebur128(path: str | Path) -> dict[str, Any] | None:
    """EBU R128 loudness: integrated ``I`` (LUFS), ``LRA`` (LU), true peak ``TP`` (dBTP) and the 100 ms framelog
    ``frames: [{t, M, S}]`` (momentary and short-term LUFS, ``t`` the end of each block). ``None`` without ffmpeg."""
    log = _ffmpeg_log(path, "ebur128=peak=true:framelog=verbose")
    if log is None:
        return None
    frames = [{"t": float(t), "M": _number(m), "S": _number(s)}
              for t, m, s in re.findall(rf"t:\s*({_NUMBER})\s+TARGET.*?M:\s*({_NUMBER})\s+S:\s*({_NUMBER})", log)]
    summary = log[log.rfind("Summary:"):]
    found = {key: re.search(rf"{key}:\s*({_NUMBER})", summary) for key in ("I", "LRA", "Peak")}
    if not all(found.values()):
        raise MediaError(f"ffmpeg ebur128 printed no summary for {path}")
    return {"I": _number(found["I"].group(1)), "LRA": float(found["LRA"].group(1)),
            "TP": _number(found["Peak"].group(1)), "frames": frames}


def astats(path: str | Path) -> dict[str, float] | None:
    """astats' whole-file numbers keyed as its metadata names them (``DC_offset``, ``Peak_count``, ``Flat_factor``),
    or ``None`` without ffmpeg."""
    log = _ffmpeg_log(path, "astats=measure_perchannel=none")
    if log is None:
        return None
    overall = log[log.rfind("] Overall"):]
    return {key.strip().replace(" ", "_"): _number(value)
            for key, value in re.findall(rf"\]\s*([A-Za-z][A-Za-z ]+?):\s*({_NUMBER})\s*$", overall, re.M)}


def _duration(log: str) -> float | None:
    """The input duration ffmpeg prints in its header, in seconds."""
    found = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", log)
    return int(found.group(1)) * 3600 + int(found.group(2)) * 60 + float(found.group(3)) if found else None


def _spans(log: str, start_key: str, end_key: str) -> list[dict[str, float]]:
    """``[{start, end}]`` from a filter's start and end lines; a span still open at the end closes at the duration."""
    starts = [float(v) for v in re.findall(rf"{start_key}:\s*({_NUMBER})", log)]
    ends = [float(v) for v in re.findall(rf"{end_key}:\s*({_NUMBER})", log)]
    total = _duration(log)
    closing = ends + [total if total is not None else starts[-1]] * (len(starts) - len(ends))
    return [{"start": s, "end": e} for s, e in zip(starts, closing)]


def silencedetect(path: str | Path, noise_db: float = -50.0, min_s: float = 1.0) -> list[dict[str, float]] | None:
    """Spans quieter than ``noise_db`` for at least ``min_s`` seconds, or ``None`` without ffmpeg."""
    log = _ffmpeg_log(path, f"silencedetect=n={noise_db}dB:d={min_s}")
    return None if log is None else _spans(log, "silence_start", "silence_end")


def freezedetect(video: str | Path, noise_db: float = -60.0, min_s: float = 1.0) -> list[dict[str, float]] | None:
    """Spans of at least ``min_s`` seconds where the picture does not change, or ``None`` without ffmpeg.

    Sampling a film at 1 fps cannot see a run of 24 static frames; this reads every frame."""
    done = _run("ffmpeg", ["-hide_banner", "-nostats", "-i", str(video), "-an", "-vf",
                           f"freezedetect=n={noise_db}dB:d={min_s}", "-f", "null", "-"])
    if done is None:
        return None
    if done.returncode != 0:
        raise MediaError(f"ffmpeg freezedetect failed on {video}: {done.stderr.strip()[-400:]}")
    return _spans(done.stderr, "freeze_start", "freeze_end")


def _picture_size(info: dict[str, Any], video: str | Path) -> tuple[int, int]:
    """Width and height of the first video stream ffprobe found."""
    for stream in info.get("streams") or []:
        if stream.get("codec_type") == "video":
            return int(stream["width"]), int(stream["height"])
    raise MediaError(f"{video} has no video stream")


def read_frames(video: str | Path, times_s: Sequence[float], width: int) -> list[np.ndarray] | None:
    """One RGB frame (uint8, height x width x 3) at each time, scaled to ``width`` with the aspect kept.

    Each time is its own seek, so a sparse sample of a long film decodes only what it shows. ``None`` without ffmpeg
    or ffprobe."""
    info = probe(video)
    if info is None or tool("ffmpeg") is None:
        return None
    w, h = _picture_size(info, video)
    height = max(2, round(h * width / w / 2) * 2)
    frames = []
    for t in times_s:
        done = _run("ffmpeg", ["-v", "error", "-ss", f"{max(0.0, t):.6f}", "-i", str(video),
                               "-frames:v", "1", "-vf", f"scale={width}:{height}", "-f", "rawvideo",
                               "-pix_fmt", "rgb24", "-"], binary=True)
        if done is None or done.returncode != 0 or len(done.stdout) != width * height * 3:
            raise MediaError(f"no frame at {t:.3f} s in {video}")
        frames.append(np.frombuffer(done.stdout, dtype=np.uint8).reshape(height, width, 3))
    return frames


def encode_aac(path: str | Path, out: str | Path, kbps: int = 192) -> Path | None:
    """Encode the audio of ``path`` as AAC at ``kbps`` into ``out`` (an .m4a), or ``None`` without ffmpeg.

    A true peak under the ceiling before encoding can overshoot after it, so delivery is checked on this file too."""
    done = _run("ffmpeg", ["-v", "error", "-y", "-i", str(path), "-vn", "-c:a", "aac",
                           "-b:a", f"{kbps}k", str(out)])
    if done is None:
        return None
    if done.returncode != 0:
        raise MediaError(f"ffmpeg aac encode failed on {path}: {done.stderr.strip()[-400:]}")
    return Path(out)
