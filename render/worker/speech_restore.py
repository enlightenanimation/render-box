"""``audio.restore``: a band-limited or noisy speech recording given back as clean 48 kHz speech with LavaSR v2
(Yatharth Sharma; Apache-2.0 code and weights, 57 MB), on CPU.

FFmpeg decodes the first audio stream to 48 kHz mono. The sound is brought to the band it truly carries
(``input_rate``: a phone call is 8000, most voice notes and TTS 16000 or 24000), LavaSR's denoiser cleans it at
16 kHz (``denoise``) and its Vocos-based enhancer rebuilds the band above, up to 24 kHz; below ``input_rate / 2`` the
original's own band is kept (LavaSR's crossover). The result is a 24-bit mono WAV at 48 kHz, exactly as long as the
input. The report measures the share of energy above ``input_rate / 2`` before and after: a restore that adds no
high band, or that gives back silence or non-finite samples, fails. Whether the words survived is a second check:
``audio.transcribe`` on the input and the output. The weights are read from a folder in the image, never fetched.
"""
from __future__ import annotations

import json
import math
import subprocess
import wave
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
RATE = 48_000
#: The longest recording one call restores, in seconds.
MAX_S = 600.0
#: The bands a recording may truly carry, as the sample rate that holds them.
INPUT_RATES = (8_000, 16_000, 22_050, 24_000)
PARAMS = frozenset({"audio", "input_rate", "denoise"})
#: Where the image keeps LavaSR's files: ``enhancer_v2/{config.yaml,pytorch_model.bin}`` and ``denoiser/denoiser.bin``.
MODEL = Path("/opt/tools/models/lavasr")
#: The high band must gain at least this much of the whole energy, in dB, or the restore added nothing.
MIN_GAIN_DB = 3.0


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The sound gave no result worth using."""


def decode(ffmpeg: str, name: str) -> Any:
    """The input's first audio stream as float32 mono samples at ``RATE``."""
    import numpy as np
    done = subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-i", name, "-vn", "-ac", "1", "-ar", str(RATE),
                           "-f", "f32le", "-"], capture_output=True, check=False)
    if done.returncode or len(done.stdout) < 4 * RATE // 10:
        raise Failure(f"{name} has no sound FFmpeg can read, or under 0.1 s of it")
    return np.frombuffer(done.stdout, dtype="<f4").copy()


def high_share_db(samples: Any, edge_hz: float) -> float:
    """The energy above ``edge_hz`` as a share of the whole, in dB (-120 for none)."""
    import numpy as np
    power = np.abs(np.fft.rfft(samples.astype(np.float64))) ** 2
    freqs = np.fft.rfftfreq(samples.size, 1.0 / RATE)
    total = float(power.sum())
    high = float(power[freqs >= edge_hz].sum())
    return round(10 * math.log10(max(high / total, 1e-12)), 2) if total > 0 else -120.0


def _db(value: float) -> float:
    return round(20 * math.log10(max(value, 1e-9)), 2)


def enhance(samples: Any, input_rate: int, denoise: bool, model: Path) -> Any:
    """LavaSR v2 on ``samples`` (48 kHz mono): 48 kHz mono, about as long as the input."""
    try:
        import torch
        import torchaudio
        from LavaSR.enhancer.linkwitz_merge import FastLRMerge
        from LavaSR.model import LavaEnhance2
    except ImportError:
        raise Absent("this image carries no LavaSR") from None
    for part in ("enhancer_v2/config.yaml", "enhancer_v2/pytorch_model.bin", "denoiser/denoiser.bin"):
        if not (model / part).is_file():
            raise Absent(f"this image carries no LavaSR weights ({part})")
    torch.manual_seed(0)
    lava = LavaEnhance2(str(model), "cpu")      # a local folder: LavaSR downloads only for its Hub name
    wav = torch.from_numpy(samples)
    # LavaSR's own load_wav: down to the band the recording carries, then to the denoiser's 16 kHz
    wav = torchaudio.functional.resample(wav, RATE, input_rate)
    wav = torchaudio.functional.resample(wav, input_rate, 16_000).unsqueeze(0)
    lava.bwe_model.lr_refiner = FastLRMerge(device="cpu", cutoff=input_rate // 2, transition_bins=1024)
    with torch.inference_mode():
        out = lava.enhance(wav, enhance=True, denoise=denoise, batch=False)
    return out.reshape(-1).float().numpy()


def write_wav(path: Path, samples: Any) -> None:
    """``samples`` as a 24-bit mono WAV at ``RATE``."""
    import numpy as np
    whole = (np.clip(samples, -1.0, 1.0) * 8_388_607).astype("<i4")
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(3)
        out.setframerate(RATE)
        out.writeframes(np.ascontiguousarray(whole).view(np.uint8).reshape(-1, 4)[:, :3].tobytes())


def options(params: Mapping[str, Any]) -> tuple[int, bool]:
    unknown = set(params) - PARAMS
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")
    input_rate = params.get("input_rate", 16_000)
    if type(input_rate) is not int or input_rate not in INPUT_RATES:
        raise Refusal(f"params.input_rate is one of {', '.join(map(str, INPUT_RATES))}")
    denoise = params.get("denoise", True)
    if type(denoise) is not bool:
        raise Refusal("params.denoise is true or false")
    return input_rate, denoise


def check(before: Any, after: Any, input_rate: int) -> dict[str, Any]:
    """The report's measures and the reason a restore failed, if it did."""
    import numpy as np
    edge = input_rate / 2
    if not np.isfinite(after).all():
        raise Failure("LavaSR gave non-finite samples")
    rms = float(np.sqrt((after.astype(np.float64) ** 2).mean()))
    if rms < 1e-5:
        raise Failure("LavaSR gave back silence")
    high_before, high_after = high_share_db(before, edge), high_share_db(after, edge)
    gain = round(high_after - high_before, 2)
    row = {"high_band_hz": [edge, RATE / 2], "high_share_before_db": high_before, "high_share_after_db": high_after,
           "high_band_gain_db": gain, "rms_before_db": _db(float(np.sqrt((before.astype(np.float64) ** 2).mean()))),
           "rms_after_db": _db(rms), "peak_after_db": _db(float(np.abs(after).max()))}
    if gain < MIN_GAIN_DB:
        raise Failure(f"the band above {edge:.0f} Hz gained {gain} dB of the whole (under {MIN_GAIN_DB}): the recording "
                      "already carries it, or input_rate is wrong; set input_rate to the band it truly has")
    return row


def restore(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    try:
        import numpy as np
    except ImportError:
        raise Absent("this image carries no numpy") from None
    input_rate, denoise = options(params)
    before = decode(tools.get("ffmpeg", "ffmpeg"), str(params["audio"]))
    seconds = before.size / RATE
    if seconds > MAX_S:
        raise Failure(f"the sound is {seconds:.0f} s: one call restores up to {MAX_S:.0f} s; cut it at its pauses first")
    after = enhance(before, input_rate, denoise, Path(tools.get("lavasr") or MODEL))
    after = np.pad(after[:before.size], (0, max(0, before.size - after.size)))   # exactly the input's length
    measures = check(before, after, input_rate)
    OUT.mkdir(parents=True, exist_ok=True)
    write_wav(OUT / "restored.wav", after)
    report = {"op": "audio.restore", "model": "LavaSR v2 (Apache-2.0), enhancer_v2 and denoiser",
              "seconds": round(seconds, 3), "rate": RATE, "format": "24-bit mono WAV", "input_rate": input_rate,
              "denoise": denoise, **measures,
              "note": "high_band_gain_db is how much the band above input_rate / 2 grew as a share of the whole; the "
                      "band below is the original's own. Check the words with audio.transcribe on both files."}
    (OUT / "restore.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"seconds": report["seconds"], "high_band_gain_db": measures["high_band_gain_db"]}
