"""Prepare, but never submit, an approved CPU portrait matte for sandbox.run."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

IDENTITY = Path(__file__).resolve().parents[1] / "render-box-identity"
sys.path.insert(0, str(IDENTITY))
import portrait_matte as matte  # noqa: E402
from identity_common import check_consent, consent_template  # noqa: E402

# The CPU ML environment contains Pillow, NumPy and ONNX Runtime. Use only the supplied,
# hash-bound helper in the input folder. Never interpolate caller text into this entry.
ENTRY = """#!/bin/bash
set -euo pipefail
exec /opt/tools/ml/bin/python -I -B - <<'MATTE'
import hashlib, json, shutil, tempfile
from pathlib import Path
spec = json.loads(Path("approved.json").read_bytes())
code = Path("portrait_matte.py").read_bytes()
if hashlib.sha256(code).hexdigest() != spec["code"]:
    raise ValueError("Unexpected helper")
module = {"__name__": "portrait_matte"}
exec(compile(code, "portrait_matte.py", "exec"), module)
with tempfile.TemporaryDirectory(dir=".") as temp:
    frames = Path(temp)
    for i in range(1, len(spec["frames"]) + 1):
        key = f"frame_{i:06d}"
        ext = spec["formats"][key]
        if ext not in (".png", ".jpg", ".jpeg"):
            raise ValueError("Unsupported frame type")
        name = key + ext
        shutil.copyfile(name, frames / name)
    module["process"](frames, spec["frames"], Path("model.onnx"), Path("out/portrait"), spec["measure"])
MATTE
"""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def prepare(source, project, model, consent, destination, measure=False):
    files = matte.inputs(source)
    if len(files) > 24:
        raise ValueError("Use at most 24 approved frames per package.")
    scope = dict(matte.scope(measure), target="sandbox.run", processor=digest((IDENTITY / "portrait_matte.py").read_bytes()),
                 entry=digest(ENTRY.encode()))
    if consent is None:
        return consent_template(files, matte.ROLES, project, scope=scope)
    hashes = check_consent(consent, files, matte.ROLES, project, scope=scope)
    if (not model or model.is_symlink() or not model.is_file() or model.stat().st_size != matte.MODEL_BYTES):
        raise ValueError("Supply the exact local MODNet checkpoint.")
    if not destination or os.path.lexists(destination) or (
            source.is_dir() and destination.resolve().is_relative_to(source.resolve())):
        raise ValueError("Use a fresh directory outside the approved frames.")
    destination.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as tmp:
        folder = Path(tmp) / "bundle"
        folder.mkdir(mode=0o700)
        inputs = folder / "inputs"
        inputs.mkdir(mode=0o700)
        records = []

        def put(name, raw, expected=None):
            actual = digest(raw)
            if expected is not None and actual != expected:
                raise ValueError("An input differs from its approved digest.")
            (inputs / name).write_bytes(raw)
            records.append({"name": name, "sha256": actual, "bytes": len(raw)})

        put("model.onnx", model.read_bytes(), matte.MODEL_SHA256)
        put("portrait_matte.py", (IDENTITY / "portrait_matte.py").read_bytes(), scope["processor"])
        put("run.sh", ENTRY.encode(), scope["entry"])
        put("approved.json", json.dumps(dict(frames=hashes, code=scope["processor"], measure=measure,
                                             formats={k: v.suffix.lower() for k, v in files.items()}),
                                        sort_keys=True).encode())
        for role, path in files.items():
            put(role + path.suffix.lower(), path.read_bytes(), hashes[role])
        plan = dict(op="sandbox.run", compute="cpu", wallS=300, save=False,
                    params=dict(runtime="bash", entry="run.sh", outputs="tree"),
                    inputs=[dict(name=r["name"], source=dict(kind="fs", path="inputs/" + r["name"])) for r in records])
        (folder / "plan.json").write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
        (folder / "checksums.json").write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
        if os.path.lexists(destination):
            raise FileExistsError("Destination changed during packaging.")
        folder.rename(destination)
    return {"prepared": len(records), "frames": len(files), "submitted": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", required=True)
    p.add_argument("--input", required=True, type=Path)
    p.add_argument("--model", type=Path)
    p.add_argument("--consent", type=Path)
    p.add_argument("--out", type=Path)
    p.add_argument("--measure", action="store_true")
    args = p.parse_args()
    if bool(args.consent) != bool(args.out):
        p.error("Supply both --consent and --out to prepare the inputs.")
    result = prepare(args.input, args.project, args.model, args.consent, args.out, args.measure)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        sys.exit(f"Package refused. {exc}")
