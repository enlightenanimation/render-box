"""Prepare a cleared PCM instrument for music.render and compose.py. Local files only. See sample_bank.md."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import tempfile
import wave

MAX_BYTES = 2_000_000_000


def mapping(doc):
    if not isinstance(doc, dict) or set(doc) != {"label", "credit", "rights_cleared", "mode", "samples"}:
        raise ValueError("Provide label, credit, rights_cleared, mode and samples.")
    if doc["rights_cleared"] is not True or doc["mode"] not in ("one_shot", "no_loop"):
        raise ValueError("Confirm rights and select one_shot or no_loop.")
    for name in ("label", "credit"):
        text = doc[name]
        if not isinstance(text, str) or not text.strip() or not text.isprintable() or len(text) > 2048:
            raise ValueError(f"Provide a printable {name}.")
    if not isinstance(doc["samples"], list) or not 1 <= len(doc["samples"]) <= 128 * 127:
        raise ValueError("Provide a nonempty list of note layers.")
    groups = {}
    for s in doc["samples"]:
        if (not isinstance(s, dict) or not {"file", "key", "sha256"} <= s.keys()
                or set(s) - {"file", "key", "lokey", "hikey", "lovel", "hivel", "sha256"}):
            raise ValueError("Check the sample fields.")
        name = s["file"]
        if (not isinstance(name, str) or not name.lower().endswith(".wav") or "\\" in name or ":" in name
                or not name.isprintable() or any(p in ("", ".", "..") for p in name.split("/"))):
            raise ValueError("Use WAV paths below the manifest directory.")
        if not isinstance(s["sha256"], str) or not re.fullmatch("[0-9a-f]{64}", s["sha256"]):
            raise ValueError("Each recording needs its lowercase SHA-256.")
        k = s["key"]
        lo, hi = s.get("lokey", k), s.get("hikey", k)
        a, b = s.get("lovel", 1), s.get("hivel", 127)
        if any(type(x) is not int for x in (lo, k, hi, a, b)) or not (0 <= lo <= k <= hi <= 127 and 1 <= a <= b <= 127):
            raise ValueError("Check integer pitch centers, key ranges and velocities.")
        groups.setdefault((lo, k, hi), []).append((a, b, name, s["sha256"]))
    previous = -1
    layers = []
    for (lo, k, hi), samples in sorted(groups.items()):
        if lo <= previous:
            raise ValueError("Overlapping ranges. All velocities of a pitch need the same key range.")
        previous, velocity = hi, 1
        for a, b, name, checksum in sorted(samples):
            if a != velocity:
                raise ValueError(f"Velocity gap or overlap at key {k}.")
            layers.append((name, dict(key=k, lokey=lo, hikey=hi, lovel=a, hivel=b, sha256=checksum)))
            velocity = b + 1
        if velocity != 128:
            raise ValueError(f"Missing high velocities at key {k}.")
    return layers


def copy_pcm(root, name, dest, checksum, budget):
    # Walk each component relative to an open directory. Neither a symlink nor a pipe is an input.
    directory = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    try:
        *dirs, leaf = name.split("/")
        for part in dirs:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory)
            os.close(directory)
            directory = child
        fd = os.open(leaf, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
    finally:
        os.close(directory)
    digest = hashlib.sha256()
    with os.fdopen(fd, "rb") as src:
        info = os.fstat(src.fileno())
        if not stat.S_ISREG(info.st_mode) or not 44 < info.st_size <= budget:
            raise ValueError("Check the WAV file type, size and total bank bytes.")
        with dest.open("xb") as out:
            total = 0
            while block := src.read(256 * 1024):
                total += len(block)
                if total > budget:
                    raise ValueError("Bank exceeds the byte limit.")
                digest.update(block)
                out.write(block)
    if digest.hexdigest() != checksum:
        raise ValueError("Sample SHA-256 mismatch.")
    with wave.open(str(dest), "rb") as audio:
        frames, rate, channels = audio.getnframes(), audio.getframerate(), audio.getnchannels()
        width = audio.getsampwidth()
        if (audio.getcomptype() != "NONE" or channels not in (1, 2) or width not in (2, 3, 4)
                or frames < 1 or not 8000 <= rate <= 192000):
            raise ValueError("Expected mono or stereo PCM WAV, 16/24/32 bits, 8 to 192 kHz.")
        audio.setpos(frames - 1)
        if len(audio.readframes(1)) != channels * width:
            raise ValueError("Truncated PCM data.")
    return dict(bytes=total, rate=rate, channels=channels, bits=width * 8, frames=frames)


def build(manifest: Path, output: Path) -> dict:
    """Build in a fresh directory. Preserve PCM bytes and publish only after all checks pass."""
    if output.exists() or output.is_symlink():
        raise FileExistsError("Choose an unused output directory.")
    if manifest.is_symlink() or not manifest.is_file() or manifest.stat().st_size > 8_000_000:
        raise ValueError("Provide a regular JSON manifest up to 8 MB.")
    doc = json.loads(manifest.read_bytes())
    layers = mapping(doc)
    sfz = ["<control> default_path=slices/", "<global> loop_mode=" + doc["mode"]]
    report = {"label": doc["label"], "credit": doc["credit"], "mode": doc["mode"], "slices": [], "layers": []}
    total = 0
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        bank = Path(tmp) / "bank"
        (bank / "slices").mkdir(parents=True)
        for i, (name, layer) in enumerate(layers):
            file = f"{i:03d}.wav"
            layer["file"] = "slices/" + file
            layer.update(copy_pcm(manifest.parent, name, bank / layer["file"], layer["sha256"], MAX_BYTES - total))
            total += layer["bytes"]
            sfz.append(f"<region> sample={file} lokey={layer['lokey']} hikey={layer['hikey']} "
                       f"pitch_keycenter={layer['key']} lovel={layer['lovel']} hivel={layer['hivel']}")
            if layer["lovel"] == 1:
                report["slices"].append({"key": layer["key"]})
            report["layers"].append(layer)
        data = ("\n".join(sfz) + "\n").encode("ascii")
        if total + len(data) > MAX_BYTES:
            raise ValueError("Samples plus SFZ exceed the bank byte limit.")
        report.update(playback_bytes=total + len(data), sfz_sha256=hashlib.sha256(data).hexdigest())
        (bank / "instrument.sfz").write_bytes(data)
        (bank / "slices.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        bank.rename(output)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        result = build(args.manifest, args.output)
    except (OSError, ValueError, EOFError, wave.Error) as exc:
        parser.error(str(exc) or "Unreadable WAV or manifest.")
    print(f"{len(result['layers'])} samples, {len(result['slices'])} pitch centers, {result['playback_bytes']} bytes")
