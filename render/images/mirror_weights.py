#!/usr/bin/env python3
"""The mirror step of the remote build: every weight set's files, from their publishers into the engine's weights store.

    python3 mirror_weights.py --manifests <folder of *.json> --dest gs://<bucket>/<container> [--only <set> ...]
    python3 mirror_weights.py --manifests <folder> --dest <folder>            (a folder store: tests, a self-hosted box)
    python3 mirror_weights.py --manifests <folder> --dest ... --check          (report only: fetches nothing)

For each manifest (``images/weights/<name>.json``, the form in ``weightsets.py``) and each of its files: skip it when
the store already holds ``weights/sha256/<sha256>`` at the manifest's size; else fetch it from the publisher's address
to this machine's disk, check its size and sha256 against the manifest, upload it under that name and delete the local
copy. A file whose size or hash is not the manifest's is never uploaded, and the run exits 1. The last line printed is
one JSON report: ``{"mirror": "pass"|"fail", "sets": {name: {"files", "held", "fetched", "bytes_fetched", "faults"}}}``.

Where the bake calls it: on the build machine, which has open egress and the build's own storage identity, after the
ML step of the GPU image build (``live/build_gce_image.sh``, after ``remote_step ml``), with ``images/weights`` and
this file and ``weightsets.py`` uploaded beside it. It is never run on a developer's computer: the sets are many
gigabytes. Worker machines never run it either; they read the store through signed links (``worker/weights.py``).

Only the standard library and, for a ``gs://`` store, the machine's ``gcloud storage`` command.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
for _beside in (HERE, HERE.parent):   # weightsets.py: beside this file on the builder, one folder up in the repository
    if (_beside / "weightsets.py").is_file():
        sys.path.insert(0, str(_beside))
        break
import weightsets  # noqa: E402

CHUNK = 4 * 2**20
TRIES, TIMEOUT_S = 4, 120.0
AGENT = "render-box-mirror/1"


class FolderStore:
    """A store that is a folder: ``<root>/weights/sha256/<sha256>``."""

    def __init__(self, root: str) -> None:
        self.root = Path(root)

    def held(self, name: str) -> int | None:
        path = self.root / name
        return path.stat().st_size if path.is_file() else None

    def put(self, name: str, source: Path) -> None:
        target = self.root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        partial = target.with_name(target.name + ".part")
        shutil.copyfile(source, partial)
        partial.replace(target)


class GcsStore:
    """The engine's bucket through ``gcloud storage`` with the machine's own identity: ``gs://<bucket>/<container>``
    is where the engine's keyed store keeps its names, so the object is ``<container>/weights/sha256/<sha256>``."""

    def __init__(self, dest: str, run=subprocess.run) -> None:
        self.dest, self.run = dest.rstrip("/"), run

    def held(self, name: str) -> int | None:
        done = self.run(["gcloud", "storage", "ls", "--json", f"{self.dest}/{name}"], capture_output=True, text=True)
        if done.returncode != 0:
            return None
        try:
            rows = json.loads(done.stdout or "[]")
            return int((rows[0].get("metadata") or rows[0]).get("size"))
        except (ValueError, IndexError, TypeError, AttributeError):
            return None

    def put(self, name: str, source: Path) -> None:
        done = self.run(["gcloud", "storage", "cp", "--no-clobber", str(source), f"{self.dest}/{name}"],
                        capture_output=True, text=True)
        if done.returncode != 0:
            raise OSError(f"gcloud storage cp failed: {(done.stderr or '')[-300:]}")


def store_of(dest: str):
    return GcsStore(dest) if dest.startswith("gs://") else FolderStore(dest)


def fetch(url: str, target: Path) -> tuple[int, str]:
    """The publisher's file to ``target``, streamed; its size and sha256."""
    last: BaseException | None = None
    for attempt in range(TRIES):
        digest, size = hashlib.sha256(), 0
        try:
            request = urllib.request.Request(url, headers={"User-Agent": AGENT})
            with urllib.request.urlopen(request, timeout=TIMEOUT_S) as response, open(target, "wb") as out:
                for block in iter(lambda: response.read(CHUNK), b""):
                    out.write(block)
                    digest.update(block)
                    size += len(block)
            return size, digest.hexdigest()
        except (urllib.error.URLError, OSError, TimeoutError) as error:
            last = error
            time.sleep(min(5 * 2 ** attempt, 60))
    raise OSError(f"could not fetch {url[:200]}: {type(last).__name__}: {str(last)[:200]}")


def mirror(sets: dict, store, *, check: bool = False, fetch=fetch, scratch: Path | None = None) -> dict:
    """Mirror ``sets`` (``{name: manifest}``) into ``store``; the report. ``check`` fetches nothing."""
    report: dict = {}
    for name in sorted(sets):
        row = {"files": len(sets[name]["files"]), "held": 0, "fetched": 0, "bytes_fetched": 0, "faults": []}
        report[name] = row
        for item in sets[name]["files"]:
            blob = weightsets.blob(item["sha256"])
            if store.held(blob) == item["bytes"]:
                row["held"] += 1
                continue
            if check:
                row["faults"].append(f"{item['path']}: not mirrored")
                continue
            with tempfile.TemporaryDirectory(dir=scratch) as folder:
                local = Path(folder) / "file"
                try:
                    size, sha = fetch(item["url"], local)
                    if size != item["bytes"] or sha != item["sha256"]:
                        row["faults"].append(f"{item['path']}: the publisher's file is {size} bytes, sha256 {sha}; "
                                             f"the manifest says {item['bytes']} bytes, {item['sha256']}")
                        continue
                    store.put(blob, local)
                except OSError as error:
                    row["faults"].append(f"{item['path']}: {str(error)[:300]}")
                    continue
            row["fetched"] += 1
            row["bytes_fetched"] += item["bytes"]
    return report


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--manifests", default=str(weightsets.MANIFESTS))
    parser.add_argument("--dest", required=True)
    parser.add_argument("--only", action="append", default=[])
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--scratch", default=None)
    args = parser.parse_args(argv)
    faults = weightsets.folder_faults(Path(args.manifests))
    if faults:
        for fault in faults:
            print(f"mirror: {fault}", file=sys.stderr)
        print(json.dumps({"mirror": "fail", "manifest_faults": len(faults)}))
        return 1
    sets = weightsets.load(Path(args.manifests))
    unknown = sorted(set(args.only) - set(sets))
    if unknown:
        print(json.dumps({"mirror": "fail", "unknown_sets": unknown}))
        return 1
    if args.only:
        sets = {name: sets[name] for name in args.only}
    report = mirror(sets, store_of(args.dest), check=args.check, scratch=Path(args.scratch) if args.scratch else None)
    failed = any(row["faults"] for row in report.values())
    for name, row in report.items():
        for fault in row["faults"]:
            print(f"mirror: {name}: {fault}", file=sys.stderr)
    print(json.dumps({"mirror": "fail" if failed else "pass", "check": args.check, "sets": report}))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
