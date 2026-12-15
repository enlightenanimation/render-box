"""``audio.master_match``: master a mix to sound like a reference track with Matchering 2 (Sergree, GPL-3.0), run as
its own program in its own Python (``/opt/tools/matchering``), and measure what moved.

Matchering matches the reference's loudness, frequency response, peak level and stereo width; this file only starts it
and measures the three files with FFmpeg (EBU R128 integrated loudness) and NumPy (the long-term spectrum in
third-octave bands, each normalised to its own mean). out/master.json says how far the target and the result sit from
the reference on both, so a caller sees the move instead of trusting it.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
#: The whole program Matchering runs: its own entry point with the three paths, nothing of ours inside it.
RUN = ("import sys, matchering as mg; mg.process(target=sys.argv[1], reference=sys.argv[2], "
       "results=[mg.pcm24(sys.argv[3])])")
RATE = 44100
BANDS = [25 * 2 ** (k / 3) for k in range(31)]   # 25 Hz to 25.6 kHz, third-octave centres


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The inputs gave no result worth using."""


def loudness(ffmpeg: str, path: str) -> float:
    done = subprocess.run([ffmpeg, "-hide_banner", "-nostats", "-i", path, "-af", "ebur128", "-f", "null", "-"],
                          capture_output=True, text=True)
    found = re.findall(r"I:\s+(-?[\d.]+) LUFS", done.stderr)
    if not found:
        raise Failure(f"FFmpeg measured no loudness in {Path(path).name}")
    return float(found[-1])


def spectrum(ffmpeg: str, path: str) -> list[float]:
    import numpy as np
    raw = subprocess.run([ffmpeg, "-v", "error", "-i", path, "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    if x.size < RATE:
        raise Failure(f"{Path(path).name} is shorter than one second")
    n = 8192
    frames = x[: x.size // n * n].reshape(-1, n) * np.hanning(n)
    power = (np.abs(np.fft.rfft(frames, axis=1)) ** 2).mean(axis=0)
    freqs = np.fft.rfftfreq(n, 1 / RATE)
    out = []
    for f in BANDS:
        band = power[(freqs >= f / 2 ** (1 / 6)) & (freqs < f * 2 ** (1 / 6))]
        out.append(float(10 * np.log10(band.mean() + 1e-20)) if band.size else float("nan"))
    level = np.nanmean(out)
    return [round(v - level, 2) for v in out]


def distance(a: list[float], b: list[float]) -> float:
    pairs = [(x, y) for x, y in zip(a, b) if x == x and y == y]
    return round(sum(abs(x - y) for x, y in pairs) / len(pairs), 2)


def master(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    unknown = set(params) - {"audio", "reference"}
    if unknown:
        raise Refusal(f"audio.master_match takes audio and reference, not {sorted(unknown)}")
    python, ffmpeg = tools.get("python.matchering"), tools.get("ffmpeg")
    if not python or not Path(python).exists() or not ffmpeg:
        raise Absent("this image carries no Matchering")
    OUT.mkdir(exist_ok=True)
    work = OUT / ".master"
    work.mkdir(exist_ok=True)
    wavs = {}
    for key in ("audio", "reference"):   # Matchering reads WAV and FLAC well; every input is decoded to 44.1 kHz WAV
        wavs[key] = str(work / f"{key}.wav")
        subprocess.run([ffmpeg, "-v", "error", "-y", "-i", params[key], "-ar", str(RATE), "-ac", "2", "-c:a", "pcm_f32le",
                        wavs[key]], check=True)
    result = OUT / "mastered.wav"
    done = subprocess.run([python, "-I", "-c", RUN, wavs["audio"], wavs["reference"], str(result)],
                          capture_output=True, text=True, timeout=1200)
    if done.returncode != 0 or not result.is_file():
        raise Failure(f"Matchering stopped: {(done.stderr or done.stdout).strip()[-400:]}")
    measured = {k: {"lufs": loudness(ffmpeg, p), "bands_db": spectrum(ffmpeg, p)}
                for k, p in (("target", wavs["audio"]), ("reference", wavs["reference"]), ("result", str(result)))}
    for p in wavs.values():
        Path(p).unlink()
    work.rmdir()
    ref = measured["reference"]
    report = {"lufs": {k: v["lufs"] for k, v in measured.items()},
              "loudness_gap_lu": {k: round(abs(measured[k]["lufs"] - ref["lufs"]), 2) for k in ("target", "result")},
              "spectrum_gap_db": {k: distance(measured[k]["bands_db"], ref["bands_db"]) for k in ("target", "result")},
              "bands_hz": [round(f, 1) for f in BANDS], "bands_db": {k: v["bands_db"] for k, v in measured.items()}}
    # bool(): the gaps are NumPy floats, whose comparison is a NumPy bool that json cannot write (farm, 14 Dec 2026).
    report["moved_toward_reference"] = bool(report["loudness_gap_lu"]["result"] <= report["loudness_gap_lu"]["target"]
                                            and report["spectrum_gap_db"]["result"] <= report["spectrum_gap_db"]["target"])
    (OUT / "master.json").write_text(json.dumps(report, indent=1))
    return {"moved_toward_reference": report["moved_toward_reference"]}
