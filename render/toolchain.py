"""``render setup``: find the tools the engine's ops run on this host, fetch the missing ones from their official
sources after asking, and write the host's record, the one ``IMAGE.json`` every part of the engine reads.

The render image's recipe writes ``/opt/render/IMAGE.json`` for the image. A host without Docker (Linux, macOS,
Windows) gets the same document from here, at ``<RENDER_DATA>/IMAGE.json``, with one more field, ``tools``: per tool
``{path, paths: {record key: path}, version, origin: found|fetched|missing, ops}``. The record keys are
``protocol.IMAGE_TOOLS``'s names (``ffmpeg``, ``python.gfx``, ``blender``...), which the command builders read through
``protocol.image_carries`` (``call_inputs.tool``) and ``tool_run`` reads beside its op. ``render serve``, its host
block (``/health``, ``GET /render/ops``) and ``unavailable`` (which ops this host cannot run, and the one command that
fixes each) read the same record: one owner, no second list.

``TOOLS`` is the table: each tool's ops, pinned version (the image's pins; other versions are untested), how it is
found (the person's ``PATH``, then the usual install folders of each OS) and, where an official build exists for this
OS and architecture, how it is fetched: into the per-user tools cache (``tools_dir``), checked against the sha256 its
publisher lists where one is published, unpacked in a ``.part-`` folder and renamed into place, so a failed fetch
leaves nothing behind. GitHub-hosted tools are fetched from their pinned ``releases/download`` links with the sha256
GitHub lists, one download per tool and no GitHub API call, so no rate limit and no token. FFmpeg on macOS has no LGPL
build: setup fetches a pinned GPL-3.0 build only on the person's yes (``--yes`` is that yes) and says it is GPL. A tool
with no build to fetch here (whisper.cpp, Graphviz, librsvg, and libvips off Windows) is never fetched: its row names the
person's own package-manager line. Setup never runs a package manager or ``sudo``.

``render setup [--yes] [--json] [--only TOOL ...]``: resolve, print the table, ask once per missing fetchable tool
(``--yes`` answers yes to all; with no terminal, or with ``--json`` and no ``--yes``, nothing is fetched), fetch, resolve
again, write the record and ``setup.json`` (the declined tools, never asked again unless named in ``--only``), print the
table again. ``--json`` prints one JSON object and nothing else on stdout; questions go to stderr. Exit 0 when every
tool asked for is present or has no fetch on this OS (those are listed, never a failure), 1 when a tool that can be
fetched here is still missing, 2 for a bad command line, 3 when a fetch failed.

Public API: ``TOOLS``, ``Tool``, ``Found``; ``tools_dir(env)``, ``config_file(env)``, ``data_dir(env)``;
``resolve(cache)``; ``write_record(path, results)``; ``unavailable(table, report, shm_mib)``; ``host_tools(report)``;
``main(argv=None, env=None, out=sys.stdout, err=sys.stderr)``.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Mapping, TextIO

from . import blender_files, ops, processes
from .protocol import ML_SET_ABSENT, image_carries

WINDOWS = processes.WINDOWS
MACOS = sys.platform == "darwin"
OS = "windows" if WINDOWS else "macos" if MACOS else "linux"
ARCH = "arm64" if platform.machine().lower() in ("arm64", "aarch64") else "x64"
EXE = ".exe" if WINDOWS else ""
#: The record's schema word for a native host (the image's record names its own image).
NATIVE = "native"
USER_AGENT = "render-setup"
TIMEOUT_S = 60
PROBE_TIMEOUT_S = 30
#: A download is tried this many times, waiting ``RETRY_WAIT_S * attempt`` between tries, when the source did not answer
#: in a way that passes (a timeout, a dropped connection, HTTP 403/408/425/429/5xx from a mirror's front). The release
#: runs of one commit saw download.blender.org answer 403 and a GitHub release asset time out in one job each while the
#: same links answered in the sibling job minutes later. A refusal that does not pass (404, any other 4xx) and a sha256
#: that does not match are never tried again.
FETCH_TRIES = 4
RETRY_WAIT_S = 5.0
_PASSING_HTTP = frozenset({403, 408, 425, 429, 500, 502, 503, 504})

# -- folders -------------------------------------------------------------------------------------------------------


def _home() -> Path:
    return Path.home()


def tools_dir(env: Mapping[str, str]) -> Path:
    """The per-user cache fetched tools go in: ``RENDER_TOOLS_DIR``, else the OS's cache folder."""
    if env.get("RENDER_TOOLS_DIR"):
        return Path(env["RENDER_TOOLS_DIR"])
    if WINDOWS:
        return Path(env.get("LOCALAPPDATA") or _home() / "AppData" / "Local") / "render" / "Cache" / "tools"
    if MACOS:
        return _home() / "Library" / "Caches" / "render" / "tools"
    return Path(env.get("XDG_CACHE_HOME") or _home() / ".cache") / "render" / "tools"


def config_file(env: Mapping[str, str]) -> Path:
    """``setup.json``: the person's remembered answers (the tools they declined), never a key."""
    if WINDOWS:
        return Path(env.get("APPDATA") or _home() / "AppData" / "Roaming") / "render" / "setup.json"
    if MACOS:
        return _home() / "Library" / "Application Support" / "render" / "setup.json"
    return Path(env.get("XDG_CONFIG_HOME") or _home() / ".config") / "render" / "setup.json"


def data_dir(env: Mapping[str, str]) -> Path:
    """The engine's data folder: ``RENDER_DATA``; else ``/data`` where it is a writable folder (the image's volume);
    else the OS's per-user data folder. A relative ``RENDER_DATA`` is made absolute here, once, against the folder the
    engine starts in: the step runner and the workers it is handed to start in each machine's own folder, where the
    relative path named nothing and every call failed ``WORKER_LOST``."""
    if env.get("RENDER_DATA"):
        return Path(env["RENDER_DATA"]).absolute()
    if os.path.isdir("/data") and os.access("/data", os.W_OK):
        return Path("/data")
    if WINDOWS:
        return Path(env.get("LOCALAPPDATA") or _home() / "AppData" / "Local") / "render" / "data"
    if MACOS:
        return _home() / "Library" / "Application Support" / "render" / "data"
    return Path(env.get("XDG_DATA_HOME") or _home() / ".local" / "share") / "render" / "data"


# -- finding -------------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Found:
    """A tool on this host: its version and the path of each record key it provides."""

    version: str
    paths: Mapping[str, str]


def _usable(path: str | Path) -> bool:
    return os.path.isfile(path) and os.access(path, os.X_OK)


def _expand(pattern: str) -> list[str]:
    """``pattern``'s matches, newest name last, after ``~`` and ``%VAR%``/``$VAR``."""
    return sorted(glob.glob(os.path.expandvars(os.path.expanduser(pattern)), recursive=True))


def _which(names: tuple[str, ...], places: tuple[str, ...] = ()) -> str | None:
    """The first of ``names`` on ``PATH``, else the newest match of each of ``places`` (globs) that runs."""
    for name in names:
        found = shutil.which(name)
        if found:
            return found
    for place in places:
        for match in reversed(_expand(place)):
            if _usable(match):
                return match
    return None


def _cached(cache: Path, pattern: str) -> str | None:
    """The newest match of ``pattern`` under the tools cache."""
    matches = _expand(str(cache / pattern))
    return matches[-1] if matches else None


def _output(argv: list[str]) -> str:
    try:
        done = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=PROBE_TIMEOUT_S,
                              errors="replace")
    except (OSError, subprocess.SubprocessError):
        return ""
    return (done.stdout or "") + (done.stderr or "")


def _version(argv: list[str], pattern: str) -> str | None:
    found = re.search(pattern, _output(argv))
    return found.group(1) if found else None


def _package_version(package_json: str | Path) -> str | None:
    try:
        return str(json.loads(Path(package_json).read_text())["version"])
    except (OSError, ValueError, KeyError):
        return None


def _venv_python(folder: str | Path) -> Path:
    return Path(folder) / ("Scripts" if WINDOWS else "bin") / f"python{EXE}"


# -- fetching ------------------------------------------------------------------------------------------------------

class FetchFailed(Exception):
    """A fetch that did not finish: network, checksum, unpack or install. Nothing half-installed stays in place."""


@dataclass(frozen=True)
class Fetch:
    """How a missing tool is fetched on this host: from ``source`` (shown in the question), about ``size`` MB, as
    version ``version`` (its folder under the cache), by ``install(part)``, which fills a fresh folder."""

    source: str
    size: int
    version: str
    install: Callable[[Path], None]
    #: Tools that must be present before this one can be fetched (npm packages need Node).
    after: tuple[str, ...] = ()
    #: This build's licence when it differs from the tool row's (FFmpeg on macOS is a GPL build): said in the question,
    #: the table, the JSON row and the line that reports the fetch.
    licence: str | None = None


def _passes(error: OSError) -> bool:
    """Whether a failed read is worth another try: an HTTP answer in ``_PASSING_HTTP``, or no HTTP answer at all."""
    if isinstance(error, urllib.error.HTTPError):
        return error.code in _PASSING_HTTP
    return True


def _tries(url: str, read: Callable[[], Any], word: str) -> Any:
    """``read()``, tried up to ``FETCH_TRIES`` times while it fails in a way that passes; the last error is the one said."""
    for attempt in range(1, FETCH_TRIES + 1):
        try:
            return read()
        except OSError as error:
            if attempt == FETCH_TRIES or not _passes(error):
                said = getattr(error, "reason", None) or type(error).__name__
                tried = f", {attempt} tries" if attempt > 1 else ""
                raise FetchFailed(f"{url} did not {word} ({said}{tried})") from None
            time.sleep(RETRY_WAIT_S * attempt)
    raise AssertionError("unreachable")


def _get(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})

    def read() -> bytes:
        with urllib.request.urlopen(request, timeout=TIMEOUT_S) as answer:  # noqa: S310 - official sources only
            return answer.read()

    return _tries(url, read, "answer")


def _download(url: str, target: Path, sha256: str | None) -> None:
    """``url`` to ``target``, its sha256 checked when the publisher lists one. Each try starts the file and the digest
    afresh, so a download cut halfway is never checked or kept as if whole."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})

    def read() -> str:
        digest = hashlib.sha256()
        with urllib.request.urlopen(request, timeout=TIMEOUT_S) as answer, target.open("wb") as out:  # noqa: S310
            for chunk in iter(lambda: answer.read(1 << 20), b""):
                digest.update(chunk)
                out.write(chunk)
        return digest.hexdigest()

    got = _tries(url, read, "download")
    if sha256 is not None and got != sha256.lower():
        raise FetchFailed(f"{target.name} has sha256 {got}, and its publisher lists {sha256}")


def _listed_sha(sums_url: str, name: str) -> str:
    """``name``'s sha256 from a checksum file of ``<sha256>  <file>`` lines."""
    for line in _get(sums_url).decode(errors="replace").splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[-1].lstrip("*").endswith(name) and re.fullmatch(r"[0-9a-fA-F]{64}", parts[0]):
            return parts[0]
    raise FetchFailed(f"{sums_url} lists no sha256 for {name}")


def _unzip(archive: Path, into: Path) -> None:
    """A zip, keeping each entry's POSIX mode and links (Chrome's and resvg's macOS zips carry executables)."""
    with zipfile.ZipFile(archive) as zipped:
        for info in zipped.infolist():
            target = into / info.filename
            if not target.resolve().is_relative_to(into.resolve()):
                raise FetchFailed(f"{archive.name} names {info.filename}, outside its folder")
            mode = info.external_attr >> 16
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            elif stat.S_ISLNK(mode) and not WINDOWS:
                target.parent.mkdir(parents=True, exist_ok=True)
                os.symlink(zipped.read(info).decode(), target)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                with zipped.open(info) as src, target.open("wb") as out:
                    shutil.copyfileobj(src, out)
                if mode & 0o777:
                    os.chmod(target, mode & 0o777)


def _unpack(archive: Path, into: Path) -> None:
    into.mkdir(parents=True, exist_ok=True)
    name = archive.name
    try:
        if name.endswith(".zip"):
            _unzip(archive, into)
        elif name.endswith(".dmg"):
            mount = Path(tempfile.mkdtemp(prefix="render-dmg-"))
            subprocess.run(["hdiutil", "attach", "-nobrowse", "-readonly", "-mountpoint", str(mount), str(archive)],
                           check=True, capture_output=True)
            try:
                for app in mount.glob("*.app"):
                    shutil.copytree(app, into / app.name, symlinks=True)
            finally:
                subprocess.run(["hdiutil", "detach", str(mount)], check=False, capture_output=True)
        else:
            with tarfile.open(archive) as tar:
                tar.extractall(into, filter="data")
    except (OSError, tarfile.TarError, zipfile.BadZipFile, subprocess.CalledProcessError) as error:
        raise FetchFailed(f"{name} did not unpack: {error}") from None


def _archive(url: str, sha256: str | None, part: Path) -> None:
    """Download ``url`` beside ``part`` and unpack it into ``part``."""
    archive = part.parent / f"{part.name}.{url.rsplit('/', 1)[-1]}"
    try:
        _download(url, archive, sha256)
        _unpack(archive, part)
    finally:
        archive.unlink(missing_ok=True)


def _run(argv: list[str], what: str, env: Mapping[str, str] | None = None) -> None:
    done = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace",
                          env=None if env is None else {**os.environ, **env})
    if done.returncode != 0:
        raise FetchFailed(f"{what} failed (exit {done.returncode}): {(done.stderr or done.stdout)[-600:]}")


def _npm(node: str) -> list[str]:
    """``npm`` as ``node npm-cli.js``, found beside the Node it came with (no shell, no ``.cmd``)."""
    real = Path(node).resolve().parent
    for cli in (real.parent / "lib" / "node_modules" / "npm" / "bin" / "npm-cli.js",
                real / "node_modules" / "npm" / "bin" / "npm-cli.js"):
        if cli.is_file():
            return [node, str(cli)]
    raise FetchFailed(f"no npm beside {node}")


def _npm_install(part: Path, packages: list[str], env: Mapping[str, str] | None = None) -> None:
    node = _found_now("node")
    _run([*_npm(node), "install", "--prefix", str(part), *packages, "--omit=dev", "--no-audit", "--no-fund"],
         f"npm install {' '.join(packages)}", env)


def _venv(part: Path, pins: list[str]) -> None:
    _run([sys.executable, "-m", "venv", str(part)], "python -m venv")
    _run([str(_venv_python(part)), "-m", "pip", "install", "--disable-pip-version-check", "--no-input", *pins],
         f"pip install {' '.join(pins)}")


#: What the fetches that need another tool read: the paths ``main`` resolved last (``_found_now``).
_RESOLVED: dict[str, Found | None] = {}


def _found_now(name: str) -> str:
    found = _RESOLVED.get(name)
    if found is None:
        raise FetchFailed(f"{name} must be present first: run render setup --only {name}")
    return next(iter(found.paths.values()))


# -- the tools -----------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Tool:
    """One row of ``render setup``'s table."""

    name: str
    label: str
    need: str
    licence: str
    ops: tuple[str, ...]
    keys: tuple[str, ...]
    find: Callable[[Path], Found | None]
    fetch: Callable[[], Fetch | None] = lambda: None
    hint: Mapping[str, str] = field(default_factory=dict)
    #: The version must be exactly ``need`` (the engine names one release's own files).
    exact: bool = False
    #: On an image record, the one tool checked at start, with the image's own step that adds it.
    first_use: str | None = None
    #: On an image record, the architectures (its ``arch``: ``amd64``, ``arm64``) whose image carries this tool; empty
    #: for every architecture. On another, its ops are unavailable, for ``image_absent``'s reason.
    image_arches: tuple[str, ...] = ()
    image_absent: str | None = None


def _find_python(_cache: Path) -> Found:
    return Found(platform.python_version(), {"python": sys.executable})


FFMPEG_PLACES = {"macos": ("/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg", "/opt/local/bin/ffmpeg"),
                 "windows": (r"%LOCALAPPDATA%\Microsoft\WinGet\Links\ffmpeg.exe", r"C:\ProgramData\chocolatey\bin\ffmpeg.exe",
                             r"%USERPROFILE%\scoop\shims\ffmpeg.exe"),
                 "linux": ()}


def _find_ffmpeg(cache: Path) -> Found | None:
    path = _cached(cache, f"ffmpeg/*/*/bin/ffmpeg{EXE}") or _which(("ffmpeg",), FFMPEG_PLACES[OS])
    if path is None:
        return None
    probe = str(Path(path).with_name(f"ffprobe{EXE}"))
    version = _version([path, "-hide_banner", "-version"], r"ffmpeg version (\S+)")
    if version is None or not _usable(probe):
        return None
    return Found(version, {"ffmpeg": path, "ffprobe": probe, "ffmpeg.lgpl": path})


#: FFmpeg for macOS. FFmpeg publishes no binaries and no LGPL build exists for macOS, so setup fetches Martin Riedl's
#: static, signed GPL-3.0 build (``--enable-gpl --enable-version3``) of release 9.1, only on the person's yes (``--yes``
#: is that yes), as it does Blender. Each (folder, ffmpeg.zip sha256, ffprobe.zip sha256) is the one its
#: ``<file>.zip.sha256`` lists.
FFMPEG_MACOS_VERSION = "9.1"
FFMPEG_MACOS = {"arm64": ("arm64/1795207104_9.1", "1f66e9a690a7f1c9e60b012379f8869c11818d1797f45b21dbb2f2564ba61ae1",
                          "6ef2df5f575042923a28537ab37adf936f28bf3e7b85de23a1447ed447ec1dbd"),
                "x64": ("amd64/1795212433_9.1", "35b3d82cccc2c1d644d49d15f5e57eb913a08ef68f798042c90eecec62c51f1e",
                        "41ca7b7cba7992e33f1da3f1bf54db8ec103a4d387b1bfac3162062e8b1074ad")}
FFMPEG_MACOS_LICENCE = "GPL-3.0 build, includes H.264/HEVC encoders (macOS has no LGPL build)"


def _fetch_ffmpeg_macos() -> Fetch:
    folder, *sums = FFMPEG_MACOS[ARCH]
    base = f"https://ffmpeg.martin-riedl.de/download/macos/{folder}/"

    def install(part: Path) -> None:
        # each zip holds its one program; both go into one bin/ folder, the layout _find_ffmpeg reads in the cache
        bin_dir = part / f"ffmpeg-{FFMPEG_MACOS_VERSION}-gpl" / "bin"
        bin_dir.mkdir(parents=True)
        for program, sha256 in zip(("ffmpeg", "ffprobe"), sums):
            unpacked = part / f".{program}"
            _archive(base + f"{program}.zip", sha256, unpacked)
            binary = next((f for f in unpacked.rglob(program) if f.is_file()), None)
            if binary is None:
                raise FetchFailed(f"{base}{program}.zip holds no {program}")
            os.replace(binary, bin_dir / program)
            os.chmod(bin_dir / program, 0o755)
            shutil.rmtree(unpacked)

    return Fetch("ffmpeg.martin-riedl.de (GPL-3.0 static build of FFmpeg 9.1)", 65, FFMPEG_MACOS_VERSION, install,
                 licence=FFMPEG_MACOS_LICENCE)


#: Pinned end-of-month BtbN LGPL 9.0 release (BtbN keeps month-end autobuild tags permanently; daily tags expire).
FFMPEG_BTBN_TAG = "autobuild-2026-10-31-12-59"
FFMPEG_BTBN_VERSION = "9.0.2-39-g7adfbe40dc"
FFMPEG_BTBN = {
    ("linux", "x64"): ("ffmpeg-n9.0.2-39-g7adfbe40dc-linux64-lgpl-9.0.tar.xz",
                       "6046d6731b26f58887e953561551d254a6eec9fbca4100dfeab56e19af8328d5"),
    ("linux", "arm64"): ("ffmpeg-n9.0.2-39-g7adfbe40dc-linuxarm64-lgpl-9.0.tar.xz",
                         "3d1f66827a73ce5a446312bc4924234dc1515726d3743e2df35c0177e1f82128"),
    ("windows", "x64"): ("ffmpeg-n9.0.2-39-g7adfbe40dc-win64-lgpl-9.0.zip",
                         "9d37c564e0d01c18cde184a079fa6ef04d7d2783ada41da81d04165cc8f1a650"),
    ("windows", "arm64"): ("ffmpeg-n9.0.2-39-g7adfbe40dc-winarm64-lgpl-9.0.zip",
                           "d1981518b99a1c05d6b864200b1ac9459b09e2ee174feffe84b6e6bb0bfa79e2"),
}


def _fetch_ffmpeg() -> Fetch | None:
    if MACOS:
        return _fetch_ffmpeg_macos()
    asset = FFMPEG_BTBN.get((OS, ARCH))
    if asset is None:
        return None
    name, sha256 = asset
    url = f"https://github.com/BtbN/FFmpeg-Builds/releases/download/{FFMPEG_BTBN_TAG}/{name}"
    return Fetch("github.com/BtbN/FFmpeg-Builds (LGPL build)", 160, FFMPEG_BTBN_VERSION,
                 lambda part: _archive(url, sha256, part))


BLENDER_VERSION = "5.3.0"
BLENDER_PLACES = {"macos": ("/Applications/Blender.app/Contents/MacOS/Blender", "~/Applications/Blender.app/Contents/MacOS/Blender"),
                  "windows": (r"C:\Program Files\Blender Foundation\Blender *\blender.exe",
                              r"C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe"),
                  "linux": ("/usr/bin/blender", "/snap/bin/blender", "/opt/blender*/blender", "~/blender*/blender")}


def _find_blender(cache: Path) -> Found | None:
    inside = {"macos": "blender/*/Blender.app/Contents/MacOS/Blender", "windows": "blender/*/*/blender.exe",
              "linux": "blender/*/*/blender"}[OS]
    path = _cached(cache, inside) or _which(("blender",), BLENDER_PLACES[OS])
    if path is None:
        return None
    version = _version([path, "-b", "--factory-startup", "-noaudio", "--version"], r"Blender (\d+\.\d+\.\d+)")
    return Found(version, {"blender": path}) if version else None


#: Blender's own address first, then the official mirrors the image's images/open/blender.sh tries, in the same order.
#: download.blender.org sits behind a bot check that refuses scripts: since December 2026 it answers 403 to GitHub's
#: runners and to a person's own machine alike. Each mirror serves the same files.
BLENDER_MIRRORS = ("https://download.blender.org/release", "https://mirrors.ocf.berkeley.edu/blender/release",
                   "https://ftp.nluug.nl/pub/graphics/blender/release", "https://mirror.clarkson.edu/blender/release")
#: Each host's file and its sha256 as Blender's own blender-5.3.0.sha256 lists it (identical on the three mirrors; the
#: image pins the same linux-x64 value). Pinned here rather than read from the source, so a mirror can only hand over
#: the bytes Blender published. Blender 5.3 has no macOS x64 build.
BLENDER_FILES = {
    ("linux", "x64"): ("linux-x64.tar.xz", "dacb8264197a3f7fda6001285a5a506fc97ee943881261c2c3bd63c882f22e05"),
    ("macos", "arm64"): ("macos-arm64.dmg", "2d802b54766741e612cead50b03ebbc8eb64dadc71eda932573d256b8a784720"),
    ("windows", "x64"): ("windows-x64.zip", "3ac567a63d59d9934f7b9213bfb27ba05760e1fb366f8f55c381573ec3eabfa8"),
    ("windows", "arm64"): ("windows-arm64.zip", "c2e2ec602356fe2a33325538dc58c5a0c0ae068dfd0b3874d65de933df918452"),
}


def _mirrored_archive(bases: tuple[str, ...], path: str, sha256: str, part: Path) -> None:
    """``path`` from the first of ``bases`` that serves it with ``sha256``, unpacked into ``part``. A source that does
    not answer, or answers with other bytes, is passed over for the next, as the image's blender.sh does; nothing is
    unpacked unless its sha256 matched, and when no source matched the fetch fails, naming what each one did."""
    archive = part.parent / f"{part.name}.{path.rsplit('/', 1)[-1]}"
    said = []
    try:
        for base in bases:
            try:
                _download(f"{base}/{path}", archive, sha256)
            except FetchFailed as failed:
                said.append(str(failed))
                continue
            _unpack(archive, part)
            return
        raise FetchFailed(f"no source served {path} with sha256 {sha256}: " + "; ".join(said))
    finally:
        archive.unlink(missing_ok=True)


def _fetch_blender() -> Fetch | None:
    pinned = BLENDER_FILES.get((OS, ARCH))
    if pinned is None:
        return None
    tail, sha256 = pinned
    path = f"Blender{BLENDER_VERSION.rsplit('.', 1)[0]}/blender-{BLENDER_VERSION}-{tail}"
    return Fetch("download.blender.org or its official mirrors", 410, BLENDER_VERSION,
                 lambda part: _mirrored_archive(BLENDER_MIRRORS, path, sha256, part))


CHROME_PLACES = {"macos": ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                           "/Applications/Chromium.app/Contents/MacOS/Chromium"),
                 "windows": (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                             r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
                 "linux": ()}
#: The browsers setup takes from ``PATH``. On Linux only a headless shell: HyperFrames there treats the browser it is
#: given as one and captures through BeginFrame control (``--enable-begin-frame-control``, ``--deterministic-mode``),
#: which only the headless shell has, so a full Chrome or Chromium dies at launch under web.capture ("Protocol error
#: (Target.setDiscoverTargets): Target closed"). macOS and Windows capture by screenshot, where the installed Chrome
#: works.
CHROME_NAMES = {"linux": ("chrome-headless-shell", "chromium-headless-shell")}
#: Pinned Chrome for Testing headless shell release and per-platform SHA-256 digests. Chrome for Testing publishes no
#: checksum file, so each digest is the pinned archive's own bytes, recorded once and checked on every fetch; the
#: version pin, not ``last-known-good-versions-with-downloads.json``, decides which bytes those are. It ships no
#: Windows arm64 build, so that pair takes the win64 archive.
CHROME_VERSION = "158.0.8127.36"
CHROME_BUILDS = {
    ("linux", "x64"): ("linux64", "2d3a23017323c54fd457a678e4351f895c4076d8050e39d5aa6247f93448b73a"),
    ("macos", "arm64"): ("mac-arm64", "c24d40a3786322ff3a5e3ac6eed162226cbaf07ebe468715407827226b0f8897"),
    ("macos", "x64"): ("mac-x64", "e0c5d07d8f5bcc5bdd5ef370e7daf3770856b585fcc9eecf441c7e3bb2e3d1cf"),
    ("windows", "x64"): ("win64", "9655950dfeddf565561cd64cfe8ee716ccd6482fa3798503b632219efc65a71e"),
    ("windows", "arm64"): ("win64", "9655950dfeddf565561cd64cfe8ee716ccd6482fa3798503b632219efc65a71e"),
}


def _engine_browser(path: str) -> bool:
    """Whether the engine's page ops can drive ``path``: any Chrome off Linux, only a headless shell on Linux (by its
    name or the name of the file it links to; Debian's is ``chromium-headless-shell``, Chrome for Testing's
    ``chrome-headless-shell``)."""
    return OS != "linux" or any("headless" in Path(p).name for p in (path, os.path.realpath(path)))


def _find_chrome(cache: Path) -> Found | None:
    path = (next((os.environ[v] for v in ("CHROME", "HYPERFRAMES_BROWSER_PATH", "PUPPETEER_EXECUTABLE_PATH")
                  if os.environ.get(v) and _usable(os.environ[v]) and _engine_browser(os.environ[v])), None)
            or _cached(cache, f"chrome/*/*/chrome-headless-shell{EXE}")
            or _which(CHROME_NAMES.get(OS, ("chrome-headless-shell", "chromium", "chromium-browser", "google-chrome")),
                      CHROME_PLACES[OS]))
    if path is None:
        return None
    # chrome.exe prints nothing to --version; its folder beside it is named for its version
    version = (_version([path, "--version"], r"(\d+\.\d+\.\d+\.\d+)")
               or next((p.name for p in Path(path).parent.iterdir() if re.fullmatch(r"\d+\.\d+\.\d+\.\d+", p.name)),
                       "unknown"))
    return Found(version, {"chrome": path})


def _fetch_chrome() -> Fetch | None:
    pinned = CHROME_BUILDS.get((OS, ARCH))
    if pinned is None:
        return None
    build, sha256 = pinned
    url = (f"https://storage.googleapis.com/chrome-for-testing-public/{CHROME_VERSION}/{build}/"
           f"chrome-headless-shell-{build}.zip")
    return Fetch(f"storage.googleapis.com (Chrome for Testing {CHROME_VERSION})", 125, CHROME_VERSION,
                 lambda part: _archive(url, sha256, part))


NODE_VERSION = "22.23.2"


def _find_node(cache: Path) -> Found | None:
    path = (_cached(cache, f"node/*/*/{'node.exe' if WINDOWS else 'bin/node'}")
            or _which(("node",), {"macos": ("/opt/homebrew/bin/node", "~/.nvm/versions/node/*/bin/node"),
                                  "windows": (r"C:\Program Files\nodejs\node.exe",), "linux": ()}[OS]))
    if path is None:
        return None
    version = _version([path, "--version"], r"v(\d+\.\d+\.\d+)")
    return Found(version, {"node": path}) if version else None


def _fetch_node() -> Fetch | None:
    build = {"macos": "darwin", "windows": "win", "linux": "linux"}[OS] + f"-{ARCH}"
    base = f"https://nodejs.org/dist/v{NODE_VERSION}/"
    name = f"node-v{NODE_VERSION}-{build}.{'zip' if WINDOWS else 'tar.xz'}"
    return Fetch("nodejs.org", 35, NODE_VERSION,
                 lambda part: _archive(base + name, _listed_sha(base + "SHASUMS256.txt", name), part))


HF_VERSION = "0.8.206"
THREE_VERSION = "0.147.0"


def _find_hyperframes(cache: Path) -> Found | None:
    package = _cached(cache, "hyperframes/*/node_modules/hyperframes/package.json")
    if package is None:
        return None
    version = _package_version(package)
    return Found(version, {"hyperframes": str(Path(package).parent)}) if version else None


def _fetch_hyperframes() -> Fetch:
    return Fetch("registry.npmjs.org", 60, HF_VERSION, lambda part: _npm_install(
        part, [f"hyperframes@{HF_VERSION}", f"three@{THREE_VERSION}"],
        {"HYPERFRAMES_NO_TELEMETRY": "1", "HYPERFRAMES_NO_UPDATE_CHECK": "1", "PUPPETEER_SKIP_DOWNLOAD": "1"}),
        after=("node",))


MERMAID_VERSION = "12.2.0"


def _find_mermaid(cache: Path) -> Found | None:
    package = _cached(cache, "mermaid/*/node_modules/@mermaid-js/mermaid-cli/package.json")
    if package is None:
        return None
    prefix = Path(package).parents[3]
    mmdc = prefix / "node_modules" / ".bin" / ("mmdc.cmd" if WINDOWS else "mmdc")
    version = _package_version(package)
    if version is None or not mmdc.exists():
        return None
    return Found(version, {"mmdc": str(mmdc), "mmdc.config": str(prefix / "puppeteer.json")})


def _fetch_mermaid() -> Fetch:
    return Fetch("registry.npmjs.org", 60, MERMAID_VERSION, lambda part: _npm_install(
        part, [f"@mermaid-js/mermaid-cli@{MERMAID_VERSION}"], {"PUPPETEER_SKIP_DOWNLOAD": "1"}), after=("node",))


#: Style Dictionary (Apache-2.0): ``tokens.build`` runs its CLI in Node 22.
STYLE_DICTIONARY_VERSION = "5.8.0"


def _find_style_dictionary(cache: Path) -> Found | None:
    package = _cached(cache, "style-dictionary/*/node_modules/style-dictionary/package.json")
    if package is None:
        return None
    cli = Path(package).parent / "bin" / "style-dictionary.js"
    version = _package_version(package)
    return Found(version, {"style-dictionary": str(cli)}) if version and cli.is_file() else None


def _fetch_style_dictionary() -> Fetch:
    return Fetch("registry.npmjs.org", 62, STYLE_DICTIONARY_VERSION,
                 lambda part: _npm_install(part, [f"style-dictionary@{STYLE_DICTIONARY_VERSION}"]), after=("node",))


#: inkjs (MIT, no dependencies): ``story.compile``'s ink check and ``interactive.play``'s ink driver.
INKJS_VERSION = "2.4.0"


def _find_inkjs(cache: Path) -> Found | None:
    package = _cached(cache, "inkjs/*/node_modules/inkjs/package.json")
    if package is None:
        return None
    version = _package_version(package)
    if version is None or not (Path(package).parent / "dist" / "ink-full.js").is_file():
        return None
    return Found(version, {"inkjs": str(Path(package).parents[2])})


def _fetch_inkjs() -> Fetch:
    return Fetch("registry.npmjs.org", 1, INKJS_VERSION, lambda part: _npm_install(part, [f"inkjs@{INKJS_VERSION}"]),
                 after=("node",))


#: @xprite/pixelate (MIT, no dependencies, WASM inside): ``image.pixel_clean``'s grid recovery and palette.
XPRITE_VERSION = "0.2.3"
#: msdfgen (MIT): font.msdf's distance fields, built from its v1.13.1 source in the image.
MSDFGEN_VERSION = "1.13.1"


def _find_xprite(cache: Path) -> Found | None:
    package = _cached(cache, "xprite/*/node_modules/@xprite/pixelate/package.json")
    if package is None:
        return None
    version = _package_version(package)
    if version is None or not (Path(package).parent / "dist" / "index.js").is_file():
        return None
    return Found(version, {"xprite": str(Path(package).parent)})


def _fetch_xprite() -> Fetch:
    return Fetch("registry.npmjs.org", 2, XPRITE_VERSION,
                 lambda part: _npm_install(part, [f"@xprite/pixelate@{XPRITE_VERSION}"]), after=("node",))


#: The page libraries a page loads from ``vendor/`` (no GSAP: its licence excludes no-code animation tools), as the
#: open image vendors them: ``{file in vendor/: (npm package@version, file in the package)}``.
VENDOR = {"three.min.js": (f"three@{THREE_VERSION}", "three/build/three.min.js"),
          "babylon.js": ("babylonjs@9.35.0", "babylonjs/babylon.js"),
          "p5.min.js": ("p5@2.3.4", "p5/lib/p5.min.js"),
          "p5.brush.js": ("p5.brush@3.0.0", "p5.brush/dist/p5.brush.js"),
          "d3.min.js": ("d3@7.9.2", "d3/dist/d3.min.js"),
          "lottie.min.js": ("lottie-web@5.13.0", "lottie-web/build/player/lottie.min.js"),
          "infographic.min.js": ("@antv/infographic@0.2.20", "@antv/infographic/dist/infographic.min.js"),
          "tactile.js": ("tactile-js@1.0.0", "tactile-js/tactile.js"),
          "svg2roughjs.umd.min.js": ("svg2roughjs@3.2.3", "svg2roughjs/dist/svg2roughjs.umd.min.js"),
          "turf.min.js": ("@turf/turf@7.4.0", "@turf/turf/turf.min.js"),
          "model-viewer.min.js": ("@google/model-viewer@4.4.0", "@google/model-viewer/dist/model-viewer.min.js"),
          "kaplay.js": ("kaplay@3001.0.19", "kaplay/dist/kaplay.js")}
VENDOR_VERSION = "2"


def _find_vendor(cache: Path) -> Found | None:
    files = _cached(cache, "vendor/*/files")
    if files is None or not all((Path(files) / name).is_file() for name in VENDOR):
        return None
    return Found(VENDOR_VERSION, {"vendor": files})


def _fetch_vendor() -> Fetch:
    def install(part: Path) -> None:
        # three 0.147.0 gets its own npm tree, as the image keeps it apart: @google/model-viewer 4.4.0 peers three
        # ^0.183.0, so one install of both is refused, and model-viewer.min.js carries its own three anyway.
        three = f"three@{THREE_VERSION}"
        _npm_install(part / "npm", sorted({package for package, _ in VENDOR.values()} - {three}))
        _npm_install(part / "npm-three", [three])
        (part / "files").mkdir()
        for name, (package, inside) in VENDOR.items():
            tree = part / ("npm-three" if package == three else "npm")
            shutil.copyfile(tree / "node_modules" / inside, part / "files" / name)

    return Fetch("registry.npmjs.org", 15, VENDOR_VERSION, install, after=("node",))


def _find_glslang(cache: Path) -> Found | None:
    # the Linux and macOS archives name it glslangValidator (a link to glslang); the Windows archive has glslang.exe only
    path = (_cached(cache, f"glslang/*/**/glslangValidator{EXE}") or _cached(cache, f"glslang/*/**/glslang{EXE}")
            or _which(("glslangValidator", "glslang")))
    if path is None:
        return None
    return Found(_version([path, "--version"], r"Glslang Version: (\S+)") or "unknown", {"glslang": path})


def _github_fetch(repo: str, tag: str, version: str, size: int,
                  assets: Mapping[tuple[str, str], tuple[str, str | None]]) -> Fetch | None:
    """One pinned release asset of ``repo`` for this (OS, ARCH): ``assets`` maps it to the asset's file name and the
    sha256 GitHub lists for it (``None`` where GitHub lists none). The fixed ``releases/download`` link is one plain
    download per tool, with no GitHub API call, so no API rate limit and no token, on a shared runner or at home."""
    asset = assets.get((OS, ARCH))
    if asset is None:
        return None
    name, sha256 = asset
    url = f"https://github.com/{repo}/releases/download/{tag}/{name}"
    return Fetch(f"github.com/{repo}", size, version, lambda part: _archive(url, sha256, part))


def _fetch_glslang() -> Fetch | None:
    # each (OS, ARCH)'s one release (not debug) archive of the 16.6.0 page, with the sha256 GitHub lists for it
    mac = ("glslang-16.6.0-macos-universal-release.zip", "1086bc6c7ce8ff188e4e1d1a69078e9e38156a4c2c3f13e4f91b9289a1d90453")
    return _github_fetch("KhronosGroup/glslang", "16.6.0", "16.6.0", 14, {
        ("linux", "x64"): ("glslang-16.6.0-linux-x86_64-release.tar.gz",
                           "2c34071f56ecf39d16233294d3739cf43f981fd39080f2fd9dccb782101191ce"),
        ("macos", "arm64"): mac, ("macos", "x64"): mac,
        ("windows", "x64"): ("glslang-16.6.0-windows-x86_64-release.zip",
                             "82bf434e69b9bb4829de7e2b4bc2c5e7a7861e53d66cf75e5cc70f5f694a8d9b")})


TYPST_VERSION = "0.15.1"
D2_VERSION = "0.11.0"


def _fetch_d2() -> Fetch | None:
    # each (OS, ARCH)'s release tarball of D2 0.11.0, with the sha256 GitHub lists for it (bin/d2 inside)
    return _github_fetch("terrastruct/d2", f"v{D2_VERSION}", D2_VERSION, 19, {
        ("macos", "arm64"): ("d2-v0.11.0-macos-arm64.tar.gz",
                             "d36b9d028b62578224aae55c102a1919ef9dc77fb404723e488456aebafa676b"),
        ("macos", "x64"): ("d2-v0.11.0-macos-amd64.tar.gz",
                           "bc9c3629aa76873f99049e6e2b82302856b2f99f44db8ddeaec3bb4a11d9994b"),
        ("linux", "arm64"): ("d2-v0.11.0-linux-arm64.tar.gz",
                             "8720aed8dde8b69508fb6d4dd860db1788bf22732cd2e08c127c1e7cdff59d8e"),
        ("linux", "x64"): ("d2-v0.11.0-linux-amd64.tar.gz",
                           "ea30b3d25ff70632f54f57d53970c8e782d50ae5448f3328897feea1fc280460"),
        ("windows", "arm64"): ("d2-v0.11.0-windows-arm64.tar.gz",
                               "48f9d0223d96d818316d22219870cccf2db93cd68e488103b29142ac89319b2d"),
        ("windows", "x64"): ("d2-v0.11.0-windows-amd64.tar.gz",
                             "a6a0c400a561bd10d4cecea772a3f61b301314ff5b22714de36a1073e50a2440")})


def _find_single(name: str, key: str, pattern: str) -> Callable[[Path], Found | None]:
    def find(cache: Path) -> Found | None:
        path = _cached(cache, f"{name}/*/**/{name}{EXE}") or _which((name,))
        if path is None:
            return None
        version = _version([path, "--version"], pattern)
        return Found(version, {key: path}) if version else None
    return find


def _find_ccx(_cache: Path) -> Found | None:
    """CalculiX's solver, which says its version to ``-v`` alone."""
    path = _which(("ccx",))
    version = path and _version([path, "-v"], r"[Vv]ersion (\S+)")
    return Found(version, {"ccx": path}) if version else None


def _find_vhs(cache: Path) -> Found | None:
    """VHS records through ttyd, so the row is found only with both (``worker/vhs_tape.py`` asks for each by name)."""
    found = _find_single("vhs", "vhs", r"vhs version v(\S+)")(cache)
    ttyd = _which(("ttyd",))
    return Found(found.version, {**found.paths, "ttyd": ttyd}) if found and ttyd else None


def _fetch_typst() -> Fetch | None:
    return _github_fetch("typst/typst", f"v{TYPST_VERSION}", TYPST_VERSION, 22, {
        ("macos", "arm64"): ("typst-aarch64-apple-darwin.tar.xz",
                             "48f62ed034aa3a7978309579ac6ca00045e2ef0da73114e8af27cfd8e74dc05a"),
        ("macos", "x64"): ("typst-x86_64-apple-darwin.tar.xz",
                           "7f9fdd9584866245de9a79e0add8f9236fae6f40a8a45e2c4771ccc14db4e0fa"),
        ("linux", "arm64"): ("typst-aarch64-unknown-linux-musl.tar.xz",
                             "5aa8d74a3d906e60ea12a66ac2f37f8eef1b14cbad7182a745e393a10c23dcee"),
        ("linux", "x64"): ("typst-x86_64-unknown-linux-musl.tar.xz",
                           "a6d077d0a95eed5a2eba715b2dae06be954f624ccbf85758a03f389ded33118c"),
        ("windows", "arm64"): ("typst-aarch64-pc-windows-msvc.zip",
                               "4ab28e1b71ec3184d38d580ab797f499b6770d952b6b19167be5cea5c2662e14"),
        ("windows", "x64"): ("typst-x86_64-pc-windows-msvc.zip",
                             "19ce3551153c2fe7ee9fa2f95208310c8f4d3209fedb699e0333faf8913f6736")})


RESVG_VERSION = "0.49.0"


def _fetch_resvg() -> Fetch | None:
    return _github_fetch("linebender/resvg", f"v{RESVG_VERSION}", RESVG_VERSION, 2, {
        ("macos", "arm64"): ("resvg-macos-aarch64.zip", "847acb5210c7c6244b5e8f07dd62fa1ce596108cce8193628ebfd5750504b259"),
        ("macos", "x64"): ("resvg-macos-x86_64.zip", "7c92cba55348f0254707c8d2c61e71651296981f8ccfadf8477782e91db5e171"),
        ("linux", "arm64"): ("resvg-linux-aarch64.tar.gz",
                             "00356cb6984836d7638fe10597a01ec4776b0c356e164538f165eca067f0d982"),
        ("linux", "x64"): ("resvg-linux-x86_64.tar.gz", "216637e75e909e53e3098b0875cd5f7da2fdc8b4359771b4a29b539afff9d3f5"),
        ("windows", "arm64"): ("resvg-win-aarch64.zip", "8fb77a759daecda8e83c40dc0f478ad49e35ce704b97f258f8130409cb77b714"),
        ("windows", "x64"): ("resvg-win-x86_64.zip", "38af9631b37e61118a32a5ef31e6be6af083eda63b4c17ffc4fdc63e449277df")})


def _find_fonts(cache: Path) -> Found | None:
    bold = (_cached(cache, "fonts/*/**/DejaVuSans-Bold.ttf")
            or next(iter(_expand("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")), None))
    return None if bold is None else Found("2.37", {"fonts": str(Path(bold).parent), "caption-font": bold})


def _fetch_fonts() -> Fetch | None:
    # the 2016 release predates GitHub's asset digests; pinned to the observed sha256 of version_2_37's tarball
    sha256 = "fa9ca4d13871dd122f61258a80d01751d603b4d3ee14095d65453b4e846e17d7"
    every = {(o, a): ("dejavu-fonts-ttf-2.37.tar.bz2", sha256)
             for o in ("linux", "macos", "windows") for a in ("x64", "arm64")}
    return _github_fetch("dejavu-fonts/dejavu-fonts", "version_2_37", "2.37", 5, every)


def _find_dot(_cache: Path) -> Found | None:
    path = _which(("dot",), (r"C:\Program Files\Graphviz\bin\dot.exe",) if WINDOWS else ())
    if path is None:
        return None
    return Found(_version([path, "-V"], r"version (\S+)") or "unknown", {"dot": path})


def _find_vips(cache: Path) -> Found | None:
    path = _cached(cache, f"vips/*/*/bin/vips{EXE}") or _which(("vips",))
    if path is None:
        return None
    thumbnail = str(Path(path).with_name(f"vipsthumbnail{EXE}"))
    version = _version([path, "--version"], r"vips-(\S+)")
    return Found(version, {"vips": path, "vipsthumbnail": thumbnail}) if version and _usable(thumbnail) else None


def _fetch_vips() -> Fetch | None:
    return _github_fetch("libvips/build-win64-mxe", "v8.18.7", "8.18.7", 20, {
        ("windows", "x64"): ("vips-dev-x64-all-8.18.7.zip", "78e56ba30c267ba32ff965200534bd5721364cadbead8c4d595e44b58dfeff15"),
        ("windows", "arm64"): ("vips-dev-arm64-all-8.18.7.zip",
                               "8f2d3a94bbc485a8226cdea012d3a76ac660a373a154fabcd772226978e56f4a")})


def _find_whisper(_cache: Path) -> Found | None:
    cli, server = _which(("whisper-cli",)), _which(("whisper-server",))
    if cli is None or server is None:
        return None
    first = (_output([cli, "--help"]).splitlines() or ["unknown"])[0]
    return Found(first[:60], {"whisper": cli, "whisper-server": server})


#: The whisper model the image bakes (``images/render_cpu.sh``): its revision, size and sha256.
WHISPER_MODEL = ("https://huggingface.co/ggerganov/whisper.cpp/resolve/5359861c739e955e79d9a303bcbc70fb988958b1/"
                 "ggml-small.bin")
WHISPER_MODEL_SHA256 = "1be3a9b2063867b937e64e2ec7483364a79917e157fa98c5d94b5c1fffea987b"


SOUND_OPS = ("sound.cues", "music.midi", "music.render", "sound.patch", "sound.resample", "sound.measure",
             "sound.design", "foley.events", "mix.build", "sound.spatial")
#: Where a General MIDI soundfont usually is, after ``RENDER_SOUNDFONT``.
SOUNDFONTS = ("/usr/share/sounds/sf3/MuseScore_General_Full.sf3", "/usr/share/sounds/sf3/MuseScore_General.sf3",
              "/usr/share/sounds/sf2/FluidR3_GM.sf2")


def _find_fluidsynth(_cache: Path) -> Found | None:
    path = _which(("fluidsynth",))
    if path is None:
        return None
    font = next((f for f in (os.environ.get("RENDER_SOUNDFONT", ""), *SOUNDFONTS) if f and os.path.isfile(f)), None)
    return Found(_version([path, "--version"], r"FluidSynth runtime version (\S+)") or "unknown",
                 {"fluidsynth": path, **({"soundfont.gm": font} if font else {})})


def _find_sfizz(_cache: Path) -> Found | None:
    path = _which(("sfizz_render",))
    if path is None:
        return None
    folder = os.environ.get("RENDER_INSTRUMENTS", "")
    return Found("unknown", {"sfizz_render": path, **({"instruments": folder} if os.path.isdir(folder) else {})})


def _find_surge(_cache: Path) -> Found | None:
    """Surge XT's Python binding: the folder ``RENDER_SURGEPY`` names, holding the ``surgepy`` package."""
    folder = os.environ.get("RENDER_SURGEPY", "")
    return Found("1.3.4", {"surgepy": folder}) if folder and os.path.isfile(os.path.join(folder, "surgepy", "__init__.py")) else None


def _find_hrtf(_cache: Path) -> Found | None:
    """The SADIE II KEMAR set: the folder ``RENDER_HRTF`` names, holding ``sadie_d2_48k.sofa``."""
    folder = os.environ.get("RENDER_HRTF", "")
    return Found("D2", {"hrtf": folder}) if folder and os.path.isfile(os.path.join(folder, "sadie_d2_48k.sofa")) else None


def _find_pd(_cache: Path) -> Found | None:
    path = _which(("puredata", "pd"), ("/Applications/Pd-*.app/Contents/Resources/bin/pd",) if MACOS else ())
    return None if path is None else Found(_version([path, "-version"], r"Pd-(\S+)") or "unknown", {"pd": path})


def _find_whisper_model(cache: Path) -> Found | None:
    model = _cached(cache, "whisper-model/*/ggml-small.bin")
    return None if model is None else Found("ggml-small", {"whisper-model": model})


def _fetch_whisper_model() -> Fetch:
    def install(part: Path) -> None:
        part.mkdir(parents=True)
        _download(WHISPER_MODEL, part / "ggml-small.bin", WHISPER_MODEL_SHA256)

    return Fetch("huggingface.co (ggerganov/whisper.cpp)", 488, "5359861c", install)


def _find_mypaint(cache: Path) -> Found | None:
    """The compiled painter on PATH beside the brush set it reads (built by the image; no fetch on other hosts)."""
    path = _which(("mypaint-strokes",))
    brushes = Path("/usr/share/mypaint-data/2.0/brushes")
    return Found("1.6", {"mypaint-strokes": path}) if path and brushes.is_dir() else None


TONY_COMMIT = "0f249d366c9e960aa9828818786a6d5900fd85d9"
TONY_URL = f"https://raw.githubusercontent.com/h3r2tic/tony-mc-mapface/{TONY_COMMIT}/shader/tony_mc_mapface.dds"
TONY_SHA256 = "a492a9f4dd981e05ff5f1edbf6775ac26b8c8bbeaaecc8b48207873bf46dbdf0"


def _find_tony(cache: Path) -> Found | None:
    lut = _cached(cache, "tony-lut/*/tony_mc_mapface.dds")
    return None if lut is None else Found(TONY_COMMIT[:8], {"tony-lut": lut})


def _fetch_tony() -> Fetch:
    def install(part: Path) -> None:
        part.mkdir(parents=True)
        _download(TONY_URL, part / "tony_mc_mapface.dds", TONY_SHA256)

    return Fetch("github.com (h3r2tic/tony-mc-mapface)", 1, TONY_COMMIT[:8], install)


def _find_venv(name: str, key: str, probe: str) -> Callable[[Path], Found | None]:
    def find(cache: Path) -> Found | None:
        folder = _cached(cache, f"venvs/{name}/*")
        if folder is None:
            return None
        python = _venv_python(folder)
        version = _output([str(python), "-I", "-c", probe]).strip().splitlines()
        return Found(version[-1], {key: str(python)}) if _usable(python) and version and "Error" not in version[-1] else None
    return find


GFX_PINS = ["numpy==2.5.4", "pillow==13.0.0", "matplotlib==3.11.2", "vtracer==0.6.15", "python-pptx==1.0.2", "sgp4==2.27", "qrcode==8.2"]
#: cad.build's and model.preview's interpreter (images/render_cpu.sh's /opt/tools/cad): build123d on OCCT (its no-VTK
#: wheel; CadQuery 2.8 pins an older OCCT, so one venv carries build123d only) and F3D's wheel, which draws offscreen.
#: color.film_lut's interpreter (images/render_cpu.sh's /opt/tools/filmlut): spectral_film_lut without its GUI
#: (installed --no-deps: its PyQt6 and OpenCV requirements serve only the app), on numba, colour-science and SciPy.
FILMLUT_VERSION = "0.18.14"
FILMLUT_PINS = ["numpy==2.5.4", "scipy==1.18.1", "matplotlib==3.11.2", "colour-science==0.4.7", "numba==0.68.1",
                "llvmlite==0.50.0"]
CAD_PINS = ["build123d==0.14.0", "cadquery-ocp-novtk==8.0.1.2.0", "f3d==4.0.1"]
#: The chemistry interpreter (chem.run, chem.measure); render_cpu.sh's chem rows. tblite (GFN2-xTB) has Linux x86_64
#: wheels only, so a native host elsewhere has no engine xtb.
CHEM_PINS = ["rdkit==2026.9.3", "selfies==2.2.0", "ase==3.30.0", "pyscf==2.15.1", "cantera==3.2.0",
             "pymatgen==2026.10.24", "posebusters==0.6.5", "spyrmsd==0.9.0", "mdanalysis==2.11.0"]
#: PySCF 2.15.1 has no macOS arm64 wheel on PyPI (2.15.0 has one), and its source build fails at libxcfun's cmake patch
#: step, so a native Mac on Apple silicon takes 2.15.0; the image and every other native host keep CHEM_PINS.
CHEM_MACOS_ARM64_PYSCF = "pyscf==2.15.0"


def chem_pins(os_name: str = OS, arch: str = ARCH) -> list[str]:
    """The chemistry venv's pins on a native host of this OS and architecture."""
    if (os_name, arch) != ("macos", "arm64"):
        return list(CHEM_PINS)
    return [CHEM_MACOS_ARM64_PYSCF if pin.startswith("pyscf==") else pin for pin in CHEM_PINS]


MANIM_PINS = ["manim==0.22.1", "manimpango==0.7.1", "pycairo==1.29.2", "av==19.0.2"]


def _lacks_pango_cairo() -> bool:
    """True where Manim's pip install would have to build from source and this host has no ``pkg-config`` or no
    ``pangocairo`` development files. Windows installs ready-made wheels, so it is never checked."""
    if WINDOWS:
        return False
    pkg_config = shutil.which("pkg-config") or shutil.which("pkgconf")
    if pkg_config is None:
        return True
    try:
        done = subprocess.run([pkg_config, "--exists", "pangocairo"], stdin=subprocess.DEVNULL, capture_output=True,
                              timeout=PROBE_TIMEOUT_S)
    except (OSError, subprocess.SubprocessError):
        return True
    return done.returncode != 0


#: PyPI's av wheel, which Manim's venv takes, bundles an FFmpeg linked with libx264 and libx265: said in setup's question.
MANIM_LICENCE = "MIT; its av 19.0.2 wheel bundles FFmpeg with x264 and x265 (GPL-2.0-or-later)"


def _fetch_manim() -> Fetch | None:
    """The Manim venv, or None (not fetchable here, the row names the package line) while the system packages its
    build needs are absent: setup never installs system packages."""
    if _lacks_pango_cairo():
        return None
    return Fetch("pypi.org", 200, "0.22.1", lambda part: _venv(part, MANIM_PINS), licence=MANIM_LICENCE)


#: F3D 4.0.1's Linux wheel (``CAD_PINS``) is x86_64 only and links the system's libssl.so.3 at OPENSSL_3.2.0: on
#: Ubuntu 24.04 (OpenSSL 3.0.13) the venv installs and ``import f3d`` fails, which left ``render setup`` with a fetched
#: tool still missing (exit 1, render-box's native door on 8 Dec 2026).
CAD_OPENSSL_MIN = 0x30200000


def _system_openssl() -> int | None:
    """``OpenSSL_version_num()`` of the system's libssl.so.3, or None where it cannot be loaded."""
    import ctypes  # noqa: PLC0415

    try:
        lib = ctypes.CDLL("libssl.so.3")
        lib.OpenSSL_version_num.restype = ctypes.c_ulong
        return int(lib.OpenSSL_version_num())
    except (OSError, AttributeError):
        return None


def _fetch_cad() -> Fetch | None:
    """The CAD venv, or None (not fetchable here, the row names why) on a Linux host F3D's wheel cannot load on: not
    x86_64, or a system OpenSSL older than 3.2."""
    if OS == "linux" and (ARCH != "x64" or (_system_openssl() or 0) < CAD_OPENSSL_MIN):
        return None
    return Fetch("pypi.org", 700, "0.14.0", lambda part: _venv(part, CAD_PINS))


def _fetch_venv(pins: list[str], version: str, size: int) -> Callable[[], Fetch]:
    return lambda: Fetch("pypi.org", size, version, lambda part: _venv(part, pins))


def _find_ml(cache: Path) -> Found | None:
    python = _find_venv("ml", "python.ml", "import torch, rembg; print(torch.__version__)")(cache)
    models = cache / "models"
    if python is None or not all((models / sub).is_dir() for sub in ("rembg", "sam2.1-hiera-small", "grounding-dino-tiny")):
        return None
    return Found(python.version, {**python.paths, "models": str(models)})


#: The vision venv the image carries at /opt/tools/venv (images/render_cpu.sh), and its Face Landmarker model.
VISION_PINS = ["numpy==2.5.4", "pillow==13.0.0", "mediapipe==1.2.0", "opencv-contrib-python==5.0.0.93"]
LANDMARKER_URL = ("https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/"
                  "face_landmarker.task")
LANDMARKER_SHA256 = "64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff"


def _find_vision(cache: Path) -> Found | None:
    python = _find_venv("vision", "python.vision", "import mediapipe, numpy; print(mediapipe.__version__)")(cache)
    model = _cached(cache, "venvs/vision/*/face_landmarker.task")
    if python is None or model is None:
        return None
    return Found(python.version, {**python.paths, "face-landmarker": model})


def _fetch_vision() -> Fetch:
    def install(part: Path) -> None:
        _venv(part, VISION_PINS)
        _download(LANDMARKER_URL, part / "face_landmarker.task", LANDMARKER_SHA256)

    return Fetch("pypi.org and storage.googleapis.com (MediaPipe's Face Landmarker)", 160, "1", install)


#: DeepFilterNet's command line tool, release v0.5.6, the DeepFilterNet 3 model inside it. The release lists no
#: checksums; the sha256 is of the x86_64 Linux build the image installs (images/render_cpu.sh), measured once. The
#: release has builds for other targets (aarch64 Linux, macOS, Windows) whose bytes are not pinned yet, so setup does
#: not fetch them: on those hosts the row names the release page instead.
DEEPFILTER_VERSION = "0.5.6"
DEEPFILTER_RELEASE = f"https://github.com/Rikorose/DeepFilterNet/releases/download/v{DEEPFILTER_VERSION}/"
DEEPFILTER = {("linux", "x64"): (f"deep-filter-{DEEPFILTER_VERSION}-x86_64-unknown-linux-musl",
                                 "70775e251eee44c0f2451a1e833326cf8bcbbe304d3e7cd12851e6fce72ef7da")}
DEEPFILTER_HINT = (f"download deep-filter {DEEPFILTER_VERSION} for this host from "
                   f"https://github.com/Rikorose/DeepFilterNet/releases/tag/v{DEEPFILTER_VERSION}, check it, and put it on "
                   "PATH as deep-filter (its bytes are not pinned here, so setup does not fetch it)")


def _find_deepfilter(cache: Path) -> Found | None:
    path = _cached(cache, f"deep-filter/*/deep-filter{EXE}") or _which(("deep-filter",))
    if path is None:
        return None
    version = _version([path, "--version"], r"(\d+\.\d+\.\d+)")
    return Found(version, {"deep-filter": path}) if version else None


def _fetch_deepfilter() -> Fetch | None:
    asset = DEEPFILTER.get((OS, ARCH))
    if asset is None:
        return None
    name, sha256 = asset

    def install(part: Path) -> None:
        part.mkdir(parents=True)
        _download(DEEPFILTER_RELEASE + name, part / f"deep-filter{EXE}", sha256)
        os.chmod(part / f"deep-filter{EXE}", 0o755)

    return Fetch("github.com/Rikorose/DeepFilterNet", 36, DEEPFILTER_VERSION, install)


#: OpenVoice V2's tone colour converter at the revision ``worker/voice_convert.py`` pins, MIT: each file's url, sha256.
OPENVOICE_REVISION = "fd981100305a0e4291f93a9ad169c6d9f7bed54a"
OPENVOICE_FILES = {
    "checkpoint.pth": "9652c27e92b6b2a91632590ac9962ef7ae2b712e5c5b7f4c34ec55ee2b37ab9e",
    "config.json": "9dfff60350b8c63f2c664efd92a61b2516efb22671466960f0e5dfebd881fa47",
}


#: ``human.build``'s MPFB2: the extension under ``mpfb/`` and the MakeHuman assets under ``assets/`` (the image's
#: ``/opt/tools/mpfb``; ``mpfb/*`` in the tools cache on a native host, which ``render setup`` does not fetch).
MPFB_VERSION = "2.0.18"


def _find_mpfb(cache: Path) -> Found | None:
    folder = _cached(cache, "mpfb/*")
    if folder is None or not (Path(folder) / "mpfb" / "blender_manifest.toml").is_file() or not (
            Path(folder) / "assets" / "targets" / "faceunits").is_dir():
        return None
    return Found(MPFB_VERSION, {"mpfb": folder})


#: ``blender.render``'s molecules: Molecular Nodes installed as a Blender extension into its own user resources folder
#: (``extensions/user_default/molecularnodes`` and the wheels under ``extensions/.local``; the image's
#: ``/opt/tools/molnodes``, ``molnodes/*`` in the tools cache on a native host, which ``render setup`` does not fetch).
MOLNODES_VERSION = "520.3.0"


def _find_molnodes(cache: Path) -> Found | None:
    folder = _cached(cache, "molnodes/*")
    if folder is None or not (Path(folder) / "extensions" / "user_default" / "molecularnodes" / "blender_manifest.toml").is_file():
        return None
    return Found(MOLNODES_VERSION, {"molnodes": folder})


#: ``video.camera_solve``'s AliceVision: the release's own Linux build (the image's /opt/tools/alicevision, trimmed to
#: the five programs it runs; ``alicevision/<version>`` in the tools cache on a native host).
ALICEVISION_VERSION = "3.3.0"


def _find_alicevision(cache: Path) -> Found | None:
    folder = _cached(cache, "alicevision/*")
    if folder is None or not (Path(folder) / "bin" / "aliceVision_globalSfM").is_file():
        return None
    return Found(ALICEVISION_VERSION, {"alicevision": folder})


#: ``motion.match``'s library version (``images/motion_library.json``'s ``version``).
MOTION_LIBRARY_VERSION = "1"


def _find_motion(cache: Path) -> Found | None:
    folder = _cached(cache, "motion/*")
    if folder is None or not all((Path(folder) / name).is_file() for name in ("library.npz", "index.json")):
        return None
    return Found(MOTION_LIBRARY_VERSION, {"motion": folder})


def _find_openvoice(cache: Path) -> Found | None:
    folder = _cached(cache, "openvoice/*")
    if folder is None or not all((Path(folder) / name).is_file() for name in OPENVOICE_FILES):
        return None
    return Found(OPENVOICE_REVISION[:8], {"openvoice": folder})


def _fetch_openvoice() -> Fetch:
    def install(part: Path) -> None:
        part.mkdir(parents=True)
        for name, sha256 in OPENVOICE_FILES.items():
            _download(f"https://huggingface.co/myshell-ai/OpenVoiceV2/resolve/{OPENVOICE_REVISION}/converter/{name}",
                      part / name, sha256)

    return Fetch("huggingface.co (myshell-ai/OpenVoiceV2)", 132, OPENVOICE_REVISION[:8], install)


def _find_blender_files(_cache: Path) -> Found | None:
    """Render Box's own Blender scripts beside the engine (``blender_files.py``): the pinned bytes, or in a tree that
    holds them itself (no pin), present."""
    try:
        pin = blender_files.load_pin()
        missing = blender_files.absent(pin=pin)
    except (blender_files.Refused, OSError, ValueError):
        return None
    if missing:
        return None
    return Found(((pin["commit"] or "")[:8] or "unpublished") if pin else "in tree",
                 {"blender-files": str(blender_files.ENGINE / blender_files.ENGINE_NEEDS[0])})


def _fetch_blender_files() -> Fetch | None:
    """The pinned commit's files from render-box-blender (GPL-3.0-or-later), written beside the engine's own files, where
    the Blender ops look for them; the cache folder keeps the receipt. None in a tree with no pin."""
    try:
        pin = blender_files.load_pin()
    except (blender_files.Refused, OSError, ValueError):
        return None
    if pin is None:
        return None

    def install(part: Path) -> None:
        part.mkdir(parents=True)
        try:
            written = blender_files.assemble("engine", blender_files.ENGINE, pin=pin, say=lambda _line: None)
        except blender_files.Refused as error:
            raise FetchFailed(str(error)) from None
        (part / "receipt.json").write_text(json.dumps({"pin": pin["commit"], "written": written}, indent=1))

    return Fetch(blender_files.where_from(pin), 1, (pin["commit"] or "")[:8] or "unpublished", install,
                 licence=pin.get("licence", blender_files.LICENCE))


def _find_bash(_cache: Path) -> Found | None:
    path = _which(("bash",), (r"C:\Program Files\Git\bin\bash.exe",) if WINDOWS else ("/bin/bash",))
    return None if path is None else Found(_version([path, "--version"], r"version (\S+)") or "unknown", {"bash": path})


PAGE_OPS = ("web.capture", "web.capture.gpu", "web.capture.join", "web.snapshot", "glsl.render", "lottie.render")
FFMPEG_OPS = ("video.character_reference", "audio.process", "audio.fx", "video.grade", "video.alpha", "video.gif", "video.stabilize", "audio.loudness", "audio.transcribe", "ffmpeg.run", "media.concat", "video.transition", "edit.export", "media.evidence", "media.join",
              "media.probe", "media.transcode", "media.verify", "media.fetch", "video.frames", "video.segment", "video.face_replace",
              "audio.clean", "audio.measure", "audio.separate", "audio.restore", "audio.isolate_voice", "audio.watermark", *PAGE_OPS,
              # the measures that decode media (worker/measure.py), and the GPU image's NVENC rows on its LGPL build
              "measure.cuts", "measure.remake", "measure.visual", "measure.text_match", "measure.audio_match",
              "ffmpeg.nvenc", "media.transcode.gpu")
ML_OPS = ("video.character_reference", "image.remove_background", "video.remove_background", "image.detect", "image.segment", "video.segment", "audio.voice_convert",
          # tool_run.py's verbs in the ML venv (ops_tools: _run("python.ml", ...)); audio.line_check reads whisper's
          # ggml-small.bin from the models folder this row provides
          "audio.dialogue_time", "audio.speaker_match", "audio.voice_consistency", "image.inpaint", "image.depth_layers", "image.camera_move", "video.inpaint", "video.depth",
          "measure.text_match", "measure.audio_match", "audio.line_check",
          # worker/watermark.py runs TrustMark's ONNX models on this venv's onnxruntime (weights pulled on demand)
          "image.watermark", "image.watermark_read",
          # measure.visual's lpips and dino lanes run LPIPS and DINOv2 on this venv's PyTorch (tool_run.PerceptualModels)
          "measure.visual",
          # video.flow_raft runs SEA-RAFT (code and weights under models/sea-raft-m) on this venv's PyTorch
          "video.flow_raft",
          # worker/music_read.py reads a song with this venv's librosa
          "music.beats", "music.sections",
          # worker/stem_split.py runs Demucs on this venv's PyTorch
          "audio.separate",
          # worker/calibrate.py runs GeoCalib on this venv's PyTorch, its weights pulled on demand (geocalib-pinhole)
          "image.calibrate",
          # worker/voice_isolate.py runs Inworld's voice isolator on this venv's PyTorch (weights pulled on demand)
          "audio.isolate_voice",
          # worker/audio_watermark.py runs AudioSeal on this venv's PyTorch (weights pulled on demand)
          "audio.watermark",
          # worker/speech_restore.py runs LavaSR v2 on this venv's PyTorch and torchaudio
          "audio.restore",
          # worker/match.py runs DISK and LightGlue through kornia on this venv's PyTorch (lightglue-disk)
          "image.match",
          # worker/words_align.py places known words on sound with wav2vec2-base-960h on this venv's PyTorch
          "audio.align",
          # worker/people_track.py runs rtmlib's detector and RTMW whole-body on this venv's ONNX Runtime
          "video.people_track",
          # worker/policy_export.py checks an exported policy in this venv's ONNX Runtime
          "policy.export")
#: The blender rows' ops: blender.render.gpu runs the same scene rule (blender_scene.py) on the GPU image's Blender.
BLENDER_OPS = ("blender.preview", "blender.render", "human.build", "previs.render", "matte.render", "motion.retarget",
               "blender.check", "blender.render.gpu",
               "rig.auto", "model.bake", "blender.lineart_svg", "face.shapes_from_template", "face.visemes", "cloth.drape",
               "model.sprite_sheet", "kit.isometric", "rig.build", "nodes.build", "rig.spring", "blender.rigid_drop", "volume.vdb")


def _hosted_only(_cache: Path) -> Found | None:
    """A row only the hosted Render Box's GPU image carries (the ML set, the simulators and Brush): no native host
    has it, so render setup lists it missing and its ops unavailable, never fetched."""
    return None


#: Where a hosted-only row's tools are, for its hint.
HOSTED_ONLY = ("it needs a GPU machine with its own image ({recipe}): this engine offers none, and the hosted Render Box "
               "has none today")
#: The one step that puts Blender on the open image (images/open/blender.sh), the reason its rows are unavailable on an
#: image whose Blender is not there yet.
BLENDER_ENABLE = ("this image carries no Blender yet: run {script} enable-blender (docker exec <container> {script} "
                  "enable-blender), then restart the engine")

TOOLS: tuple[Tool, ...] = (
    # The engine's own Python runs tool_run.py's standard-library verbs: the line check (with whisper.cpp), the story
    # compiler and the player (with Node).
    Tool("python", "Python", "3.12", "PSF-2.0", ("audio.line_check", "story.compile", "interactive.play", "audio.speak.cpu"), ("python",),
         _find_python),
    Tool("ffmpeg", "FFmpeg", "9.0", "LGPL-2.1+ (fetched on Linux and Windows; on macOS a GPL-3.0 build, on the "
         "person's yes); the person's own build otherwise", FFMPEG_OPS,
         ("ffmpeg", "ffprobe", "ffmpeg.lgpl"), _find_ffmpeg, _fetch_ffmpeg,
         {"macos": "brew install ffmpeg", "linux": "sudo apt install ffmpeg", "windows": "winget install Gyan.FFmpeg"}),
    Tool("blender", "Blender", BLENDER_VERSION, "GPL-3.0+", BLENDER_OPS, ("blender",),
         _find_blender, _fetch_blender, {"linux": "sudo apt install blender"}, first_use=BLENDER_ENABLE),
    # Our own scripts that run inside Blender: GPL-3.0-or-later, so they live in render-box-blender and are fetched
    # with Blender (``render setup --only blender`` takes this row too).
    Tool("blender-files", "Render Box's Blender scripts (render-box-blender)", "pinned", "GPL-3.0-or-later", BLENDER_OPS,
         ("blender-files",),
         _find_blender_files,
         _fetch_blender_files,
         {OS: "fetch them with render setup --only blender, or python3 render/blender_files.py engine in a checkout"}),
    Tool("chrome", "Chrome headless shell", "any", "LicenseRef-Chrome-for-Testing", (*PAGE_OPS, "web.pdf", "mermaid.render"),
         ("chrome",), _find_chrome, _fetch_chrome,
         {"linux": "sudo apt install chromium-headless-shell (Debian); a full Chrome or Chromium does not run the page ops "
                   "on Linux"}),
    Tool("node", "Node.js", NODE_VERSION, "MIT", (*PAGE_OPS, "web.pdf", "mermaid.render", "image.pixel_clean",
                                                 "story.compile", "interactive.play"), ("node",),
         _find_node, _fetch_node),
    Tool("hyperframes", "HyperFrames", HF_VERSION, "Apache-2.0", PAGE_OPS, ("hyperframes",), _find_hyperframes,
         _fetch_hyperframes, exact=True),
    Tool("mermaid", "mermaid-cli", MERMAID_VERSION, "MIT", ("mermaid.render",), ("mmdc", "mmdc.config"), _find_mermaid,
         _fetch_mermaid),
    Tool("vendor", "page libraries (three, Babylon.js, p5, p5.brush, D3, lottie-web, AntV Infographic, KAPLAY)", "pins", "MIT / Apache-2.0 / LGPL-2.1 / ISC",
         ("glsl.render", "lottie.render", "web.capture", "web.capture.gpu", "web.snapshot"), ("vendor",), _find_vendor, _fetch_vendor),
    Tool("glslang", "glslang", "16.6.0", "BSD-3-Clause", ("glsl.render",), ("glslang",), _find_glslang, _fetch_glslang,
         {"macos": "brew install glslang", "linux": "sudo apt install glslang-tools"}),
    Tool("typst", "Typst", TYPST_VERSION, "Apache-2.0", ("typst.compile",), ("typst",),
         _find_single("typst", "typst", r"typst (\S+)"), _fetch_typst),
    Tool("fonts", "DejaVu fonts", "2.37", "Bitstream-Vera", ("typst.compile", "media.concat", "media.evidence"),
         ("fonts", "caption-font"), _find_fonts, _fetch_fonts),
    Tool("resvg", "resvg", RESVG_VERSION, "Apache-2.0 OR MIT", ("svg.render",), ("resvg",),
         _find_single("resvg", "resvg", r"(\d+\.\d+\.\d+)"), _fetch_resvg),
    Tool("rsvg-convert", "librsvg (svg.render to PDF)", "any", "LGPL-2.1+", (), ("rsvg-convert",),
         _find_single("rsvg-convert", "rsvg-convert", r"version (\S+)"),
         hint={"macos": "brew install librsvg", "linux": "sudo apt install librsvg2-bin"}),
    Tool("d2", "D2", D2_VERSION, "MPL-2.0", ("d2.render",), ("d2",), _find_single("d2", "d2", r"v(\S+)"), _fetch_d2),
    Tool("gifsicle", "gifsicle (video.gif's max_kb, run as its own program)", "any", "GPL-2.0", ("video.gif",),
         ("gifsicle",), _find_single("gifsicle", "gifsicle", r"Gifsicle (\S+)"),
         hint={"macos": "brew install gifsicle", "linux": "sudo apt install gifsicle"}),
    Tool("graphviz", "Graphviz", "any", "EPL-1.0", ("graphviz.render",), ("dot",), _find_dot,
         hint={"macos": "brew install graphviz", "linux": "sudo apt install graphviz",
               "windows": "winget install Graphviz.Graphviz"}),
    Tool("vips", "libvips", "8", "LGPL-2.1+", ("image.convert", "web.pdf"), ("vips", "vipsthumbnail"), _find_vips,
         _fetch_vips, {"macos": "brew install vips", "linux": "sudo apt install libvips-tools"}),
    Tool("whisper", "whisper.cpp", "v1.9.5", "MIT", ("audio.transcribe", "audio.line_check", "video.character_reference"), ("whisper", "whisper-server"),
         _find_whisper, hint={"macos": "brew install whisper-cpp",
                              "linux": "build whisper.cpp v1.9.5 (no release binaries) or use the Docker image",
                              "windows": "build whisper.cpp v1.9.5 (no release binaries) or use the Docker image"}),
    Tool("whisper-model", "whisper model ggml-small.bin", "5359861c", "MIT", ("audio.transcribe", "video.character_reference"), ("whisper-model",),
         _find_whisper_model, _fetch_whisper_model),
    Tool("python.gfx", "graphics Python (numpy, Pillow, matplotlib, vtracer, sgp4, qrcode)", "pins", "BSD-3 / HPND / Matplotlib / MIT",
         ("image.sheet", "image.qrcode", "image.edit", "image.cutout", "image.pixel_clean", "image.print_export", "image.print_sheet", "image.die_cut", "comic.balloons", "image.watercolour", "image.cel_ink", "image.perspective", "motion.spring", "puppet.from_layers", "image.dither", "image.palette_lut", "sprite.pack", "font.bitmap", "font.msdf", "sprite.tilemap", "sprite.slices", "procgen.room", "procgen.terrain", "procgen.blocks", "measure.grain", "image.streamlines", "image.torn_edge", "puppet.export", "measure.printability", "robot.fetch", "robot.check", "robot.convert", "export.ros2", "measure.mechanism", "cad.drawing", "sprite.flipbook", "measure.chart_truth", "measure.playtest", "measure.tokens", "measure.slides", "image.palette_lock", "splat.camera_path", "splat.animate", "splat.proxy", "image.paint", "svg.trace", "media.evidence", "sandbox.run", "color.ocio_lut", "interactive.bots", "slides.write", "image.film_look", "image.hatch", "image.boil", "image.datamosh", "measure.grade", "report.build", "notebook.grade", "physics.compose", "task.check", "contact.drake", "robot.place", "robot.move", "robot.walk", "robot.pose", "physics.assemble", "measure.odometry", "fmu.run", "physics.keys", "media.credentials", "audio.stretch",
          "audio.clean", "audio.measure", "motion.match", "motion.layer", "motion.gesture", "measure.gesture", "face.expression", "puppet.render", "crowd.run", "orbit.run", "mesh.fracture", "structure.collapse", "heat.grid", "line.flow", "measure.dynamics", "track.ground", "orbit.transfer", "orbit.tle", "mjcf.conveyor", "measure.clearance", "fracture.crack", "mesh.explode", "thermal.register", "cloth.sim", "particles.cpu", "waves.solve", "tactile.patch", "fluid.sph", "softbody.mpm", "points.grid", "board.from_previs",
          "material.synth", "measure.replay", "measure.motion", "measure.cuts", "measure.layout",
          "measure.trace", "image.shadow_threshold", "motion.step", "video.point_track", "svg.strokes", "svg.simplify", "image.camera_pose", "image.png_shrink",
          "video.steady_style", "image.ink_flow", "image.anime_fx", "mesh.volume", "fem.solve", "flow.lbm", "structure.frame", "mesh.from_cad", "fea.solve", "fea.view", "mesh.flex", "mesh.from_depth",
          "crowd.flow", "dataset.render", "demo.generate", "labels.points", "nav.map", "plan.motion", "policy.chunks",
          "rl.train", "vehicle.run", "svg.morph", "mesh.skin_transfer", "assembly.mjcf", "terrain.track", "fit.actuator", "ik.coupled"), ("python.gfx",),
         _find_venv("gfx", "python.gfx", "import numpy, PIL, matplotlib, vtracer; print(numpy.__version__)"),
         _fetch_venv(GFX_PINS, "1", 150)),
    Tool("mypaint-strokes", "libmypaint painter (image.mypaint, compiled from worker/mypaint_strokes.c)", "1.6",
         "ISC (libmypaint) / CC0-1.0 (brushes)", ("image.mypaint",), ("mypaint-strokes",),
         _find_mypaint,
         hint={OS: "use the Docker image, which compiles it against libmypaint-dev (images/render_cpu.sh)"}),
    Tool("tony-lut", "Tony McMapface LUT (image.tonemap)", TONY_COMMIT[:8], "MIT OR Apache-2.0", ("image.tonemap",),
         ("tony-lut",), _find_tony, _fetch_tony),
    Tool("marp", "Marp CLI (slides.marp, printed by the record's Chrome)", "4.5.1", "MIT", ("slides.marp",), ("marp",),
         _find_single("marp", "marp", r"marp-cli v(\S+)"),
         hint={"macos": "npm install -g @marp-team/marp-cli@4.5.1", "linux": "npm install -g @marp-team/marp-cli@4.5.1"}),
    Tool("vhs", "VHS terminal recorder (terminal.record, with ttyd and the record's Chrome)", "2.0.0", "MIT",
         ("terminal.record",), ("vhs", "ttyd"), _find_vhs,
         hint={OS: "use the Docker image, which installs VHS 2.0.0 and ttyd (images/render_cpu.sh)"},
         image_arches=("amd64",), image_absent="VHS is pinned for linux/amd64 only"),
    Tool("python.matchering", "Matchering 2 in its own Python (audio.master_match, run as its own program)", "2.0.6",
         "GPL-3.0", ("audio.master_match",), ("python.matchering",),
         _find_venv("matchering", "python.matchering", "import matchering; print(matchering.__version__)")),
    Tool("python.cad", "CAD Python (build123d on OCCT, F3D)", "0.14.0",
         "Apache-2.0 (build123d, OCP) / LGPL-2.1 with exception (OCCT) / BSD-3-Clause (F3D, VTK)",
         ("cad.build", "model.preview"), ("python.cad",),
         _find_venv("cad", "python.cad", "import build123d, f3d; print(build123d.__version__)"), _fetch_cad,
         {"linux": "F3D's wheel needs Linux x86_64 with OpenSSL 3.2 or later (Ubuntu 24.04 has 3.0): use the Docker "
                   "image, which carries the CAD Python at /opt/tools/cad"}),
    Tool("pynite", "PyNite frame solver in the graphics Python (structure.frame)", "3.3.0", "MIT", ("structure.frame",),
         ("pynite",),
         _find_venv("gfx", "pynite", "import importlib.metadata, Pynite; print(importlib.metadata.version('PyNiteFEA'))"),
         hint={OS: "install PyNiteFEA==3.3.0 into the graphics Python that render setup made, or use the Docker image, "
                   "which carries it in /opt/tools/gfx"}),
    Tool("gmsh", "Gmsh mesher (mesh.from_cad, run as its own program)", "4.15.2", "GPL-2.0-or-later", ("mesh.from_cad",),
         ("gmsh",), _find_single("gmsh", "gmsh", r"(4\.\d+\.\d+)"),
         hint={OS: "pip install gmsh==4.15.2 in an environment of its own (Gmsh 5 is declared AGPL), or use the amd64 "
                   "Docker image"},
         image_arches=("amd64",), image_absent="Gmsh 4.15.2 has no Linux arm64 wheel"),
    Tool("ccx", "CalculiX solver (fea.solve, run as its own program)", "2.21", "GPL-2.0-or-later", ("fea.solve",),
         ("ccx",), _find_ccx,
         hint={"linux": "sudo apt install calculix-ccx", "macos": "use the Docker image, which carries CalculiX",
               "windows": "use the Docker image, which carries CalculiX"}),
    Tool("python.filmlut", "film LUT and numba Python (spectral_film_lut, softbody.mpm)", FILMLUT_VERSION, "MIT / BSD-2-Clause",
         ("color.film_lut", "softbody.mpm"), ("python.filmlut",),
         _find_venv("filmlut", "python.filmlut", "import spectral_film_lut, numba; print('0.18.14')"),
         hint={OS: "use the Docker image, which carries spectral_film_lut at /opt/tools/filmlut (installed without its "
                   "GUI requirements)"}),
    Tool("python.chem", "chemistry Python (RDKit, ASE, PySCF, Cantera, pymatgen, PoseBusters)", "2026.9.3",
         "BSD-3-Clause (RDKit, Cantera, PoseBusters) / Apache-2.0 (PySCF, SELFIES) / MIT (pymatgen, spyrmsd) / "
         "LGPL (ASE, MDAnalysis, tblite)",
         ("chem.run", "chem.measure"), ("python.chem",),
         _find_venv("chem", "python.chem", "import rdkit, ase, pyscf, cantera; print(rdkit.__version__)"),
         _fetch_venv(chem_pins(), "2026.9.3", 900)),
    # The physics family's needs inside interpreters other rows provide: each row's key names the need, its path is that
    # interpreter, and its probe imports what the ops load, so a native host without them lists the ops unavailable
    # instead of failing the call. The render image carries all three (images/render_cpu.sh), gated by its labels.
    Tool("mujoco", "MuJoCo C's Python bindings in the graphics Python", "4.1.0", "Apache-2.0",
         ("physics.run", "physics.measure", "physics.control", "physics.fit", "measure.trajectory", "env.rollout", "policy.train",
          "sensor.simulate", "dataset.labels", "physics.optimize", "measure.convergence",
          "demo.generate", "rl.train", "dataset.render", "policy.chunks", "labels.points", "task.check", "robot.place",
          "robot.move", "structure.collapse"),
         ("mujoco",),
         _find_venv("gfx", "mujoco", "import mujoco; print(mujoco.__version__)"),
         hint={OS: "install mujoco==4.1.0 into the graphics Python that render setup made, or use the Docker image, which "
                   "carries it in /opt/tools/gfx"}),
    Tool("poselib", "PoseLib in the graphics Python (image.camera_pose)", "2.0.5", "BSD-3-Clause", ("image.camera_pose",),
         ("poselib",),
         _find_venv("gfx", "poselib", "import importlib.metadata, poselib; print(importlib.metadata.version('poselib'))"),
         hint={OS: "install poselib==2.0.5 into the graphics Python that render setup made where PyPI has a wheel for this "
                   "host, or use the amd64 Docker image, which carries it in /opt/tools/gfx"},
         image_arches=("amd64",),
         image_absent=("this arm64 image carries no PoseLib 2.0.5: the release has no Linux arm64 wheel, so "
                       "image.camera_pose needs an amd64 engine")),
    Tool("splishsplash", "SPlisHSPlasH in the graphics Python (fluid.sph)", "3.0.0", "MIT", ("fluid.sph",), ("splishsplash",),
         _find_venv("gfx", "splishsplash", "import importlib.metadata as m; print(m.version('pysplishsplash'))"),
         hint={OS: "install pysplishsplash==3.0.0 into the graphics Python that render setup made where PyPI has a wheel for "
                   "this host, or use the amd64 Docker image, which carries it in /opt/tools/gfx"},
         image_arches=("amd64",),
         image_absent=("this arm64 image carries no SPlisHSPlasH 3.0.0: the release has no Linux arm64 wheel, so "
                       "fluid.sph needs an amd64 engine")),
    Tool("physics-libs", "mesh.collision's and measure.mesh_match's libraries in the graphics Python (CoACD, manifold3d, "
         "trimesh, rtree, SciPy, NetworkX)", "pins", "MIT / Apache-2.0 / BSD-3-Clause",
         ("mesh.collision", "mesh.collision_set", "measure.mesh_match"), ("physics-libs",),
         _find_venv("gfx", "physics-libs", "import coacd, manifold3d, trimesh, rtree, scipy, networkx; "
                    "print(coacd.__version__)"),
         hint={OS: "use the Docker image, which carries them in /opt/tools/gfx (images/render_cpu.sh's mesh.collision "
                   "rows name each version)"}),
    Tool("real2sim-libs", "Real2Sim's libraries in the vision Python (Open3D, OpenCV, scikit-image, OpenEXR)", "pins",
         "MIT / Apache-2.0 / BSD-3-Clause", ("real2sim.reconstruct", "video.tag_poses", "real2sim.fit_pose", "real2sim.fit_light",
                                             "measure.xray", "real2sim.mjcf"), ("real2sim-libs",),
         _find_venv("vision", "real2sim-libs", "import open3d, cv2, skimage, OpenEXR; print(open3d.__version__)"),
         hint={OS: "use the Docker image, which carries them in /opt/tools/venv (images/render_cpu.sh's real2sim rows "
                   "name each version)"}),
    Tool("python.manim", "Manim Python", "0.22.1", "MIT", ("manim.render",), ("python.manim",),
         _find_venv("manim", "python.manim", "import manim; print(manim.__version__)"), _fetch_manim,
         {"macos": "brew install cairo pango pkg-config, then render setup --only python.manim",
          "linux": "sudo apt install pkg-config libpango1.0-dev libcairo2-dev (Debian, Ubuntu), then render setup "
                   "--only python.manim"}),
    Tool("python.ml", "ML Python and its weights", "pins", "BSD-3 / Apache-2.0 / MIT", ML_OPS, ("python.ml", "models"),
         _find_ml, hint={OS: "use the Docker image, which carries PyTorch, rembg, SAM 2.1 and their weights"}),
    Tool("python.vision", "vision Python (numpy, Pillow, MediaPipe) and the Face Landmarker model", "pins",
         "BSD-3 / HPND / Apache-2.0", ("video.face_replace", "face.readback", "video.character_reference", "video.pose_track", "face.head_fit", "video.planar_track", "video.corner_pin", "video.hand_check", "video.reframe", "measure.remake", "edit.export", *SOUND_OPS,
                                       "audio.adr", "score.from_cuts", "video.face_match", "liquid.surface",
                                       "log.read", "log.write", "dataset.read", "data.read", "filter.state", "export.fmu"),
         ("python.vision", "face-landmarker"),
         _find_vision, _fetch_vision),
    Tool("mpfb", "MPFB2 and the MakeHuman CC0 assets with the faceunits01 targets", MPFB_VERSION,
         "GPL-3.0-or-later (MPFB2) / CC0-1.0 (assets)", ("human.build",), ("mpfb",), _find_mpfb,
         hint={OS: "use the Docker image, which carries MPFB2 and the MakeHuman assets at /opt/tools/mpfb"}),
    # No ops: blender.render runs without it, and a call that names molecules refuses NOT_IN_IMAGE by name.
    Tool("molnodes", "Molecular Nodes (blender.render's molecules)", MOLNODES_VERSION, "GPL-3.0-or-later", (),
         ("molnodes",), _find_molnodes,
         hint={OS: "install molecularnodes-520.3.0 with blender --command extension install-file -r user_default -e "
                   "<zip> under BLENDER_USER_RESOURCES=<tools cache>/molnodes/520.3.0, or use the Docker image, which "
                   "carries it at /opt/tools/molnodes"}),
    # motion.match's library: library.npz and index.json, built from the pinned CC0 and CMU clips by
    # worker/motion_library.py (the image's /opt/tools/motion; motion/* in the tools cache on a native host). A
    # motion.retarget from strips reads it too, and refuses NOT_IN_IMAGE without it; from a source it does not need it.
    Tool("motion", "the open motion library (Universal Animation Library 1 and 2, CMU motion capture)", MOTION_LIBRARY_VERSION,
         "CC0-1.0 / CMU mocap terms", ("motion.match",), ("motion",), _find_motion,
         hint={OS: "use the Docker image, which carries the library at /opt/tools/motion, or build it with "
                   "worker/motion_library.py build images/motion_library.json <downloads> <tools cache>/motion/1"}),
    # No ops on either: story.compile runs without inkjs (its ink check is then not_applicable) and interactive.play
    # plays web builds without them; a call that needs one refuses NOT_IN_IMAGE by name.
    Tool("style-dictionary", "Style Dictionary", STYLE_DICTIONARY_VERSION, "Apache-2.0", ("tokens.build",),
         ("style-dictionary",), _find_style_dictionary, _fetch_style_dictionary),
    Tool("inkjs", "inkjs (story.compile's ink check, interactive.play's ink stories)", INKJS_VERSION, "MIT", (),
         ("inkjs",), _find_inkjs, _fetch_inkjs),
    Tool("xprite", "@xprite/pixelate (image.pixel_clean)", XPRITE_VERSION, "MIT", ("image.pixel_clean",), ("xprite",),
         _find_xprite, _fetch_xprite),
    Tool("msdfgen", "msdfgen, multi-channel signed distance fields (font.msdf)", MSDFGEN_VERSION, "MIT", ("font.msdf",),
         ("msdfgen",), _find_single("msdfgen", "msdfgen", r"v(\d+\.\d+(?:\.\d+)?)"),
         hint={OS: "build msdfgen 1.13.1 with MSDFGEN_USE_VCPKG, MSDFGEN_USE_SKIA and SVG off and put msdfgen on PATH, "
                   "or use an image built with the build-28 tools, which carries it at /opt/tools/bin/msdfgen"}),
    Tool("godot", "Godot 4 headless (interactive.play's Godot games)", "4.7.2", "MIT", (), ("godot",),
         _find_single("godot", "godot", r"(\d+\.\d+(?:\.\d+)?)\.stable"),
         hint={OS: "install Godot 4.7 from godotengine.org and put godot on PATH, or use an image built with the second "
                   "tool wave, which carries it at /opt/tools/bin/godot"}),
    # The sound and music programs (worker/sound_music.py), each its own program. No ops on FluidSynth or sfizz:
    # music.render needs one of them for each instrument kind a region names, and refuses the other kind by name.
    Tool("fluidsynth", "FluidSynth and a General MIDI soundfont (music.render's gm: and sf: instruments)", "any",
         "LGPL-2.1+ (its own program) / MuseScore General MIT", (), ("fluidsynth", "soundfont.gm"), _find_fluidsynth,
         hint={"macos": "brew install fluid-synth, and set RENDER_SOUNDFONT to a General MIDI .sf2 or .sf3",
               "linux": "sudo apt install fluidsynth musescore-general-soundfont"}),
    Tool("sfizz", "sfizz_render and the open instruments (music.render's sfz: and lib: instruments)", "1.2.3",
         "BSD-2-Clause / instruments CC0-1.0", (), ("sfizz_render", "instruments"), _find_sfizz,
         hint={OS: "build sfizz 1.2.3 with SFIZZ_RENDER on, or use the Docker image, which carries it and the instruments"}),
    Tool("puredata", "Pure Data vanilla (sound.patch)", "0.55", "BSD-3-Clause", ("sound.patch",), ("pd",), _find_pd,
         hint={"macos": "brew install --cask pd", "linux": "sudo apt install --no-install-recommends puredata-core"}),
    # No ops on either: music.render's other instrument kinds and sound.spatial's model HRTF run without them, and each
    # refuses only its own input kind (surge:, hrtf sadie_kemar) by name.
    Tool("surge", "Surge XT's Python binding surgepy (music.render's surge: instruments)", "1.3.4",
         "GPL-3.0-or-later (its own program)", (), ("surgepy",), _find_surge,
         hint={OS: "build Surge XT release_xt_1.3.4's surgepy target and set RENDER_SURGEPY to its folder, or use the "
                   "Docker image, which carries it at /opt/tools/surge"}),
    Tool("sadie", "SADIE II KEMAR (D2) 48 kHz HRIRs (sound.spatial's hrtf sadie_kemar)", "D2", "Apache-2.0", (),
         ("hrtf",), _find_hrtf,
         hint={OS: "put D2_48K_24bit_256tap_FIR_SOFA.sofa from Zenodo record 12092466 as sadie_d2_48k.sofa in a folder "
                   "and set RENDER_HRTF to it, or use the Docker image, which carries it at /opt/tools/hrtf"}),
    Tool("openvoice", "OpenVoice V2 converter weights", OPENVOICE_REVISION[:8], "MIT", ("audio.voice_convert",),
         ("openvoice",), _find_openvoice, _fetch_openvoice),
    # No ops: audio.clean stays available without deep-filter, since its FFmpeg methods need only FFmpeg and
    # python.gfx. The call builder (ops_tools.clean_command) and the verb (tool_run.verb_clean) refuse only method
    # deepfilternet3, NOT_IN_IMAGE, naming the FFmpeg methods instead.
    Tool("deep-filter", "DeepFilterNet deep-filter (audio.clean's default method)", DEEPFILTER_VERSION,
         "MIT OR Apache-2.0", (), ("deep-filter",), _find_deepfilter, _fetch_deepfilter,
         {"macos": DEEPFILTER_HINT, "windows": DEEPFILTER_HINT, "linux": DEEPFILTER_HINT},
         image_arches=("amd64",),
         image_absent=(f"this arm64 image carries no DeepFilterNet deep-filter {DEEPFILTER_VERSION}: the release has an "
                       f"aarch64-unknown-linux-gnu build, but its bytes are not pinned yet, so the image does not "
                       "install it; audio.clean's method deepfilternet3 needs an amd64 engine, and its FFmpeg methods "
                       "run here")),
    Tool("alicevision", "AliceVision (video.camera_solve)", ALICEVISION_VERSION, "MPL-2.0", ("video.camera_solve",),
         ("alicevision",), _find_alicevision,
         hint={OS: f"on Linux amd64, unpack AliceVision-{ALICEVISION_VERSION}-Linux.tar.gz from github.com/alicevision/"
                   f"AliceVision/releases and put its aliceVision folder at <tools cache>/alicevision/"
                   f"{ALICEVISION_VERSION}, or use the Docker image, which carries it at /opt/tools/alicevision"},
         image_arches=("amd64",),
         image_absent=(f"this arm64 image carries no AliceVision {ALICEVISION_VERSION}: its release is built for "
                       "x86_64 Linux only, so video.camera_solve needs an amd64 engine")),
    Tool("bash", "bash (sandbox.run's bash runtime)", "any", "GPL-3.0+", (), ("bash",), _find_bash,
         hint={"windows": "install Git for Windows (Git Bash)"}),
    # The hosted image's GPU rows (images/render_ml.sh, images/render_gpu.sh): no native host carries them, so each row's
    # find is _hosted_only and its ops are unavailable here with the row's hint. On an image record the gate is
    # protocol.ML_SET_ABSENT and ops.GPU_SET_OPS, by the interpreter each names, so these rows change nothing there.
    Tool("ml-set", "the ML set (worker/ml_media.py's Python: PyTorch 2.14.1 with CUDA 13.0, SeedVR2, Depth Anything 3, "
         "LivePortrait and MoCapAnything V2's code)", "pins",
         "each model's own licence (docs/ml-models.md); PyTorch's CUDA wheels under NVIDIA's licences",
         (*ops.ML_SET_OPS, *ops.ML_WEIGHT_OPS, "splat.train"), ("python.mlg", "seedvr2", "da3", "liveportrait", "mocap", "latentsync"), _hosted_only,
         hint={OS: HOSTED_ONLY.format(recipe="images/render_ml.sh")}),
    Tool("gpu-sim", "the GPU image's simulation Python (Warp 1.20.0, MuJoCo Warp 4.1, MJX on JAX 0.12.1, Newton 1.8.0)",
         "1.20.0", "Apache-2.0", ("physics.batch", "particles.batch", "hair.batch"), ("python.gpusim",), _hosted_only,
         hint={OS: HOSTED_ONLY.format(recipe="images/render_gpu.sh")}),
    Tool("gpu-chem", "chem.batch's engines (OpenMM 8.6.1 on CUDA 13.0; MACE: mace-torch 0.3.17 with TorchSim 0.7.0 and "
         "the MACE-MPA-0 medium weights)", "8.6.1", "MIT and LGPL-3.0 (OpenMM) / MIT (mace-torch, TorchSim, MACE-MPA-0)",
         ("chem.batch",), ("python.openmm", "python.mace"), _hosted_only,
         hint={OS: HOSTED_ONLY.format(recipe="images/render_gpu.sh")}),
    Tool("brush", "Brush (splat.train's trainer, on the GPU image's Vulkan driver)", "0.3.0", "Apache-2.0",
         ("splat.train",), ("brush",), _hosted_only, hint={OS: HOSTED_ONLY.format(recipe="images/render_gpu.sh")}),
)
BY_NAME = {tool.name: tool for tool in TOOLS}
#: Rows ``--only`` takes along with another, and whose missing ops name that one's command: Blender and the scripts it
#: runs are one step for a person.
WITH = {"blender": ("blender-files",)}
WITH_OF = {extra: name for name, extras in WITH.items() for extra in extras}


# -- resolving and the record --------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Result:
    """A tool as resolved on this host: ``found`` (None when missing), ``origin`` (found, fetched or missing) and why
    a found version does not count (``note``)."""

    tool: Tool
    found: Found | None
    origin: str
    note: str | None = None


def resolve(cache: Path) -> dict[str, Result]:
    """Every tool of ``TOOLS`` on this host, cache first; never fetches."""
    results = {}
    for tool in TOOLS:
        found = tool.find(cache)
        if found is not None and tool.exact and found.version != tool.need:
            results[tool.name] = Result(tool, None, "missing", f"found {found.version}; the engine needs exactly {tool.need}")
            continue
        under = found is not None and any(Path(p).is_relative_to(cache) for p in found.paths.values())
        results[tool.name] = Result(tool, found, "missing" if found is None else "fetched" if under else "found")
    return results


def _encoders(ffmpeg: str) -> list[str]:
    text = _output([ffmpeg, "-hide_banner", "-encoders"]).split("------", 1)[-1]
    return sorted({m.group(1) for m in re.finditer(r"^\s*[VAS][A-Z.]{5}\s+(\S+)", text, re.M)})


def write_record(path: Path, results: Mapping[str, Result]) -> dict[str, Any]:
    """The host's ``IMAGE.json`` at ``path``, the document the image's recipe writes (``image_id``, ``env``,
    ``versions`` with FFmpeg's configuration and encoders) plus ``tools``; also mermaid-cli's ``puppeteer.json``
    pointing at the Chrome found. Returns the record."""
    paths = {key: p for r in results.values() if r.found for key, p in r.found.paths.items()}
    versions: dict[str, Any] = {name: r.found.version for name, r in results.items() if r.found}
    if "ffmpeg" in paths:
        text = _output([paths["ffmpeg"], "-hide_banner", "-version"])
        versions["ffmpeg"] = text.splitlines()[0] if text else None
        config = re.search(r"^configuration: (.*)$", text, re.M)
        versions["ffmpeg_config"] = config.group(1) if config else ""
        versions["ffmpeg_encoders"] = _encoders(paths["ffmpeg"])
    folders = [str(Path(paths[k]).parent) for k in ("node", "ffmpeg", "typst", "resvg", "dot", "vips", "glslang",
                                                    "whisper", "rsvg-convert") if k in paths]
    env = {"PATH": os.pathsep.join(dict.fromkeys([*folders, *os.environ.get("PATH", "").split(os.pathsep)])),
           "TZ": "UTC", "HYPERFRAMES_NO_TELEMETRY": "1", "HYPERFRAMES_NO_UPDATE_CHECK": "1", "PUPPETEER_SKIP_DOWNLOAD": "1"}
    if WINDOWS:
        env.update({k: os.environ[k] for k in ("SYSTEMROOT", "WINDIR", "PATHEXT", "COMSPEC") if k in os.environ})
    if "chrome" in paths:
        env.update(dict.fromkeys(("CHROME", "HYPERFRAMES_BROWSER_PATH", "PRODUCER_HEADLESS_SHELL_PATH",
                                  "PUPPETEER_EXECUTABLE_PATH"), paths["chrome"]))
    if "hyperframes" in paths:
        env["HF"] = str(Path(paths["hyperframes"]).parent / ".bin" / ("hyperframes.cmd" if WINDOWS else "hyperframes"))
    if "ffmpeg" in paths:
        env.update({"HYPERFRAMES_FFMPEG_PATH": paths["ffmpeg"], "HYPERFRAMES_FFPROBE_PATH": paths["ffprobe"]})
    if "whisper" in paths:
        env["HYPERFRAMES_WHISPER_PATH"] = paths["whisper"]
    if "whisper-model" in paths:
        env["VK_WHISPER_MODEL"] = paths["whisper-model"]
    if "mmdc.config" in paths and "chrome" in paths:
        # natively Chrome keeps its own sandbox (only the image's config, render_cpu.sh, runs it without one)
        Path(paths["mmdc.config"]).write_text(json.dumps({"executablePath": paths["chrome"], "headless": "shell",
                                                          "args": ["--disable-gpu"]}))
    tools = {name: {"path": next(iter(r.found.paths.values())) if r.found else None,
                    "paths": dict(r.found.paths) if r.found else {}, "version": r.found.version if r.found else None,
                    "origin": r.origin, "ops": list(r.tool.ops), **({"note": r.note} if r.note else {})}
             for name, r in results.items()}
    stamp = hashlib.sha256(json.dumps(sorted((k, p, versions.get(k)) for k, p in paths.items())).encode()).hexdigest()
    record = {"name": NATIVE, "image_id": f"{NATIVE}-{stamp[:32]}", "os": OS, "arch": ARCH, "env": env,
              "versions": versions, "tools": tools}
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(f".{path.name}.part")
    part.write_text(json.dumps(record, indent=2, sort_keys=True))
    os.replace(part, path)
    return record


def host_tools(report: Mapping[str, Any]) -> list[dict[str, Any]] | None:
    """The host block's ``tools`` (name, version, path, origin) from a native record; None for an image's record."""
    tools = report.get("tools")
    if not isinstance(tools, Mapping):
        return None
    return [{"name": name, "version": entry.get("version"), "path": entry.get("path"), "origin": entry.get("origin")}
            for name, entry in tools.items()]


def _fix(tool: Tool) -> str:
    """The one command (or package line) that adds ``tool`` on this host."""
    if tool.fetch() is not None:
        return f'run "render setup --only {WITH_OF.get(tool.name, tool.name)}"'
    return tool.hint.get(OS) or "render setup cannot fetch it on this OS"


def unavailable(table: Mapping[str, ops.OpSpec], report: Mapping[str, Any], shm_mib: int | None) -> dict[str, str]:
    """``{op: reason}`` for the ops of ``table`` this host cannot run, each reason naming what is missing and the one
    step that adds it:

    - Chrome's rows (``ops.BROWSER_OPS``) under a ``/dev/shm`` smaller than ``ops.BROWSER_SHM_MIB`` (``shm_mib`` is
      None where the host has no such limit: macOS, Windows);
    - on a native record (one with ``tools``), each op whose tool is missing or no longer on disk;
    - on an image's record, the tools the image adds at first use (Blender) while they are not there yet, and the
      tools its architecture's build does not carry (``Tool.image_arches``; deep-filter among them names no
      op, because only one method of ``audio.clean`` needs it);
    - the rows that need a GPL-only FFmpeg filter where the record shows an FFmpeg built without ``--enable-gpl``;
    - the ML set's rows (``ops.ML_SET_OPS``) on a record without its interpreter, and the GPU simulation rows
      (``ops.GPU_SET_OPS``: ``physics.batch``, ``particles.batch``, ``chem.batch``) on one without the interpreter each
      names."""
    out: dict[str, str] = {}
    if shm_mib is not None and shm_mib < ops.BROWSER_SHM_MIB:
        why = (f"Chrome needs a {ops.BROWSER_SHM_MIB} MiB /dev/shm and this host has {shm_mib} MiB: start the engine "
               "with --shm-size=2g")
        out.update({name: why for name in ops.BROWSER_OPS if name in table})
    native = isinstance(report.get("tools"), Mapping)
    paths = image_carries(report)["tools"]
    for tool in TOOLS:
        if native:
            if all(paths.get(key) and os.path.exists(paths[key]) for key in tool.keys):
                continue
            reason = f"{tool.label} {tool.need}: {_fix(tool)}"
        elif tool.first_use is not None:
            if all(_usable(paths[key]) for key in tool.keys):
                continue
            reason = tool.first_use.format(script=Path(paths[tool.keys[0]]).parent.parent / "blender.sh")
        elif tool.image_arches and report.get("arch") and report.get("arch") not in tool.image_arches:
            reason = f"{tool.image_absent}"
        else:
            continue
        for name in tool.ops:
            if name in table:
                out.setdefault(name, f"{name} needs {reason}" if native else reason)
    if ops.lacks_gpl_ffmpeg(report):
        out.update({name: f"{name} needs FFmpeg's {gpl_filter} filter, which is GPL, and this image's FFmpeg is built "
                          "without --enable-gpl" for name, gpl_filter in ops.GPL_FFMPEG_OPS.items() if name in table})
    if not paths.get("python.mlg"):
        out.update({name: ML_SET_ABSENT for name in (*ops.ML_SET_OPS, *ops.ML_WEIGHT_OPS) if name in table})
    out.update({name: why for name, (key, why) in ops.GPU_SET_OPS.items() if name in table and not paths.get(key)})
    return out


# -- render setup --------------------------------------------------------------------------------------------------

def _load(path: Path) -> dict[str, Any]:
    try:
        doc = json.loads(path.read_text())
    except (OSError, ValueError):
        doc = {}
    return {"version": 1, "declined": sorted(set(doc.get("declined") or ())), "fetched": dict(doc.get("fetched") or {})}


def _save(path: Path, doc: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(f".{path.name}.part")
    part.write_text(json.dumps(doc, indent=2, sort_keys=True))
    os.replace(part, path)


def fetch(tool: Tool, plan: Fetch, cache: Path) -> Path:
    """``tool`` into ``<cache>/<name>/<version>``: filled in a ``.part-`` folder under one lock per tool, then renamed
    into place; a failure removes the part and raises ``FetchFailed``."""
    cache.mkdir(parents=True, exist_ok=True)
    final = cache / ("venvs/" + tool.name.split(".", 1)[1] if tool.name.startswith("python.") else tool.name) / plan.version
    with open(cache / f".lock-{tool.name}", "a") as held:
        processes.lock(held)
        part = Path(tempfile.mkdtemp(prefix=f".part-{tool.name}-", dir=cache))
        shutil.rmtree(part)
        try:
            plan.install(part)
            final.parent.mkdir(parents=True, exist_ok=True)
            shutil.rmtree(final, ignore_errors=True)
            os.replace(part, final)
        except BaseException:
            shutil.rmtree(part, ignore_errors=True)
            raise
    return final


def _row(result: Result) -> dict[str, Any]:
    tool, plan = result.tool, result.tool.fetch() if result.found is None else None
    return {"name": tool.name, "version": result.found.version if result.found else None, "min": tool.need,
            "exact": tool.exact, "status": result.origin,
            "path": next(iter(result.found.paths.values())) if result.found else None, "origin": result.origin,
            "licence": (plan and plan.licence) or tool.licence, "ops": list(tool.ops),
            "fetch": None if plan is None else {"source": plan.source, "megabytes": plan.size, "version": plan.version,
                                                "licence": plan.licence or tool.licence},
            "hint": None if result.found else (result.note or _fix(tool))}


def _table(results: Mapping[str, Result], names: list[str], out: TextIO) -> None:
    out.write(f"{'TOOL':<14}{'VERSION':<14}{'NEED':<10}{'STATUS':<10}{'PATH':<60}OPS\n")
    for name in names:
        row = _row(results[name])
        need = ("=" if row["exact"] else "") + row["min"]
        where = row["path"] or (f"fetch {row['fetch']['megabytes']} MB {row['licence']} ({row['hint']})" if row["fetch"]
                                else row["hint"])
        used = "(engine)" if name == "python" else f"{len(row['ops'])} ops" if len(row["ops"]) > 2 else " ".join(row["ops"])
        out.write(f"{name:<14}{str(row['version'] or '-')[:13]:<14}{need[:9]:<10}{row['status']:<10}{where:<60}{used}\n")


def _ops_summary(table: Mapping[str, Any], report: Mapping[str, Any]) -> tuple[int, dict[str, str]]:
    missing = unavailable(table, report, None)
    return len(table) - len(missing), missing


def main(argv: list[str] | None = None, env: Mapping[str, str] | None = None, out: TextIO = sys.stdout,
         err: TextIO = sys.stderr) -> int:
    parser = argparse.ArgumentParser(prog="render setup", description=__doc__.split("\n\n")[0])
    parser.add_argument("--yes", action="store_true", help="fetch every missing tool without asking")
    parser.add_argument("--json", action="store_true", help="print one JSON object and nothing else on stdout")
    parser.add_argument("--only", nargs="+", action="extend", default=[], metavar="TOOL",
                        help="only these tools (and ask again for any declined before)")
    args = parser.parse_args(argv)
    unknown = [name for name in args.only if name not in BY_NAME]
    if unknown:
        parser.error(f"no tool {', '.join(unknown)}; the tools are {', '.join(BY_NAME)}")
    args.only += [extra for name in list(args.only) for extra in WITH.get(name, ()) if extra not in args.only]
    env = os.environ if env is None else env
    from .open_docs import DEFAULT_KNOWLEDGE_MCP_URL, KNOWLEDGE_MCP_ENV, knowledge_mcp_url  # noqa: PLC0415

    try:
        kmcp = knowledge_mcp_url(env)
    except ValueError as error:
        err.write(f"render setup: {error}\n")
        return 2
    cache, conf, record = tools_dir(env), config_file(env), data_dir(env) / "IMAGE.json"
    choices = _load(conf)
    choices["declined"] = [name for name in choices["declined"] if name not in args.only]
    names = args.only or list(BY_NAME)
    results = resolve(cache)
    _RESOLVED.clear()
    _RESOLVED.update({name: r.found for name, r in results.items()})
    if not args.json:
        out.write(f"render setup: {OS} {ARCH}, tools in {cache}, record {record}\n")
        _table(results, names, out)
    wanted = [name for name in names if results[name].found is None and BY_NAME[name].fetch() is not None
              and name not in choices["declined"]]
    asking = not args.yes and not args.json and sys.stdin.isatty()
    if wanted and not args.yes and not asking and not args.json:
        err.write("render setup: no terminal to ask on and no --yes, so nothing is fetched\n")
    failed = False
    for name in wanted if (args.yes or asking) else ():
        tool = BY_NAME[name]
        plan = tool.fetch()
        if asking:
            err.write(f"Fetch {tool.label} {plan.version} (about {plan.size} MB, {plan.licence or tool.licence}) from {plan.source} "
                      f"into {cache}? [y/N] ")
            err.flush()
            if sys.stdin.readline().strip().lower() not in ("y", "yes"):
                choices["declined"] = sorted({*choices["declined"], name})
                continue
        try:
            for need in plan.after:
                if _RESOLVED.get(need) is None:
                    raise FetchFailed(f"{tool.label} needs {BY_NAME[need].label} first: run render setup --only {need}")
            final = fetch(tool, plan, cache)
        except (FetchFailed, OSError) as error:
            err.write(f"render setup: {tool.label} was not fetched: {error}\n")
            failed = True
            continue
        found = tool.find(cache)
        _RESOLVED[name] = found
        choices["fetched"][name] = {"version": plan.version, "path": str(final)}
        err.write(f"render setup: fetched {tool.label} into {final}"
                  + (f" ({plan.licence} from {plan.source})" if plan.licence else "") + "\n")
    results = resolve(cache)
    report = write_record(record, results)
    _save(conf, choices)
    available, missing_ops = _ops_summary(ops.build_table((ops.CORE,)), report)
    if args.json:
        out.write(json.dumps({
            "record": str(record),
            "tools": [_row(results[name]) for name in names],
            "ops": {"available": available, "unavailable": missing_ops},
            "knowledge_mcp": {"env": KNOWLEDGE_MCP_ENV, "url": kmcp, "default": DEFAULT_KNOWLEDGE_MCP_URL},
        }, indent=2) + "\n")
    else:
        out.write("\n")
        _table(results, names, out)
        out.write(f"render setup: {available} of {available + len(missing_ops)} ops available; {len(missing_ops)} "
                  "unavailable (listed in \"render serve\" /health and GET /render/ops)\n")
        if kmcp:
            out.write(f"render setup: optional Knowledge MCP ({KNOWLEDGE_MCP_ENV}): {kmcp}\n")
            out.write(f"render setup:   Claude Code: claude mcp add --transport http render-knowledge {kmcp}\n")
            out.write(f"render setup:   Codex:       codex mcp add render-knowledge --url {kmcp}\n")
            out.write(f"render setup:   Privacy: your agent's searches go there, never files, renders or keys; "
                      f"{KNOWLEDGE_MCP_ENV}=off keeps every search on this machine\n")
            out.write(f"render setup:   Replace with your own server via {KNOWLEDGE_MCP_ENV}=<url>, or set {KNOWLEDGE_MCP_ENV}=off to disable.\n")
        else:
            out.write(f"render setup: Knowledge MCP disabled ({KNOWLEDGE_MCP_ENV}=off); running 100% offline.\n")
    if failed:
        return 3
    # a tool with no fetch on this OS (whisper, graphviz, ...) is listed, never a failure: only a fetchable one still
    # missing (declined, or not wanted by --only) leaves the host short of what setup can supply
    fetchable_missing = [name for name in names if results[name].found is None and BY_NAME[name].fetch() is not None]
    return 1 if fetchable_missing else 0
