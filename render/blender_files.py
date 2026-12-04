"""Render Box's Blender files: fetched from their own repository, checked, and put where the engine expects them.

Our files that run inside Blender use Blender's Python API (``bpy``), so they are GPL-3.0-or-later. They are not in
this repository: they live in https://github.com/enlightenanimation/render-box-blender, under that licence, and this
file assembles them. ``blender_files.json`` (written by the export, beside this file) names that repository, the exact
commit and every file with its SHA-256. The engine's half of them (``render/...``) goes beside the engine's own files;
the examples' and skills' half goes into a checkout's ``examples/`` and ``skills/``. A file whose bytes are not the
pinned ones is refused and nothing of it is written.

    python3 render/blender_files.py engine      # the engine's Blender scripts (render setup --only blender runs this)
    python3 render/blender_files.py examples    # the example films' scene scripts and the skills' Blender scripts
    python3 render/blender_files.py all [--from <a checkout of render-box-blender>]

Run the last two from the checkout's top. ``--from`` (or ``RENDER_BLENDER_FILES_FROM``) copies from a checkout of
render-box-blender instead of downloading; every file is still checked against the pin.

Without the engine's half the engine still starts: ``blender.preview`` and ``blender.render`` are listed unavailable
with ``render setup --only blender``, and every other op runs. A tree with no ``blender_files.json`` (the source this
repository is exported from) holds the Blender files itself, and there is nothing to fetch.

Standard library only, so the image build, ``render setup`` and a bare checkout run it with any Python 3.9 or later.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path
from typing import Any, Callable, Mapping

#: The engine folder: ``render/`` in a checkout, ``/opt/render/render`` in the image, the installed package otherwise.
ENGINE = Path(__file__).resolve().parent
PIN = ENGINE / "blender_files.json"
LICENCE = "GPL-3.0-or-later"
#: The engine's own Blender files, relative to the engine folder: what the Blender ops need.
ENGINE_NEEDS = ("worker/blender_scene.py", "worker/session_blender.py")
#: A downloaded archive larger than this is refused before it is read (the repository is well under a megabyte).
MAX_ARCHIVE_BYTES = 64 << 20
FETCH_TIMEOUT_S = 60


class Refused(Exception):
    """A fetch that did not finish: network, a file missing from the archive, or bytes that are not the pinned ones."""


def load_pin(path: Path = PIN) -> dict[str, Any] | None:
    """The pin, or None where this tree holds the Blender files itself."""
    if not path.is_file():
        return None
    pin = json.loads(path.read_text(encoding="utf-8"))
    files = pin.get("files")
    commit = pin.get("commit")
    if (not isinstance(pin.get("repository"), str) or not (commit is None or (isinstance(commit, str) and len(commit) == 40))
            or not isinstance(files, dict) or not files):
        raise Refused(f"{path} is not a pin: it needs repository, a 40-character commit (or null) and files")
    for rel, sha in files.items():
        parts = Path(rel).parts
        if (not isinstance(sha, str) or len(sha) != 64 or Path(rel).is_absolute() or ".." in parts
                or parts[0] not in ("render", "examples", "skills")):
            raise Refused(f"{path} names {rel!r}, which is not a file under render/, examples/ or skills/")
    return pin


def part_files(pin: Mapping[str, Any], part: str) -> dict[str, tuple[str, str]]:
    """``{path in render-box-blender: (path where it goes, relative to its root, sha256)}`` for ``engine`` (root: the
    engine folder) or ``examples`` (root: the checkout's top)."""
    out = {}
    for rel, sha in pin["files"].items():
        engine_side = rel.startswith("render/")
        if part == "all" or (part == "engine") == engine_side:
            out[rel] = (rel[len("render/"):] if engine_side else rel, sha)
    return out


def _sha256(path: Path) -> str | None:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def absent(engine: Path = ENGINE, pin: Mapping[str, Any] | None = None) -> list[str]:
    """The engine's Blender files that are missing or not the pinned bytes (relative to the engine folder): empty when
    the Blender ops can run. Without a pin only presence is checked."""
    pin = load_pin(engine / PIN.name) if pin is None else pin
    if pin is None:
        return [rel for rel in ENGINE_NEEDS if not (engine / rel).is_file()]
    return sorted(dest for dest, sha in part_files(pin, "engine").values() if _sha256(engine / dest) != sha)


def where_from(pin: Mapping[str, Any]) -> str:
    at = pin["commit"][:12] if pin.get("commit") else "an unpublished commit"
    return f"github.com/{pin['repository']} at {at} ({pin.get('licence', LICENCE)})"


def _archive(pin: Mapping[str, Any]) -> tarfile.TarFile:
    if not pin.get("commit"):
        raise Refused("this engine names no published commit of render-box-blender yet: assemble from a checkout of "
                      "it with --from")
    url = f"https://codeload.github.com/{pin['repository']}/tar.gz/{pin['commit']}"
    request = urllib.request.Request(url, headers={"User-Agent": "render-box-setup"})
    try:
        with urllib.request.urlopen(request, timeout=FETCH_TIMEOUT_S) as answer:
            data = answer.read(MAX_ARCHIVE_BYTES + 1)
    except OSError as error:
        raise Refused(f"{url} did not download: {error}") from None
    if len(data) > MAX_ARCHIVE_BYTES:
        raise Refused(f"{url} is larger than {MAX_ARCHIVE_BYTES >> 20} MB")
    return tarfile.open(fileobj=io.BytesIO(data), mode="r:gz")


def _read_all(pin: Mapping[str, Any], wanted: Mapping[str, tuple[str, str]], source: Path | None) -> dict[str, bytes]:
    """Every wanted file's bytes, each checked against its pin, from ``source`` (a checkout of the repository) or the
    pinned commit's archive."""
    got: dict[str, bytes] = {}
    if source is not None:
        for rel in wanted:
            path = source / rel
            if path.is_file():
                got[rel] = path.read_bytes()
    else:
        with _archive(pin) as archive:
            for member in archive.getmembers():
                rel = member.name.split("/", 1)[1] if "/" in member.name else ""
                if rel in wanted and member.isfile():
                    stream = archive.extractfile(member)
                    got[rel] = stream.read() if stream else b""
    for rel, (_, sha) in wanted.items():
        if rel not in got:
            raise Refused(f"{rel} is not in {source or where_from(pin)}")
        if hashlib.sha256(got[rel]).hexdigest() != sha:
            raise Refused(f"{rel} from {source or where_from(pin)} is not the pinned bytes (sha256 {sha[:12]}...)")
    return got


def assemble(part: str, root: Path, source: Path | None = None, pin: Mapping[str, Any] | None = None,
             say: Callable[[str], None] = print) -> list[str]:
    """Put ``part``'s files (``engine``, ``examples`` or ``all``) in place under ``root`` (``all``: the checkout's top,
    with the engine at ``root/render``). Fetches only what is missing or changed; every byte is checked before any file
    is written. Returns the paths written."""
    pin = load_pin() if pin is None else pin
    if pin is None:
        say("blender files: this tree holds the Blender files itself (no blender_files.json): nothing to fetch")
        return []
    if source is None and os.environ.get("RENDER_BLENDER_FILES_FROM"):   # a checkout CI (or a person) already has
        source = Path(os.environ["RENDER_BLENDER_FILES_FROM"])
    wanted = part_files(pin, part)
    places = {rel: (root / "render" / dest if part == "all" and rel.startswith("render/") else root / dest)
              for rel, (dest, _) in wanted.items()}
    todo = {rel: wanted[rel] for rel in wanted if _sha256(places[rel]) != wanted[rel][1]}
    if not todo:
        say(f"blender files: all {len(wanted)} {part} files are in place ({where_from(pin)})")
        return []
    say(f"blender files: fetching {len(todo)} {part} files, licensed {pin.get('licence', LICENCE)}, from "
        f"{source if source else where_from(pin)}")
    got = _read_all(pin, todo, source)
    written = []
    for rel, data in got.items():
        place = places[rel]
        place.parent.mkdir(parents=True, exist_ok=True)
        fd, temp = tempfile.mkstemp(prefix=f".{place.name}.", dir=place.parent)
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
        os.replace(temp, place)
        written.append(str(place))
    say(f"blender files: {len(written)} files in place under {root}")
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="blender_files.py", description=__doc__.split("\n\n")[0])
    parser.add_argument("part", choices=("engine", "examples", "all"),
                        help="engine: beside the engine's own files; examples: a checkout's examples/ and skills/")
    parser.add_argument("--root", type=Path, help="where they go: the engine folder (engine; default this file's "
                                                  "own) or the checkout's top (examples, all; default the current folder)")
    parser.add_argument("--from", dest="source", type=Path, help="a checkout of render-box-blender to copy from, "
                                                                 "instead of downloading the pinned commit")
    args = parser.parse_args(argv)
    root = args.root or (ENGINE if args.part == "engine" else Path.cwd())
    try:
        assemble(args.part, root.resolve(), args.source)
    except (Refused, OSError) as error:
        print(f"blender files: not assembled: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
