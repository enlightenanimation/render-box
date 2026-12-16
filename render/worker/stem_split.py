"""``audio.separate``: a song or a mix split into its stems with Demucs' htdemucs model (MIT code, MIT weights,
0.08 GB), on CPU. FFmpeg decodes the sound to 44.1 kHz stereo; the model gives drums, bass, other and vocals; each is
written as a 24-bit WAV, and the report says how closely the stems add back up to the input. The weights are read
from a folder in the image and never fetched at call time."""
from __future__ import annotations

import json
import os
import subprocess
import wave
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
RATE = 44_100
#: The longest sound one call splits, in seconds.
MAX_S = 600.0
MODEL = "htdemucs"
#: Where the image keeps the model: ``htdemucs.yaml`` and the checkpoint it names.
REPO = Path("/opt/tools/models/demucs")
STEMS = ("four", "vocals")


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The sound gave no result worth using."""


def decode(ffmpeg: str, name: str) -> Any:
    """The input's sound as float samples, shape (2, n), at ``RATE``."""
    import numpy as np
    done = subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-i", name, "-vn", "-ac", "2", "-ar", str(RATE),
                           "-f", "f32le", "-"], capture_output=True, check=False)
    if done.returncode or len(done.stdout) < 8:
        raise Failure(f"{name} has no sound FFmpeg can read")
    return np.frombuffer(done.stdout, dtype="<f4").reshape(-1, 2).T.copy()


def separate(samples: Any, repo: Path) -> dict[str, Any]:
    """Demucs on ``samples``: each of the model's sources by name, the same shape as the input."""
    try:
        import torch
        from demucs.apply import apply_model
        from demucs.pretrained import get_model
    except ImportError:
        raise Absent("this image carries no Demucs") from None
    if not (repo / f"{MODEL}.yaml").is_file():
        raise Absent("this image carries no Demucs' htdemucs weights")
    # Demucs' own loader calls torch.load on a pickled model, which torch 2.6's weights-only default refuses; the
    # htdemucs file is the image's own, held to its pinned hash, so the full load is asked for by torch's own switch.
    os.environ["TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD"] = "1"
    model = get_model(MODEL, repo=repo)
    model.eval()
    sound = torch.from_numpy(samples)
    level = sound.mean(0)
    mean, spread = level.mean(), level.std() + 1e-8
    with torch.no_grad():       # shifts=0: no random time shift, so the same input gives the same stems
        found = apply_model(model, ((sound - mean) / spread)[None], shifts=0, split=True, overlap=0.25, device="cpu")[0]
    found = found * spread + mean
    return {name: found[i].numpy() for i, name in enumerate(model.sources)}


def write_wav(path: Path, samples: Any) -> None:
    """``samples`` (2, n) as a 24-bit stereo WAV at ``RATE``."""
    import numpy as np
    whole = (np.clip(samples.T, -1.0, 1.0) * 8_388_607).astype("<i4")
    with wave.open(str(path), "wb") as out:
        out.setnchannels(2)
        out.setsampwidth(3)
        out.setframerate(RATE)
        out.writeframes(np.ascontiguousarray(whole).view(np.uint8).reshape(-1, 4)[:, :3].tobytes())


def _db(value: float) -> float:
    import math
    return round(20 * math.log10(max(value, 1e-9)), 2)


def split(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    try:
        import numpy as np
    except ImportError:
        raise Absent("this image carries no numpy") from None
    unknown = set(params) - {"audio", "stems"}
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")
    wanted = params.get("stems", "four")
    if wanted not in STEMS:
        raise Refusal(f"params.stems is one of {', '.join(STEMS)}")
    samples = decode(tools.get("ffmpeg", "ffmpeg"), str(params["audio"]))
    seconds = samples.shape[1] / RATE
    if seconds > MAX_S:
        raise Failure(f"the sound is {seconds:.0f} s: one call splits up to {MAX_S:.0f} s; cut it with audio.process first")
    found = separate(samples, Path(tools.get("demucs") or REPO))
    if wanted == "vocals":
        found = {"vocals": found["vocals"], "instrumental": sum(v for k, v in found.items() if k != "vocals")}
    (OUT / "stems").mkdir(parents=True, exist_ok=True)
    rows = []
    for name, stem in found.items():
        write_wav(OUT / "stems" / f"{name}.wav", stem)
        rows.append({"file": f"out/stems/{name}.wav", "stem": name, "peak_db": _db(float(np.abs(stem).max())),
                     "rms_db": _db(float(np.sqrt((stem ** 2).mean())))})
    gap = float(np.sqrt(((sum(found.values()) - samples) ** 2).mean())) / max(float(np.sqrt((samples ** 2).mean())), 1e-9)
    report = {"op": "audio.separate", "model": "Demucs htdemucs (MIT)", "seconds": round(seconds, 3), "rate": RATE,
              "format": "24-bit stereo WAV", "stems": rows, "sum_error_db": _db(gap),
              "note": "sum_error_db is the level of what the stems leave out or add when summed, against the input: "
                      "the lower the better, and under -30 the stems add back up to the mix"}
    (OUT / "separate.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"stems": [r["stem"] for r in rows], "seconds": report["seconds"], "sum_error_db": report["sum_error_db"]}
