"""Local English text and an approved voice prompt to a watermarked review WAV.

Optional self-hosted companion. No credentials, model downloads or engine calls.
Use a dedicated read-only model directory and a trusted offline Python environment.
"""
from __future__ import annotations

import argparse
import hashlib
from importlib import metadata
import importlib.util
import json
import os
from pathlib import Path
from statistics import median
import sys
from tempfile import TemporaryDirectory
import time
import wave

sys.path.insert(0, str(Path(__file__).resolve().parent))
from identity_common import check_consent, consent_template  # noqa: E402

REVISION = "71ccd1d0081b430592cea481f4307e764e07bc64"
CHATTERBOX = "ab55923c27757c90cfcc407baa57dc25a7d25217"
PERTH = "ff1c8ac55a976971245cdd53c18d6131ca00d993"
RUNTIME = {"torch": "2.6.0", "torchaudio": "2.6.0", "transformers": "5.2.0",
           "safetensors": "0.5.3", "s3tokenizer": "0.3.0", "diffusers": "0.29.0"}
# ResembleAI/chatterbox-nano. LFS SHA-256 for tensors, Git blob IDs for tokenizer files.
MODEL = {
    "added_tokens.json": (418, "fd85325cdfafc690469b6f0e8aeb5cf4649c1450"),
    "merges.txt": (456318, "226b0752cac7789c48f0cb3ec53eda48b7be36cc"),
    "s3gen_meanflow.safetensors": (1064875036, "d65cb687a2ed581ee6cc297e919ffefa63386944f42364ae13b78a594945514f"),
    "special_tokens_map.json": (470, "b2d2dbc845800c78fe98656af927d831ab4ff7b7"),
    "t3_nano_v1.safetensors": (869899204, "72b110185087d945dbdf54dee4e333848e1811bdd5fd6cb16ceb8da50006f0c9"),
    "tokenizer_config.json": (3878, "58bc759ea7dab3dd5442f0500e493f170eeba67f"),
    "ve.safetensors": (5695784, "f0921cab452fa278bc25cd23ffd59d36f816d7dc5181dd1bef9751a7fb61f63c"),
    "vocab.json": (999186, "a15dd0028acd1dd2c1c2394c80e1de8f3f12a0e4"),
}
# resemble-ai/Perth ff1c8ac55a976971245cdd53c18d6131ca00d993. Its loader selects the latest checkpoint.
WATERMARK = {
    "hparams.yaml": (257, "03e9a300ef13c03bc039ac5412c1b3f59686db1e"),
    "id.txt": (22, "f32f156dace7da3369e38d5bec5056f565edd285"),
    "perth_net_250000.pth.tar": (37429684, "22fbc47e03a4df700425819e9b5a1f81304f3a60"),
}
# resemble-ai/chatterbox ab55923c27757c90cfcc407baa57dc25a7d25217
LOADER = (11379, "e708f0c88abd6c615b64da725f344a1312098433")
ROLES = ("voice_owner", "script_rights", "others", "non_deceptive")


def verify_file(path: Path, pin: tuple[int, str]) -> None:
    size, digest = pin
    if path.is_symlink() or not path.is_file() or path.stat().st_size != size:
        raise ValueError(f"Check the size of {path.name}.")
    h = hashlib.sha256() if len(digest) == 64 else hashlib.sha1(f"blob {size}\0".encode())
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    if h.hexdigest() != digest:
        raise ValueError(f"Unrecognised {path.name} digest.")


def verify_folder(folder: Path, pins: dict) -> int:
    # Refuse unreviewed conditionals (notably conds.pt), alternate checkpoints and tokenizer overrides.
    if folder.is_symlink() or {p.name for p in folder.iterdir() if p.name != ".cache" or
                               p.is_symlink() or not p.is_dir()} != set(pins):
        raise ValueError("Use a dedicated directory containing only the pinned files.")
    for name, pin in pins.items():
        verify_file(folder / name, pin)
    return sum(size for size, _ in pins.values())


def package(name: str) -> Path:
    spec = importlib.util.find_spec(name)
    if not spec or not spec.origin:
        raise ValueError(f"Install the pinned {name} package in the isolated environment first.")
    root = Path(spec.origin).parent
    if name == "perth":
        loader = root / "perth_net/perth_net_implicit"
        verify_file(loader / "perth_watermarker.py", (2730, "e0edc841f26d38c0ee217698b0f2295b1f2011a3"))
        verify_file(loader / "checkpoint_manager.py", (2224, "ed66c14a95cb3fb704795cbda5c67055216e2aa6"))
    else:
        for dist, wanted in RUNTIME.items():
            if metadata.version(dist).split("+", 1)[0] != wanted:
                raise ValueError(f"Expected {dist} {wanted}.")
    return root


def verify_bundle(folder: Path) -> int:
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_IMPLICIT_TOKEN="1",
                      HF_HUB_DISABLE_TELEMETRY="1")
    size = verify_folder(folder, MODEL)
    size += verify_folder(package("perth") / "perth_net/pretrained/implicit", WATERMARK)
    if size > 2_000_000_000:
        raise ValueError("Voice bundle exceeds the size limit.")
    verify_file(package("chatterbox") / "tts_turbo.py", LOADER)
    return size


def check_bundle(folder: Path) -> dict:
    """Exercise imports and local text tokenization without constructing any speech or watermark model."""
    size = verify_bundle(folder)
    from chatterbox.tts_turbo import ChatterboxTurboTTS
    from perth import PerthImplicitWatermarker
    from transformers import AutoTokenizer

    if not callable(ChatterboxTurboTTS.from_local) or not callable(PerthImplicitWatermarker):
        raise ValueError("Missing Nano or Perth loader.")
    tokenizer = AutoTokenizer.from_pretrained(folder, local_files_only=True)
    if len(tokenizer) != 50276:
        raise ValueError("Unexpected Nano tokenizer vocabulary.")
    return {"bundle_bytes": size, "model_revision": REVISION, "chatterbox": CHATTERBOX,
            "perth": PERTH, "tokenizer_size": len(tokenizer), "inference_checked": False}


def check_watermark(marker, pcm, rate: int) -> None:
    """Require a positive upstream detection on the exact quantized samples to be written."""
    detected = marker.get_watermark(pcm.astype("float32") / 32768.0, sample_rate=rate)
    if detected.item() != 1:
        raise ValueError("Perth could not confirm the watermark on the PCM output.")


def load_local(folder: Path):
    size = verify_bundle(folder)
    import torch
    from chatterbox.tts_turbo import ChatterboxTurboTTS

    torch.set_num_threads(min(8, torch.get_num_threads()))
    model = ChatterboxTurboTTS.from_local(folder, device="cpu", nano=True)
    if model.model_label != "Nano" or type(model.watermarker).__name__ != "PerthImplicitWatermarker":
        raise ValueError("Require Nano with the upstream Perth watermarker.")

    def generate(text: str, prompt: Path):
        torch.manual_seed(0)
        with torch.inference_mode():
            samples = model.generate(text, audio_prompt_path=str(prompt))
        if (samples.ndim != 2 or samples.size(0) != 1 or samples.numel() < 1
                or not torch.isfinite(samples).all() or samples.abs().max() < 1e-6):
            raise ValueError("Missing or invalid mono audio.")
        pcm = (samples[0].clamp(-1, 1) * 32767).round().to(torch.int16).numpy().astype("<i2", copy=False)
        with torch.inference_mode():
            check_watermark(model.watermarker, pcm, model.sr)
        return model.sr, pcm.tobytes()

    return generate, {"bundle_bytes": size, "torch": str(torch.__version__), "threads": torch.get_num_threads(),
                      "chatterbox": CHATTERBOX, "perth": PERTH, "watermark": "Perth implicit detected on PCM"}


def read_inputs(files: dict) -> str:
    target, script = files["target"], files["script"]
    if target.suffix.lower() != ".wav" or script.suffix.lower() != ".txt" or script.stat().st_size > 4096:
        raise ValueError("Provide one short UTF-8 .txt line and a PCM .wav voice prompt.")
    text = script.read_text(encoding="utf-8").strip()
    if not 1 <= len(text) <= 300 or len(text.splitlines()) != 1 or not text.isprintable():
        raise ValueError("Use one nonempty English line of up to 300 characters.")
    with wave.open(str(target), "rb") as stream:
        duration = stream.getnframes() / stream.getframerate()
        if (not 6 <= duration <= 15 or stream.getnchannels() != 1 or stream.getsampwidth() != 2
                or not 8000 <= stream.getframerate() <= 96000):
            raise ValueError("Use 6 to 15 seconds of clear mono 16-bit PCM speech.")
        stream.setpos(stream.getnframes() - 1)
        if len(stream.readframes(1)) != 2:
            raise ValueError("Truncated voice prompt.")
    return text


def synthesize(generate, text: str, target: Path, measure: bool, out: Path) -> dict:
    times = []
    for _ in range(4 if measure else 1):
        start = time.perf_counter()
        rate, pcm = generate(text, target)
        times.append(time.perf_counter() - start)
        if rate != 24000 or not pcm or len(pcm) % 2:
            raise ValueError("Expected mono 24 kHz 16-bit audio.")
    take = out / "altered.wav"
    with wave.open(str(take), "wb") as audio:
        audio.setparams((1, 2, rate, 0, "NONE", ""))
        audio.writeframes(pcm)
    doc = {"altered": True, "disclosure_required": True, "review_required": True,
           "sha256": hashlib.sha256(take.read_bytes()).hexdigest(), "seconds": len(pcm) / (2 * rate),
           "first_generation_s": times[0], "model_revision": REVISION, "device": "cpu"}
    if measure:
        warm = times[1:]
        doc.update(warm_s=warm, median_warm_s=median(warm), within_300s=median(warm) <= 300)
    return doc


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project")
    p.add_argument("--target", type=Path)
    p.add_argument("--script", type=Path)
    p.add_argument("--check-bundle", action="store_true", help="check the local install without voice files or inference")
    p.add_argument("--consent", type=Path)
    p.add_argument("--model-dir", type=Path)
    p.add_argument("--out", type=Path, default=Path("out/nano-review"))
    p.add_argument("--execute", action="store_true")
    p.add_argument("--measure", action="store_true", help="one warmup and three timed generations of the same line")
    a = p.parse_args(argv)
    if a.check_bundle:
        if not a.model_dir or any((a.project, a.target, a.script, a.consent, a.measure, a.execute)):
            p.error("Use --check-bundle with --model-dir alone.")
        print(json.dumps(check_bundle(a.model_dir), indent=2))
        return 0
    if not all((a.project, a.target, a.script)):
        p.error("Supply --project, --target and --script for the consent template or a take.")
    files = {"target": a.target, "script": a.script}
    scope = {"workflow": "voice_nano", "revision": REVISION, "measure": a.measure}
    if not a.execute:
        read_inputs(files)
        print(json.dumps(consent_template(files, ROLES, a.project, scope=scope), indent=2))
        return 0
    if not a.model_dir:
        raise ValueError("Use --model-dir with an offline pinned Nano bundle.")
    hashes = check_consent(a.consent, files, ROLES, a.project, scope=scope)
    # Recheck the exact bytes before generating, then use only this private snapshot.
    with TemporaryDirectory() as temp:
        snapshot = {}
        for role, path in files.items():
            data = path.read_bytes()
            if hashlib.sha256(data).hexdigest() != hashes[role]:
                raise ValueError("An input changed after approval.")
            snapshot[role] = Path(temp) / (role + path.suffix)
            snapshot[role].write_bytes(data)
        text = read_inputs(snapshot)
        a.out.mkdir(mode=0o700, parents=True, exist_ok=False)
        start = time.perf_counter()
        generate, context = load_local(a.model_dir)
        context["setup_s"] = time.perf_counter() - start
        result = synthesize(generate, text, snapshot["target"], a.measure, a.out)
    (a.out / "review.json").write_text(json.dumps({**result, **context}, allow_nan=False, indent=2) + "\n")
    print("Review altered.wav against the approved script. Label the voice as synthetic.")
    return 2 if result.get("within_300s") is False else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ImportError, metadata.PackageNotFoundError) as exc:
        print(f"Nano dependency missing or incompatible ({exc.name or type(exc).__name__}). See voice_nano.md.", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        print(f"Nano stopped ({type(exc).__name__}). Check consent, the pinned files and the audio.", file=sys.stderr)
        sys.exit(1)
