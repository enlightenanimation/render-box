"""Dialogue clean-up: take noise, hum and clicks out of a speech recording, and give back a take that lines up with it.

The one entry point is ``run(spec, workdir)``; ``main()`` runs it from a JSON spec file. The module reads the named input
from ``workdir``, writes ``out/cleaned.wav`` and ``out/report.json`` under it, and returns the report.

Contract (the part callers rely on, and the reason this module exists rather than a bare filter):

* ``out/cleaned.wav`` has the SAME sample rate, channel count and number of samples as the input (the sample values
  change: that is the cleaning). A denoiser delays its
  output (a framed FFT, a neural network's look-ahead); that delay is measured against the input and removed, so the
  cleaned take can replace the original on a timeline without drifting against the picture or against other takes.
* ``out/report.json`` holds only what can be measured without a clean reference: the delay that was removed, loudness
  and peak before and after, clipping and the options used. Timings and peak memory differ from run to run, so ``run``
  returns them (``VOLATILE``) but leaves them out of the file. Measuring noise reduction needs a known clean
  signal; the helpers for that (``evaluate``, ``snr_db``, ``si_sdr_db``, ``log_spectral_distance``, ``word_error_rate``)
  are pure functions kept here so a benchmark and the contract test share one definition.

Methods:

* ``deepfilternet3``: DeepFilterNet 3, a neural speech enhancer, through the upstream ``deep-filter`` command line tool
  (a static executable that carries the model inside it). Best at steady noise, hum and room tone.
* ``ffmpeg_afftdn``: FFmpeg's FFT denoiser behind a high-pass filter. Cheap and predictable, no model.
* ``wpe``: weighted prediction error dereverberation (nara_wpe 0.0.11, MIT, vendored in ``nara_wpe/``): takes the
  room's late reverberation out of a take, in NumPy, with no model. It removes echo, not noise.

FFmpeg's non-local-means denoiser (``anlmdn``) was a third method until the image's FFmpeg 9.0.2 corrupted its heap on
the build's 2 s tone at its documented default patch and research sizes, on amd64 and arm64 and again with ``-cpuflags
0 -filter_threads 1``; it was also the weakest method measured (it lowered the SNR), so it was removed, not worked round.

Only the standard library is imported at module level. ``numpy`` is imported inside the functions that use it, so the
contract test can load this file anywhere and run the pure parts without the rest of the image.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Mapping, Sequence

METHODS = ("deepfilternet3", "ffmpeg_afftdn", "wpe")
DEFAULT_METHOD = "deepfilternet3"
BIT_DEPTHS = (16, 24, 32)
MAX_CHANNELS = 8
#: Where the image would put the tools; both can be overridden by params (``deepfilter_bin``) or the environment.
DEFAULT_DEEPFILTER_BIN = "/opt/tools/bin/deep-filter"
DEFAULT_FFMPEG = "/usr/bin/ffmpeg"
#: DeepFilterNet's model rate. Other input rates are resampled to this and back, so the output rate always equals the
#: input's.
DFN_RATE = 48000
#: FFmpeg's input rule here, as ``tool_run.PROTOCOL_WHITELIST``: local files and pipes only, so a playlist among the
#: inputs reaches no network.
PROTOCOL_WHITELIST = ("-protocol_whitelist", "file,pipe")

#: name -> (default, minimum, maximum, type) for the params every method understands, plus the method-specific ones.
PARAMS: dict[str, tuple[Any, Any, Any, type]] = {
    "reduction_db": (12.0, 6.0, 40.0, float),         # ffmpeg_afftdn: how many dB of noise it may remove
    "highpass_hz": (70.0, 0.0, 400.0, float),         # ffmpeg_afftdn: rumble filter, 0 turns it off
    "wpe_taps": (10, 1, 40, int),                     # wpe: prediction filter length in STFT frames
    "wpe_delay": (3, 1, 10, int),                     # wpe: frames kept as the direct sound before prediction starts
    "wpe_iterations": (3, 1, 10, int),                # wpe: power re-estimation rounds
    "atten_limit_db": (100.0, 0.0, 100.0, float),     # deepfilternet3: at most this much noise reduction; 100 = no limit
    "max_lag_s": (0.25, 0.01, 2.0, float),            # how far the delay search looks
    "tail_pad_s": (0.1, 0.0, 1.0, float),             # silence appended before processing so the delayed tail is kept
}
#: The longest take one call cleans, in samples summed over its channels: ten minutes of stereo at 48 kHz. Four calls
#: share a machine (``SEATS_LIGHT``), and the take is held in memory several times over (decoded, padded, cleaned,
#: written and read back), so a longer one is refused before it is read: cut it at a pause and clean the parts.
MAX_TOTAL_SAMPLES = 600 * 48000 * 2
#: The delay is measured on at most this many samples (about 44 s at 48 kHz), the loudest stretch of the take, so the
#: correlation's memory does not grow with the take.
LAG_WINDOW = 1 << 21
#: Keys of the report that change from run to run: the verb hands them to the call's notes.
VOLATILE = ("timings", "peak_rss")
FLAGS = ("postfilter",)  # deepfilternet3's optional post filter (stronger on faint noise, can thin the speech)


class DialogueCleanError(Exception):
    """The spec or the media is not usable; the verb prints ``TOOL_FAILED <message>``."""


class DialogueCleanRefusal(DialogueCleanError):
    """The image's FFmpeg lacks a filter or encoder the method needs, found before anything runs: the verb refuses the
    call ``NOT_IN_IMAGE`` with this message, which names the component."""


#: The FFmpeg components each method runs, by kind (``-filters`` and ``-encoders`` names). ``highpass`` is needed only
#: while ``highpass_hz`` is above 0; ``ebur128`` is optional (the report then leaves loudness out).
NEEDS = {"deepfilternet3": {"filters": (), "encoders": ("pcm_f32le",)},
         "ffmpeg_afftdn": {"filters": ("afftdn",), "encoders": ("pcm_f32le",)},
         "wpe": {"filters": (), "encoders": ("pcm_f32le",)}}
#: What a probed FFmpeg lists, by path: one probe a process.
COMPONENTS: dict[str, dict[str, frozenset[str]] | None] = {}
#: The second try of a method's filter run when the first fails: FFmpeg's C code paths (no SIMD) on one filter thread.
#: It removes the two things a filter run depends on beyond its options (a SIMD kernel, slice threading), so a fault
#: in either does not fail the call; the report then says ``ffmpeg_fallback``.
FALLBACK_ARGS = ("-cpuflags", "0", "-filter_threads", "1")
FALLBACK_NOTE = "cpuflags 0, one filter thread"


def parse_components(listing: str) -> frozenset[str]:
    """The component names in ``ffmpeg -filters`` or ``-encoders`` output: the second word of each row whose first word
    is its flags column (the header's legend rows end with ``=`` and are skipped)."""
    names = set()
    for line in listing.splitlines():
        words = line.split()
        if len(words) >= 2 and words[1] != "=" and re.fullmatch(r"[A-Z.|]{2,8}", words[0]):
            names.add(words[1])
    return frozenset(names)


def ffmpeg_components(ffmpeg: str) -> dict[str, frozenset[str]] | None:
    """``{"filters", "encoders"}`` the FFmpeg at ``ffmpeg`` lists, probed once a process; None when it cannot be
    probed (the run then names the failure itself)."""
    if ffmpeg not in COMPONENTS:
        found: dict[str, frozenset[str]] | None = {}
        for kind in ("filters", "encoders"):
            try:
                done = subprocess.run([ffmpeg, "-nostdin", "-hide_banner", f"-{kind}"], capture_output=True, text=True,
                                      timeout=60)
            except (OSError, subprocess.SubprocessError):
                found = None
                break
            names = parse_components(done.stdout)
            if done.returncode != 0 or not names:
                found = None
                break
            found[kind] = names
        COMPONENTS[ffmpeg] = found
    return COMPONENTS[ffmpeg]


def missing_components(opts: Mapping[str, Any], listed: Mapping[str, frozenset[str]]) -> list[str]:
    """``"filter afftdn"``-style names of what ``opts``' method needs and ``listed`` lacks (pure)."""
    needs = NEEDS[opts["method"]]
    filters = list(needs["filters"]) + (["highpass"] if opts["method"] == "ffmpeg_afftdn" and opts["highpass_hz"] > 0
                                        else [])
    return ([f"filter {f}" for f in filters if f not in listed["filters"]]
            + [f"encoder {e}" for e in needs["encoders"] if e not in listed["encoders"]])


def check_components(opts: Mapping[str, Any], ffmpeg: str) -> None:
    """Refuse (``DialogueCleanRefusal``) a method whose FFmpeg components this image's FFmpeg does not list."""
    listed = ffmpeg_components(ffmpeg)
    if listed is None:
        return
    missing = missing_components(opts, listed)
    if missing:
        raise DialogueCleanRefusal(f"this image's FFmpeg has no {' and no '.join(missing)} for method {opts['method']}"
                                   + ("" if opts["method"] == "deepfilternet3" else
                                      "; use another method" + (" or highpass_hz 0" if missing == ["filter highpass"]
                                                                else "")))


# -- spec ---------------------------------------------------------------------------------------------------------------

def validate_spec(spec: Mapping[str, Any]) -> dict[str, Any]:
    """Return the options a spec asks for, filled with defaults, or raise ``DialogueCleanError``.

    ``spec`` is the shape ``tool_run.py`` hands every verb: ``{"params": {...}}``. ``params.audio`` names the input file.
    """
    if not isinstance(spec, Mapping) or not isinstance(spec.get("params"), Mapping):
        raise DialogueCleanError("spec needs a params object")
    params = spec["params"]
    known = {"audio", "method", "bit_depth", "deepfilter_bin", "ffmpeg"} | set(PARAMS) | set(FLAGS)
    unknown = sorted(set(params) - known)
    if unknown:
        raise DialogueCleanError(f"unknown params: {', '.join(unknown)}")
    audio = params.get("audio")
    if not isinstance(audio, str) or not audio or audio.startswith("/") or ".." in Path(audio).parts:
        raise DialogueCleanError("params.audio must name an input file, a relative path inside the working directory")
    method = params.get("method", DEFAULT_METHOD)
    if method not in METHODS:
        raise DialogueCleanError(f"params.method must be one of {', '.join(METHODS)}")
    opts: dict[str, Any] = {"audio": audio, "method": method}
    bit_depth = params.get("bit_depth", 16)
    if isinstance(bit_depth, bool) or not isinstance(bit_depth, int) or bit_depth not in BIT_DEPTHS:
        raise DialogueCleanError(f"params.bit_depth must be one of {', '.join(map(str, BIT_DEPTHS))}")
    opts["bit_depth"] = bit_depth
    for name, (default, low, high, kind) in PARAMS.items():
        value = params.get(name, default)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise DialogueCleanError(f"params.{name} must be a number")
        if not low <= value <= high:
            raise DialogueCleanError(f"params.{name} must be between {low} and {high}")
        opts[name] = kind(value)
    for name in FLAGS:
        value = params.get(name, False)
        if not isinstance(value, bool):
            raise DialogueCleanError(f"params.{name} must be true or false")
        opts[name] = value
    for name in ("deepfilter_bin", "ffmpeg"):
        if name in params:
            if not isinstance(params[name], str) or not params[name]:
                raise DialogueCleanError(f"params.{name} must be a path")
            opts[name] = params[name]
    return opts


# -- WAV files (standard library only; float32 or integer PCM, any rate, up to MAX_CHANNELS) -----------------------------

def read_wav(path: Path) -> tuple[Any, int]:
    """Read a PCM or IEEE-float WAV into a float64 array shaped ``(samples, channels)`` in [-1, 1], and its rate."""
    import numpy as np

    data = Path(path).read_bytes()
    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise DialogueCleanError(f"{Path(path).name} is not a WAV file")
    pos, fmt, raw = 12, None, None
    while pos + 8 <= len(data):
        tag, size = data[pos:pos + 4], struct.unpack("<I", data[pos + 4:pos + 8])[0]
        body = data[pos + 8:pos + 8 + size]
        if tag == b"fmt ":
            fmt = struct.unpack("<HHIIHH", body[:16])
            if fmt[0] == 0xFFFE and len(body) >= 26:  # WAVE_FORMAT_EXTENSIBLE: the real tag is the sub-format's first word
                fmt = (struct.unpack("<H", body[24:26])[0],) + fmt[1:]
        elif tag == b"data":
            raw = body if size != 0xFFFFFFFF else data[pos + 8:]
            break
        pos += 8 + size + (size & 1)
    if fmt is None or raw is None:
        raise DialogueCleanError("WAV has no fmt or data chunk")
    tag, channels, rate, _, _, bits = fmt
    if not 1 <= channels <= MAX_CHANNELS:
        raise DialogueCleanError(f"{channels} channels; at most {MAX_CHANNELS}")
    if tag == 3 and bits == 32:
        samples = np.frombuffer(raw[:len(raw) // 4 * 4], dtype="<f4").astype(np.float64)
    elif tag == 1 and bits == 16:
        samples = np.frombuffer(raw[:len(raw) // 2 * 2], dtype="<i2").astype(np.float64) / 32768.0
    elif tag == 1 and bits == 24:
        n = len(raw) // 3
        b = np.frombuffer(raw[:n * 3], dtype=np.uint8).reshape(n, 3).astype(np.int32)
        ints = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        samples = np.where(ints >= 1 << 23, ints - (1 << 24), ints).astype(np.float64) / 8388608.0
    elif tag == 1 and bits == 32:
        samples = np.frombuffer(raw[:len(raw) // 4 * 4], dtype="<i4").astype(np.float64) / 2147483648.0
    else:
        raise DialogueCleanError(f"unsupported WAV encoding (tag {tag}, {bits} bits)")
    frames = len(samples) // channels
    return samples[:frames * channels].reshape(frames, channels), int(rate)


def write_wav(path: Path, samples: Any, rate: int, bit_depth: int = 16) -> int:
    """Write a ``(samples, channels)`` float array as WAV (16 or 24 bit PCM, or 32 bit float); return clipped samples."""
    import numpy as np

    x = np.asarray(samples, dtype=np.float64)
    if x.ndim == 1:
        x = x[:, None]
    channels = x.shape[1]
    clipped = int(np.count_nonzero(np.abs(x) > 1.0))
    x = np.clip(x, -1.0, 1.0)
    if bit_depth == 16:
        body, tag = np.round(x * 32767.0).astype("<i2").tobytes(), 1
    elif bit_depth == 24:
        ints = np.round(x * 8388607.0).astype(np.int32).reshape(-1)
        body = np.stack([ints & 255, (ints >> 8) & 255, (ints >> 16) & 255], axis=1).astype(np.uint8).tobytes()
        tag = 1
    elif bit_depth == 32:
        body, tag = x.astype("<f4").tobytes(), 3
    else:
        raise DialogueCleanError(f"bit depth {bit_depth}")
    block = channels * bit_depth // 8
    header = (b"RIFF" + struct.pack("<I", 36 + len(body)) + b"WAVE" + b"fmt " +
              struct.pack("<IHHIIHH", 16, tag, channels, rate, rate * block, block, bit_depth) +
              b"data" + struct.pack("<I", len(body)))
    Path(path).write_bytes(header + body)
    return clipped


def wav_facts(path: Path) -> dict[str, int]:
    """``{rate, channels, bits, samples}`` of a WAV from its header and data size, with the standard library only: what
    the contract compares (the cleaned take's rate, channel count and number of samples against the input's)."""
    data = Path(path).read_bytes()
    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise DialogueCleanError(f"{Path(path).name} is not a WAV file")
    pos, fmt, size = 12, None, None
    while pos + 8 <= len(data):
        tag, length = data[pos:pos + 4], struct.unpack("<I", data[pos + 4:pos + 8])[0]
        if tag == b"fmt ":
            fmt = struct.unpack("<HHIIHH", data[pos + 8:pos + 24])
        elif tag == b"data":
            size = min(length, len(data) - pos - 8)
            break
        pos += 8 + length + (length & 1)
    if fmt is None or size is None or fmt[4] == 0:
        raise DialogueCleanError(f"{Path(path).name} has no fmt or data chunk")
    _, channels, rate, _, block, bits = fmt
    return {"rate": int(rate), "channels": int(channels), "bits": int(bits), "samples": size // block}


def delay_window(lag: int, length: int, available: int) -> tuple[int, int, int]:
    """Where ``compensate_delay`` copies from and to: ``(source start, source end, destination start)`` for a take of
    ``available`` samples shifted earlier by ``lag`` (later when negative) into exactly ``length`` samples. The copied
    span is never longer than the room left at the destination, so the result is ``length`` samples for every lag."""
    if lag >= 0:
        start = min(lag, available)
        return start, min(available, start + length), 0
    shift = min(-lag, length)
    return 0, min(available, length - shift), shift


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


# -- delay and alignment (pure) -----------------------------------------------------------------------------------------

def loudest_window(x: Any, length: int) -> int:
    """Where the ``length`` samples of 1-D ``x`` with the most energy start (on a grid of a quarter of ``length``)."""
    import numpy as np

    n = len(x)
    if length >= n:
        return 0
    step = max(1, length // 4)
    blocks = [float(np.dot(x[i:i + step], x[i:i + step])) for i in range(0, n, step)]
    per = length // step
    best, start = -1.0, 0
    for k in range(len(blocks) - per + 1):
        if k * step + length > n:
            break
        energy = sum(blocks[k:k + per])
        if energy > best:
            best, start = energy, k * step
    return start


def estimate_lag(reference: Any, test: Any, max_lag: int, window: int = LAG_WINDOW) -> int:
    """How many samples ``test`` is LATE relative to ``reference`` (negative: early), by FFT cross-correlation.

    Both are 1-D. The search covers ``-max_lag..max_lag``. A denoiser's output stays strongly correlated with its
    input because the speech survives, so this works without a clean reference. Returns 0 for silent input. A take
    longer than ``window`` samples is measured on its loudest ``window`` samples only (against the test over the same
    span plus ``max_lag`` either side), so the memory stays bounded however long the take is.
    """
    import numpy as np

    n = min(len(reference), len(test))
    if n == 0:
        return 0
    max_lag = int(min(max_lag, n - 1))
    length = min(n, max(int(window), 4 * max_lag + 1))
    start = loudest_window(np.asarray(reference[:n]), length)
    lo, hi = max(0, start - max_lag), min(n, start + length + max_lag)
    a = np.asarray(reference[start:start + length], dtype=np.float64)
    b = np.asarray(test[lo:hi], dtype=np.float64)
    if not np.any(a) or not np.any(b):
        return 0
    size = 1 << int(math.ceil(math.log2(len(a) + len(b))))
    corr = np.fft.irfft(np.fft.rfft(b, size) * np.conj(np.fft.rfft(a, size)), size)
    # corr[k] = sum_t b[t + k] * a[t]; b starts ``start - lo`` samples before a, so a lag L sits at k = start - lo + L
    # (a negative k wraps to the end, which the zero padding to ``size`` keeps clean).
    offset = start - lo
    scores = corr[[(offset + lag) % size for lag in range(-max_lag, max_lag + 1)]]
    return int(np.argmax(scores)) - max_lag


def compensate_delay(samples: Any, lag: int, length: int) -> Any:
    """Shift 1-D ``samples`` earlier by ``lag`` samples (later if negative), padded or cut to exactly ``length``."""
    import numpy as np

    x = np.asarray(samples, dtype=np.float64)
    out = np.zeros(length, dtype=np.float64)
    start, end, at = delay_window(lag, length, len(x))
    out[at:at + end - start] = x[start:end]
    return out


def align_to_reference(reference: Any, test: Any, max_lag: int) -> tuple[Any, int, float]:
    """``test`` moved onto ``reference``'s timeline and scaled by the least-squares gain: ``(aligned, lag, gain)``.

    The gain ``g`` minimises ``|reference - g * aligned|``. Alignment and gain are removed first so a measurement does
    not blame a method for a constant delay or a level change that the contract already handles.
    """
    import numpy as np

    ref = np.asarray(reference, dtype=np.float64)
    lag = estimate_lag(ref, test, max_lag)
    aligned = compensate_delay(test, lag, len(ref))
    energy = float(np.dot(aligned, aligned))
    gain = float(np.dot(ref, aligned) / energy) if energy > 0 else 0.0
    return aligned * gain, lag, gain


def _db(ratio: float) -> float:
    return 10.0 * math.log10(max(ratio, 1e-30))


def snr_db(clean: Any, test: Any, max_lag: int = 0) -> float:
    """SNR of ``test`` against the known ``clean`` after the best lag (within ``max_lag``) and best gain."""
    import numpy as np

    ref = np.asarray(clean, dtype=np.float64)
    aligned, _, _ = align_to_reference(ref, test, max_lag)
    noise = float(np.sum((ref - aligned) ** 2))
    return _db(float(np.sum(ref ** 2)) / max(noise, 1e-30))


def si_sdr_db(clean: Any, test: Any, max_lag: int = 0) -> float:
    """Scale-invariant SDR (Le Roux et al., 2019): project ``test`` on ``clean``; the rest is distortion plus noise."""
    import numpy as np

    ref = np.asarray(clean, dtype=np.float64)
    lag = estimate_lag(ref, test, max_lag) if max_lag else 0
    est = compensate_delay(test, lag, len(ref))
    ref, est = ref - ref.mean(), est - est.mean()
    energy = float(np.dot(ref, ref))
    if energy <= 0:
        return float("nan")
    target = (float(np.dot(est, ref)) / energy) * ref
    resid = est - target
    return _db(float(np.dot(target, target)) / max(float(np.dot(resid, resid)), 1e-30))


def speech_active_frames(clean: Any, frame: int = 1024, hop: int = 256, margin_db: float = 30.0) -> Any:
    """Boolean mask over STFT frames of the CLEAN signal that carry speech: within ``margin_db`` of its loud frames."""
    import numpy as np

    x = np.asarray(clean, dtype=np.float64)
    if len(x) < frame:
        return np.zeros(0, dtype=bool)
    count = 1 + (len(x) - frame) // hop
    idx = np.arange(frame)[None, :] + hop * np.arange(count)[:, None]
    level = 10 * np.log10(np.mean(x[idx] ** 2, axis=1) + 1e-12)
    return level > (np.percentile(level, 95) - margin_db)


def log_spectral_distance(clean: Any, test: Any, rate: int, mask: Any = None, frame: int = 1024, hop: int = 256,
                          low_hz: float = 50.0, high_hz: float = 8000.0, floor_db: float = -90.0) -> float:
    """Mean log-spectral distance in dB between two aligned signals, over ``mask`` frames (default: all).

    Per frame: the root mean square, over bins from ``low_hz`` to ``high_hz``, of the difference between the two log
    power spectra. Powers are floored ``floor_db`` below full scale so silence cannot dominate. 0 means identical;
    a few dB is audible but fine for speech; over about 6 dB the speech has been reshaped.
    """
    import numpy as np

    a, b = np.asarray(clean, dtype=np.float64), np.asarray(test, dtype=np.float64)
    n = min(len(a), len(b))
    if n < frame:
        return float("nan")
    count = 1 + (n - frame) // hop
    idx = np.arange(frame)[None, :] + hop * np.arange(count)[:, None]
    window = np.hanning(frame)
    pa = np.abs(np.fft.rfft(a[idx] * window, axis=1)) ** 2 / frame
    pb = np.abs(np.fft.rfft(b[idx] * window, axis=1)) ** 2 / frame
    bins = np.fft.rfftfreq(frame, 1.0 / rate)
    band = (bins >= low_hz) & (bins <= high_hz)
    floor = 10 ** (floor_db / 10)
    diff = 10 * np.log10(np.maximum(pa[:, band], floor)) - 10 * np.log10(np.maximum(pb[:, band], floor))
    per_frame = np.sqrt(np.mean(diff ** 2, axis=1))
    if mask is not None:
        mask = np.asarray(mask, dtype=bool)[:count]
        per_frame = per_frame[:len(mask)][mask[:len(per_frame)]]
    return float(np.mean(per_frame)) if len(per_frame) else float("nan")


def highpass_fft(samples: Any, rate: int, low_hz: float) -> Any:
    """Zero everything below ``low_hz`` (a brick-wall filter in the frequency domain; for scoring, not for audio).

    A recording's DC offset and rumble can hold a third of its energy. A cleaner that removes them is right to, so a
    score must not count that as damage: compare in the speech band by filtering both signals the same way first.
    """
    import numpy as np

    x = np.asarray(samples, dtype=np.float64)
    if low_hz <= 0 or len(x) == 0:
        return x
    spec = np.fft.rfft(x)
    spec[np.fft.rfftfreq(len(x), 1.0 / rate) < low_hz] = 0
    return np.fft.irfft(spec, len(x))


def _stft_frames(x: Any, frame: int, hop: int) -> Any:
    import numpy as np

    count = 1 + (len(x) - frame) // hop
    idx = np.arange(frame)[None, :] + hop * np.arange(count)[:, None]
    return np.abs(np.fft.rfft(x[idx] * np.hanning(frame), axis=1))


def stft_magnitude_snr_db(clean: Any, test: Any, mask: Any, frame: int = 1024, hop: int = 256) -> float:
    """SNR of the STFT magnitudes over the ``mask`` (speech) frames: blind to phase, so a causal filter that shifts the
    phase of a voice's low harmonics is not scored as noise, which a waveform SNR would do."""
    import numpy as np

    a, b = np.asarray(clean, dtype=np.float64), np.asarray(test, dtype=np.float64)
    n = min(len(a), len(b))
    if n < frame:
        return float("nan")
    ma, mb = _stft_frames(a[:n], frame, hop), _stft_frames(b[:n], frame, hop)
    keep = np.asarray(mask, dtype=bool)[:len(ma)]
    ma, mb = ma[:len(keep)][keep], mb[:len(keep)][keep]
    if not len(ma):
        return float("nan")
    return _db(float(np.sum(ma ** 2)) / max(float(np.sum((ma - mb) ** 2)), 1e-30))


def pause_level_dbfs(clean: Any, test: Any, frame: int = 1024, hop: int = 256) -> float:
    """RMS level in dBFS of ``test`` over the frames where ``clean`` holds no speech: what noise is left in the pauses."""
    import numpy as np

    a, b = np.asarray(clean, dtype=np.float64), np.asarray(test, dtype=np.float64)
    n = min(len(a), len(b))
    if n < frame:
        return float("nan")
    quiet = ~np.asarray(speech_active_frames(a[:n], frame, hop), dtype=bool)
    count = len(quiet)
    idx = np.arange(frame)[None, :] + hop * np.arange(count)[:, None]
    if not quiet.any():
        return float("nan")
    return float(10 * np.log10(np.mean(b[:n][idx][quiet] ** 2) + 1e-12))


def evaluate(clean: Any, test: Any, rate: int, max_lag: int, low_hz: float = 70.0) -> dict[str, float]:
    """Reference-based scores of ``test`` against the known ``clean`` (1-D, same rate): delay, SNR, SI-SDR, LSD.

    Both signals are high-passed at ``low_hz`` first (0 turns that off), so DC and rumble do not count either way.
    """
    ref = highpass_fft(clean, rate, low_hz)
    est = highpass_fft(test, rate, low_hz)
    aligned, lag, gain = align_to_reference(ref, est, max_lag)
    mask = speech_active_frames(ref)
    return {
        "lag_samples": lag,
        "gain": round(gain, 4),
        "snr_db": round(snr_db(ref, est, max_lag), 2),
        "si_sdr_db": round(si_sdr_db(ref, est, max_lag), 2),
        "lsd_speech_db": round(log_spectral_distance(ref, aligned, rate, mask), 3),
        "mag_snr_speech_db": round(stft_magnitude_snr_db(ref, aligned, mask), 2),
        "pause_level_dbfs": round(pause_level_dbfs(ref, aligned / gain if gain else aligned), 2),
    }


def word_error_rate(reference: str, hypothesis: str) -> float:
    """Word error rate of ``hypothesis`` against ``reference``: edit distance over words, ignoring case and punctuation."""
    def words(text: str) -> list[str]:
        return re.sub(r"[^a-z0-9' ]+", " ", text.lower()).split()

    ref, hyp = words(reference), words(hypothesis)
    if not ref:
        return 0.0 if not hyp else float(len(hyp))
    row = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        prev, row[0] = row[0], i
        for j, h in enumerate(hyp, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (r != h))
    return row[-1] / len(ref)


# -- measurements that need no clean reference --------------------------------------------------------------------------

def level_stats(samples: Any) -> dict[str, float]:
    """RMS and peak in dBFS of a ``(samples, channels)`` array (``-inf`` as -200 so the report stays JSON)."""
    import numpy as np

    x = np.asarray(samples, dtype=np.float64)
    if x.size == 0:
        return {"rms_dbfs": -200.0, "peak_dbfs": -200.0}
    rms = math.sqrt(float(np.mean(x ** 2)))
    peak = float(np.max(np.abs(x)))
    return {"rms_dbfs": round(max(20 * math.log10(max(rms, 1e-10)), -200.0), 2),
            "peak_dbfs": round(max(20 * math.log10(max(peak, 1e-10)), -200.0), 2)}


def parse_ebur128(stderr: str) -> dict[str, float]:
    """Integrated loudness (LUFS) and range (LU) from the summary FFmpeg's ``ebur128`` filter prints at the end."""
    tail = stderr[stderr.rfind("Summary:"):] if "Summary:" in stderr else ""
    out: dict[str, float] = {}
    for key, pattern in (("lufs", r"\bI:\s+(-?[\d.]+|-inf)\s+LUFS"), ("lra", r"\bLRA:\s+(-?[\d.]+)\s+LU")):
        found = re.search(pattern, tail)
        if found:
            out[key] = -70.0 if found.group(1) == "-inf" else float(found.group(1))
    return out


# -- running the methods ------------------------------------------------------------------------------------------------

def exit_words(code: int) -> str:
    """``exited 1``, or ``was killed by SIGSEGV`` for a negative return code (a signal, which prints nothing)."""
    if code < 0:
        try:
            import signal  # noqa: PLC0415

            return f"was killed by {signal.Signals(-code).name}"
        except (ValueError, ImportError):
            return f"was killed by signal {-code}"
    return f"exited {code}"


def failure_message(argv: Sequence[str], code: int, stderr: str | None, stdout: str | None = None) -> str:
    """``ffmpeg exited 1: <its last words>``: the exit (or signal) and the tail of stderr, else of stdout, else says
    the tool printed nothing, so a TOOL_FAILED line is never blank after the colon."""
    tail = (stderr or "").strip()[-600:] or (stdout or "").strip()[-600:]
    return f"{Path(argv[0]).name} {exit_words(code)}: {tail or '(it printed nothing)'}"


def _run(argv: Sequence[str], **kw: Any) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(list(argv), capture_output=True, text=True, check=True, **kw)
    except FileNotFoundError:
        raise DialogueCleanError(f"{argv[0]} is not installed") from None
    except subprocess.CalledProcessError as exc:
        raise DialogueCleanError(failure_message(argv, exc.returncode, exc.stderr, exc.stdout)) from None


def _ffmpeg(opts: Mapping[str, Any]) -> str:
    return opts.get("ffmpeg") or os.environ.get("FFMPEG") or shutil.which("ffmpeg") or DEFAULT_FFMPEG


def _deepfilter(opts: Mapping[str, Any]) -> str:
    return opts.get("deepfilter_bin") or os.environ.get("DEEPFILTER_BIN") or DEFAULT_DEEPFILTER_BIN


def _loudness(ffmpeg: str, path: Path) -> dict[str, float]:
    try:
        done = subprocess.run([ffmpeg, "-nostdin", "-hide_banner", "-nostats", *PROTOCOL_WHITELIST, "-i", str(path), "-af", "ebur128",
                               "-f", "null", "-"], capture_output=True, text=True, timeout=300)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return {}
    return parse_ebur128(done.stderr)


def ffmpeg_filter_chain(opts: Mapping[str, Any]) -> str:
    """The FFmpeg ``-af`` chain of an ffmpeg method (a pure function of the options, so a test can read it)."""
    chain = []
    if opts["highpass_hz"] > 0:
        chain.append(f"highpass=f={opts['highpass_hz']:g}")
    if opts["method"] == "ffmpeg_afftdn":
        # nf is the assumed noise floor. Noise tracking (tn=1) is left off: measured on a tone in steady hiss, it
        # took 1 dB off the hiss where 12 were asked; without it the filter takes the 12.
        chain.append(f"afftdn=nr={opts['reduction_db']:g}:nf=-35")
    else:
        raise DialogueCleanError(f"{opts['method']} is not an ffmpeg method")
    return ",".join(chain)


def deepfilter_argv(binary: str, opts: Mapping[str, Any], outdir: Path, source: Path) -> list[str]:
    """The ``deep-filter`` command line. ``-D`` asks the tool to remove its own delay; the module then still measures
    what is left and removes that too, so the contract does not depend on the tool's flag."""
    argv = [binary, "-D", "-a", f"{opts['atten_limit_db']:g}"]
    if opts["postfilter"]:
        argv.append("--pf")
    return argv + ["-o", str(outdir), str(source)]


def filter_argv(ffmpeg: str, opts: Mapping[str, Any], src: Path, dst: Path, fallback: bool = False) -> list[str]:
    """An ffmpeg method's filter run (a pure function, so a test can read it); ``fallback`` adds ``FALLBACK_ARGS``."""
    return [ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", *(FALLBACK_ARGS if fallback else ()), "-y",
            *PROTOCOL_WHITELIST, "-i", str(src), "-af", ffmpeg_filter_chain(opts), "-c:a", "pcm_f32le", str(dst)]


def _filter(ffmpeg: str, opts: Mapping[str, Any], src: Path, dst: Path, ran: dict[str, Any]) -> None:
    """The filter run, and once more with ``FALLBACK_ARGS`` if it fails; both failures are named if the second fails
    too. A fallback is put in ``ran`` (the report's ``ffmpeg_fallback``) and the first failure on stderr."""
    try:
        _run(filter_argv(ffmpeg, opts, src, dst))
        return
    except DialogueCleanError as first:
        if "is not installed" in str(first):
            raise
        failed = str(first)
    try:
        _run(filter_argv(ffmpeg, opts, src, dst, fallback=True))
    except DialogueCleanError as second:
        raise DialogueCleanError(f"{failed}; again with {' '.join(FALLBACK_ARGS)}: {second}") from None
    ran["ffmpeg_fallback"] = FALLBACK_NOTE
    print(f"dialogue_clean: {opts['method']}'s filter run failed ({failed}); it ran with {' '.join(FALLBACK_ARGS)}",
          file=sys.stderr, flush=True)


def stft_size(rate: int) -> int:
    """The WPE analysis frame: the power of two nearest 32 ms (512 at 16 kHz, 2048 at 48 kHz); the hop is a quarter."""
    return 1 << max(8, round(math.log2(rate * 0.032)))


def dereverb(mono: Any, rate: int, taps: int = 10, delay: int = 3, iterations: int = 3) -> Any:
    """One channel's late reverberation removed by nara_wpe's ``wpe_v8`` over a Hann STFT (quarter hop, overlap-add
    with the window's own square sum, so an unchanged spectrum comes back sample for sample). Same length out."""
    import importlib.util  # noqa: PLC0415
    import numpy as np

    if "nara_wpe" not in _WPE:
        spec = importlib.util.spec_from_file_location("nara_wpe_wpe", Path(__file__).with_name("nara_wpe") / "wpe.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _WPE["nara_wpe"] = module
    size = stft_size(rate)
    hop = size // 4
    x = np.asarray(mono, np.float64)
    n = len(x)
    padded = np.concatenate([np.zeros(size), x, np.zeros(size + (-n) % hop)])
    window = np.hanning(size + 1)[:-1]
    count = (len(padded) - size) // hop + 1
    index = np.arange(size)[None, :] + hop * np.arange(count)[:, None]
    spectrum = np.fft.rfft(padded[index] * window, axis=1)               # (T, F)
    observed = spectrum.T[:, None, :]                                    # (F, D=1, T)
    clean = _WPE["nara_wpe"].wpe_v8(observed, taps=taps, delay=delay, iterations=iterations, statistics_mode="full")
    frames = np.fft.irfft(clean[:, 0, :].T, n=size, axis=1) * window
    out = np.zeros(len(padded))
    norm = np.zeros(len(padded))
    np.add.at(out, index, frames)
    np.add.at(norm, index, np.broadcast_to(window ** 2, frames.shape))
    out = np.where(norm > 1e-8, out / np.maximum(norm, 1e-8), 0.0)
    return out[size:size + n]


_WPE: dict[str, Any] = {}


def _process_channel(opts: Mapping[str, Any], mono: Any, rate: int, tmp: Path, tag: str,
                     ran: dict[str, Any] | None = None) -> Any:
    """One channel through the chosen method: returns float samples, possibly delayed, at the input rate."""
    import numpy as np

    if opts["method"] == "wpe":
        return dereverb(mono, rate, opts["wpe_taps"], opts["wpe_delay"], opts["wpe_iterations"]).astype(np.float32)
    ffmpeg = _ffmpeg(opts)
    src = tmp / f"{tag}_in.wav"
    if opts["method"] == "deepfilternet3":
        if rate != DFN_RATE:
            write_wav(src, mono, rate, 32)
            up = tmp / f"{tag}_48k.wav"
            _run([ffmpeg, "-nostdin", "-loglevel", "error", "-y", *PROTOCOL_WHITELIST, "-i", str(src), "-ar", str(DFN_RATE), "-c:a", "pcm_f32le", str(up)])
            src = up
        else:
            write_wav(src, mono, rate, 32)
        outdir = tmp / f"{tag}_dfn"
        outdir.mkdir()
        _run(deepfilter_argv(_deepfilter(opts), opts, outdir, src))
        produced = outdir / src.name
        if not produced.exists():
            raise DialogueCleanError("deep-filter wrote no output")
        cleaned, got = read_wav(produced)
        cleaned = cleaned[:, 0]
        if got != rate:
            back = tmp / f"{tag}_back.wav"
            write_wav(tmp / f"{tag}_got.wav", cleaned, got, 32)
            _run([ffmpeg, "-nostdin", "-loglevel", "error", "-y", *PROTOCOL_WHITELIST, "-i", str(tmp / f"{tag}_got.wav"), "-ar", str(rate),
                  "-c:a", "pcm_f32le", str(back)])
            cleaned = read_wav(back)[0][:, 0]
        return cleaned
    write_wav(src, mono, rate, 32)
    dst = tmp / f"{tag}_out.wav"
    _filter(ffmpeg, opts, src, dst, {} if ran is None else ran)
    return np.asarray(read_wav(dst)[0][:, 0])


def _peak_rss_mb() -> dict[str, float]:
    try:
        import resource
    except ImportError:  # not on Windows; the report just omits it
        return {}
    scale = 1024 * 1024 if sys.platform == "darwin" else 1024  # ru_maxrss is bytes on macOS, KiB on Linux
    return {"self_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / scale, 1),
            "children_mb": round(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / scale, 1)}


def run(spec: Mapping[str, Any], workdir: Path) -> dict[str, Any]:
    """Clean one speech take. Writes ``out/cleaned.wav`` and ``out/report.json`` under ``workdir``; returns the report."""
    started = time.perf_counter()
    opts = validate_spec(spec)
    workdir = Path(workdir)
    source = workdir / opts["audio"]
    if not source.is_file():
        raise DialogueCleanError(f"input {opts['audio']} is missing")
    ffmpeg = _ffmpeg(opts)
    check_components(opts, ffmpeg)   # a missing filter or encoder is refused by name before anything is decoded
    ran: dict[str, Any] = {}
    import numpy as np

    out = workdir / "out"
    out.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="dialogue_clean_") as scratch:
        tmp = Path(scratch)
        # Decode whatever came in to float WAV at its own rate and channel count (the output must match both).
        decoded = tmp / "decoded.wav"
        _run([ffmpeg, "-nostdin", "-loglevel", "error", "-y", *PROTOCOL_WHITELIST, "-i", str(source), "-vn", "-map", "0:a:0",
              "-c:a", "pcm_f32le", str(decoded)])
        if decoded.stat().st_size > 4 * MAX_TOTAL_SAMPLES + 4096:
            raise DialogueCleanError(f"the take is longer than this op cleans in one call ({MAX_TOTAL_SAMPLES // 96000} "
                                     "s of stereo, or twice that of mono, at 48 kHz): cut it at a pause and clean the parts")
        audio, rate = read_wav(decoded)
        audio = audio.astype(np.float32)   # half the memory of float64; the input was float32 already
        frames, channels = audio.shape
        if frames == 0:
            raise DialogueCleanError("input has no audio samples")
        decode_s = time.perf_counter() - started

        pad = int(round(opts["tail_pad_s"] * rate))
        padded = np.concatenate([audio, np.zeros((pad, channels), np.float32)]) if pad else audio
        max_lag = int(round(opts["max_lag_s"] * rate))
        method_started = time.perf_counter()
        cleaned = np.zeros_like(audio)
        lags: list[int] = []
        for ch in range(channels):
            processed = _process_channel(opts, padded[:, ch], rate, tmp, f"c{ch}", ran).astype(np.float32)
            # The delay of THIS method on THIS take, measured against the input and removed.
            lag = estimate_lag(padded[:, ch], processed, max_lag)
            lags.append(lag)
            start, end, at = delay_window(lag, frames, len(processed))
            cleaned[at:at + end - start, ch] = processed[start:end]
            del processed
        del padded
        method_s = time.perf_counter() - method_started

        wav = out / "cleaned.wav"
        clipped = write_wav(wav, cleaned, rate, opts["bit_depth"])
        written, written_rate = read_wav(wav)
        facts = wav_facts(wav)
        if (written.shape != audio.shape or written_rate != rate
                or (facts["rate"], facts["channels"], facts["samples"]) != (rate, channels, frames)):
            # the contract, from the decoded samples and again from the file's own header; never ship a take that breaks it
            raise DialogueCleanError("cleaned.wav does not match the input's rate, channels and length")
        loud_before = {**level_stats(audio), **_loudness(ffmpeg, decoded)}
        loud_after = {**level_stats(written), **_loudness(ffmpeg, wav)}

    seconds = frames / rate
    report = {
        "schema": "dialogue_clean/1",
        "method": opts["method"],
        "options": {k: v for k, v in opts.items() if k not in ("audio", "deepfilter_bin", "ffmpeg")},
        "input": {"name": opts["audio"], "sha256": sha256_file(source), "sample_rate": rate, "channels": channels,
                  "samples": frames, "seconds": round(seconds, 3)},
        "output": {"name": "out/cleaned.wav", "sha256": sha256_file(wav), "sample_rate": rate, "channels": channels,
                   "samples": frames, "bit_depth": opts["bit_depth"], "clipped_samples": clipped,
                   "same_length_and_rate_as_input": True},
        "delay": {"measured_samples_per_channel": lags, "measured_ms": [round(1000.0 * v / rate, 2) for v in lags],
                  "compensated": True, "tail_pad_samples": pad},
        "loudness": {"before": loud_before, "after": loud_after},
        "timings": {"decode_s": round(decode_s, 3), "method_s": round(method_s, 3),
                    "total_s": round(time.perf_counter() - started, 3),
                    "seconds_per_input_second": round((time.perf_counter() - started) / seconds, 3)},
        "peak_rss": _peak_rss_mb(),
    }
    if ran.get("ffmpeg_fallback"):
        report["ffmpeg_fallback"] = ran["ffmpeg_fallback"]
    (out / "report.json").write_text(json.dumps({k: v for k, v in report.items() if k not in VOLATILE}, indent=1,
                                                sort_keys=True))
    return report


def main(argv: Sequence[str] | None = None) -> int:
    """``python dialogue_clean.py spec.json [workdir]``: run a spec file; print the report, or ``TOOL_FAILED <why>``."""
    args = list(sys.argv[1:] if argv is None else argv)
    if not 1 <= len(args) <= 2:
        print("usage: dialogue_clean.py spec.json [workdir]", file=sys.stderr)
        return 2
    try:
        spec = json.loads(Path(args[0]).read_text())
        report = run(spec, Path(args[1]) if len(args) == 2 else Path.cwd())
    except (DialogueCleanError, OSError, ValueError) as exc:
        print(f"TOOL_FAILED {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
