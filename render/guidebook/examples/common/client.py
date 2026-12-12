"""The parts every example driver shares: talk to an engine, run calls, check what comes back, write the report.

Standard library only. An example's ``build.py`` imports it like this (it sits two folders above the driver):

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from common.client import Client, Report, Fail, Skip, ...

What is here, and nothing tutorial-specific:

- ``Report``: the run's output folder, its steps (PASS, FAIL, SKIP with a reason), every call and every downloaded
  file; ``finish`` writes ``summary.md``, ``report.json`` and ``files/SHA256SUMS`` with signed links removed.
- ``Client``: one engine and one key. Uploads, ``render.call.v2`` bodies with idempotency keys, start, wait (receipts
  kept), downloads checked against the record's size and sha256, worlds (create, change, list, export).
- ``Batch``: the scheduler every call goes through (``Client.run``, ``Client.wait`` and ``Client.batch``). It reads the
  engine's host facts (``machines``) and each op's ``seats``, keeps no more calls in flight than the engine runs at once,
  starts the cheaper calls first, waits for each with a deadline of its own wall (``limits.wall_s`` or the op's
  ``wall_s_max``) plus the engine's line (``LINE_MAX_S``), and sends a call answered ``RENDER_CAPACITY_FULL`` again, at
  most ``CAPACITY_RETRIES`` times, once this batch's calls in flight have settled. A driver runs its quick negative
  checks before it adds any long render, so they never wait behind one.
- Readers: PNG (header, decode, pixel, facts, PSNR, changed pixels), WAV (facts, windows, onsets, region edges), gzip
  header, ``.rwb`` bundle, PDF pages and title; ``world_sources`` and ``frames_of``.
- ``gzip_gate``: packs a world export as ``.rwb.gz`` with ``render/download.py`` and proves the pack contract and
  every refusal. ``import_into``: hands the ``.rwb.gz`` to a second engine and compares versions and hashes.
- ``engine_args`` and ``key_from``: the command-line flags every driver takes.
- Outputs by role: ``Client.role`` / ``by_role`` pick a call's output from its own record by path stem
  (``out/capture.*``: ``.mp4`` where the image has libx264, ``.webm`` where it does not), ``staged`` names it as the
  next call's input with its real extension, ``fill_args`` puts that name into a compiled argument list's
  ``{placeholder}``. ``Client.host_wall`` scales each op's default wall to a local host with fewer vCPUs.

The key is never printed or written. Every receipt and every report line passes through ``redact_signed_links``.
"""
from __future__ import annotations

import argparse
import base64
import gzip
import io
import json
import math
import os
import re
import struct
import sys
import tarfile
import time
import traceback
import wave
import zlib
from pathlib import Path
from typing import Any, Callable


def _engine_parent() -> Path:
    """The folder holding the engine package ``render/``: the repository top in the public export, the engine's parent
    folder in a checkout where the examples sit inside the engine folder."""
    for parent in Path(__file__).resolve().parents:
        if (parent / "render" / "ci" / "first_render.py").is_file():
            return parent
    raise SystemExit("common/client.py: no render/ci/first_render.py above this file; run it from a checkout of the engine")


if str(_engine_parent()) not in sys.path:
    sys.path.insert(0, str(_engine_parent()))
from render.ci.first_render import (Engine, Fail, first_key, pdf_facts, redact_signed_links,  # noqa: E402,F401
                                    sha256, write_json_receipt, write_lf)

try:
    from render.protocol import LINE_MAX_S  # noqa: E402 - the engine's own line limit
except ImportError:  # an engine folder without protocol.py: the documented hour
    LINE_MAX_S = 3600
#: How often a call answered ``RENDER_CAPACITY_FULL`` is sent again before the batch reports it failed.
CAPACITY_RETRIES = 3
#: Seconds added to every deadline for the engine's own start-up, upload and settling work.
DEADLINE_SLACK_S = 600
#: The largest file a world request carries inline (the engine's own bound on ``content_base64``, 256 KiB decoded),
#: and the inline bytes one request carries at most: base64 adds a third, and the engine reads a body of 4 MiB.
WORLD_INLINE_MAX_BYTES = 256 * 1024
WORLD_INLINE_TOTAL_BYTES = 2 * 1024 * 1024
#: The vCPUs of the hosted render machine the op table's default walls were set for (``Client.host_wall``).
HOSTED_VCPU = 16


class Skip(Exception):
    """A step that cannot run here; the message is the reason the summary prints."""


# -- PNG ---------------------------------------------------------------------------------------------------------

def png_header(data: bytes) -> tuple[int, int, int, int]:
    """(width, height, bit depth, colour type) from a PNG's IHDR, without decoding the pixels."""
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise Fail("not a PNG: the signature or the first chunk is wrong")
    width, height, depth, color = struct.unpack(">IIBB", data[16:26])
    return width, height, depth, color


def decode_png(data: bytes) -> tuple[int, int, int, list[bytes]]:
    """(width, height, channels, rows) of a non-interlaced 8- or 16-bit grey, RGB, grey+alpha or RGBA PNG; 16-bit
    samples keep their high byte. Rows hold ``channels`` bytes a pixel."""
    width, height, depth, color = png_header(data)
    channels = {0: 1, 2: 3, 4: 2, 6: 4}.get(color)
    if channels is None or depth not in (8, 16) or data[28] != 0:
        raise Fail(f"unsupported PNG layout (depth {depth}, colour type {color}, interlace {data[28]})")
    pos, idat = 8, []
    while pos + 8 <= len(data):
        size, kind = struct.unpack(">I4s", data[pos:pos + 8])
        if kind == b"IDAT":
            idat.append(data[pos + 8:pos + 8 + size])
        pos += 12 + size
    raw = zlib.decompress(b"".join(idat))
    step = channels * depth // 8
    stride = width * step
    if len(raw) != height * (stride + 1):
        raise Fail(f"the PNG's data is {len(raw)} bytes, not the {height * (stride + 1)} its size needs")
    rows, prev = [], bytearray(stride)
    for y in range(height):
        base = y * (stride + 1)
        kind, line = raw[base], bytearray(raw[base + 1:base + 1 + stride])
        for i in range(stride):
            a = line[i - step] if i >= step else 0
            b = prev[i]
            c = prev[i - step] if i >= step else 0
            if kind == 1:
                line[i] = (line[i] + a) & 255
            elif kind == 2:
                line[i] = (line[i] + b) & 255
            elif kind == 3:
                line[i] = (line[i] + ((a + b) >> 1)) & 255
            elif kind == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
            elif kind != 0:
                raise Fail(f"the PNG uses an unknown filter {kind}")
        prev = line
        rows.append(bytes(line) if depth == 8 else bytes(line[0::2]))
    return width, height, channels, rows


class Picture:
    """A decoded PNG: ``size``, ``rgb(x, y)``; decode once, read many pixels."""

    def __init__(self, data: bytes) -> None:
        self.width, self.height, self.channels, self.rows = decode_png(data)
        self.size = (self.width, self.height)

    def rgb(self, x: int, y: int) -> tuple[int, int, int]:
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise Fail(f"pixel ({x}, {y}) is outside the {self.width}x{self.height} picture")
        row, c = self.rows[y], self.channels
        if c < 3:
            return (row[x * c],) * 3  # type: ignore[return-value]
        return row[x * c], row[x * c + 1], row[x * c + 2]


def png_facts(data: bytes) -> dict[str, Any]:
    """Size, channels, mean of each channel, and the spread of the first channel (a flat image has none); with an
    alpha channel also ``alpha: {clear, opaque}``, the counts of fully transparent and fully opaque pixels."""
    width, height, channels, rows = decode_png(data)
    sums, lo, hi = [0] * channels, 255, 0
    alpha = {"clear": 0, "opaque": 0} if channels in (2, 4) else None
    for row in rows:
        for x in range(0, len(row), channels):
            for k in range(channels):
                sums[k] += row[x + k]
            lo, hi = min(lo, row[x]), max(hi, row[x])
            if alpha is not None:
                a = row[x + channels - 1]
                alpha["clear"] += a == 0
                alpha["opaque"] += a == 255
    n = width * height
    return {"width": width, "height": height, "channels": channels, "mean": [round(s / n, 1) for s in sums],
            "spread": hi - lo, **({"alpha": alpha} if alpha is not None else {})}


def colour_near(got: tuple[int, int, int], want: str, tolerance: int) -> bool:
    """Whether an RGB pixel is within ``tolerance`` on every channel of a ``#rrggbb`` colour."""
    ref = tuple(int(want[i:i + 2], 16) for i in (1, 3, 5))
    return all(abs(a - b) <= tolerance for a, b in zip(got, ref))


def changed_pixels(a: bytes, b: bytes, threshold: int = 0) -> dict[str, Any]:
    """How two same-size PNGs differ: the count of pixels where any colour channel differs by more than
    ``threshold``, its share of the picture, and the bounding box ``[x0, y0, x1, y1]`` (None when none differ)."""
    pa, pb = Picture(a), Picture(b)
    if pa.size != pb.size:
        raise Fail(f"the pictures differ in size: {pa.size} and {pb.size}")
    count, box = 0, None
    for y in range(pa.height):
        ra, rb = pa.rows[y], pb.rows[y]
        if ra == rb and pa.channels == pb.channels:
            continue
        for x in range(pa.width):
            if any(abs(p - q) > threshold for p, q in zip(pa.rgb(x, y), pb.rgb(x, y))):
                count += 1
                box = [x, y, x, y] if box is None else [min(box[0], x), min(box[1], y), max(box[2], x), max(box[3], y)]
    return {"pixels": count, "share": round(count / (pa.width * pa.height), 6), "box": box}


def psnr(a: bytes, b: bytes) -> float:
    """Peak signal-to-noise ratio of two same-size PNGs over their colour channels (inf when equal)."""
    if a == b:
        return math.inf
    pa, pb = Picture(a), Picture(b)
    if pa.size != pb.size:
        raise Fail(f"the frames differ in size: {pa.size} and {pb.size}")
    total = 0
    for y in range(pa.height):
        for x in range(pa.width):
            total += sum((p - q) ** 2 for p, q in zip(pa.rgb(x, y), pb.rgb(x, y)))
    mse = total / (pa.width * pa.height * 3)
    return math.inf if mse == 0 else 10 * math.log10(255 * 255 / mse)


# -- WAV ---------------------------------------------------------------------------------------------------------

def wav_facts(data: bytes) -> dict[str, Any]:
    """A PCM WAV's rate, channels, bits a sample and sample frames a channel."""
    with wave.open(io.BytesIO(data), "rb") as w:
        return {"rate": w.getframerate(), "channels": w.getnchannels(), "bits": 8 * w.getsampwidth(),
                "frames": w.getnframes()}


def wav_window(data: bytes, start: int, count: int) -> list[float]:
    """Samples ``start`` to ``start + count`` of a 16- or 24-bit PCM WAV as floats in [-1, 1], the louder channel at
    each sample."""
    with wave.open(io.BytesIO(data), "rb") as w:
        width, channels = w.getsampwidth(), w.getnchannels()
        start = max(0, min(start, w.getnframes()))
        w.setpos(start)
        raw = w.readframes(count)
    out, scale, step = [], float(1 << (8 * width - 1)), width * channels
    for i in range(0, len(raw) - step + 1, step):
        loudest = 0.0
        for ch in range(channels):
            value = int.from_bytes(raw[i + ch * width:i + (ch + 1) * width], "little", signed=True) / scale
            loudest = value if abs(value) > abs(loudest) else loudest
        out.append(loudest)
    return out


def wav_envelope(data: bytes, start: int, count: int) -> list[int]:
    """|sample| of the louder channel for frames ``start`` to ``start + count`` of a 16-bit stereo WAV."""
    with wave.open(io.BytesIO(data), "rb") as w:
        w.setpos(max(0, start))
        raw = w.readframes(count)
    vals = memoryview(raw).cast("h")
    return [max(abs(vals[i]), abs(vals[i + 1])) for i in range(0, len(vals) - 1, 2)]


def onset(samples: list[float], first: int, rel: float = 0.1) -> int | None:
    """The first sample whose magnitude reaches ``rel`` of the window's peak, as an absolute sample number (the
    window starts at sample ``first``). None for a silent window."""
    peak = max((abs(s) for s in samples), default=0.0)
    if peak <= 0:
        return None
    return first + next(i for i, s in enumerate(samples) if abs(s) >= rel * peak)


def click_at(wav: bytes, sample: int, before: int = 480, after: int = 1440) -> int | None:
    """The onset of the click nearest ``sample``: ``onset`` over ``before`` samples before it to ``after`` after."""
    return onset(wav_window(wav, sample - before, before + after), max(0, sample - before))


def region_edges(data: bytes, start: int, end: int, span: int = 4000) -> tuple[int | None, int | None]:
    """A sound region's first sample (the first above a tenth of the peak near ``start``) and one past its last
    non-zero sample near ``end``, in a 16-bit stereo WAV."""
    head = wav_envelope(data, start - 480, 1920)
    peak = max(head, default=0)
    first = None if not peak else start - 480 + next(i for i, v in enumerate(head) if v >= 0.1 * peak)
    tail = wav_envelope(data, end - span, 2 * span)
    last = next((end - span + i for i in range(len(tail) - 1, -1, -1) if tail[i]), None)
    return first, None if last is None else last + 1


# -- PDF, gzip, bundles ------------------------------------------------------------------------------------------

def pdf_title(data: bytes) -> str | None:
    """The document title of a PDF (its Info dictionary's ``/Title``), read from the bytes without a library. Chrome
    writes it uncompressed, as a literal string or as UTF-16 hex. None when absent."""
    m = re.search(rb"/Title\s*(\((?:\\.|[^\\)])*\)|<[0-9A-Fa-f\s]*>)", data)
    if not m:
        return None
    token = m.group(1)
    if token.startswith(b"<"):
        raw = bytes.fromhex(re.sub(rb"\s", b"", token[1:-1]).decode())
        return raw[2:].decode("utf-16-be") if raw[:2] == b"\xfe\xff" else raw.decode("latin-1")
    body = token[1:-1]
    body = re.sub(rb"\\([nrtbf()\\])", lambda e: {b"n": b"\n", b"r": b"\r", b"t": b"\t", b"b": b"\b", b"f": b"\f"}
                  .get(e.group(1), e.group(1)), body)
    if body[:2] == b"\xfe\xff":
        return body[2:].decode("utf-16-be")
    return body.decode("latin-1")


def gzip_header(data: bytes) -> dict[str, Any]:
    """RFC 1952 header fields of a gzip member: what the pack contract pins (no name, mtime 0)."""
    if len(data) < 10 or data[:3] != b"\x1f\x8b\x08":
        raise Fail("not a gzip stream (magic or method)")
    flags, mtime, xfl = data[3], struct.unpack("<I", data[4:8])[0], data[8]
    return {"name": bool(flags & 0x08), "mtime": mtime, "xfl": xfl, "flags": flags}


def bundle_manifest(raw: bytes) -> tuple[dict[str, Any], str, int]:
    """A ``.rwb``: a plain tar whose first member is the manifest and every other ``blobs/<sha256>`` holds the bytes
    its name says. Answers (manifest, sha256 of the manifest bytes, member count)."""
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as tar:
        members = tar.getmembers()
        if not members:
            raise Fail("the bundle holds no members")
        head = tar.extractfile(members[0])
        if head is None:
            raise Fail("the bundle's first member is not a file")
        manifest_bytes = head.read()
        for member in members[1:]:
            body = tar.extractfile(member)
            if body is None or not member.name.startswith("blobs/") or sha256(body.read()) != member.name.split("/", 1)[1]:
                raise Fail(f"bundle member {member.name} does not hold the bytes its name says")
    return json.loads(manifest_bytes), sha256(manifest_bytes), len(members)


def download_tools() -> Any:
    """``render/download.py``: the ``.rwb.gz`` pack, unpack and fetch the engine ships (and its ``RenderRefusal``)."""
    try:
        from render import download
    except ImportError as error:
        raise Fail(f"render/download.py could not be imported: {error}") from None
    missing = [n for n in ("pack", "unpack", "fetch", "RenderRefusal") if not hasattr(download, n)]
    if missing:
        raise Fail(f"render/download.py lacks {missing}")
    return download


# -- call records ------------------------------------------------------------------------------------------------

def outputs_of(rec: dict[str, Any]) -> list[dict[str, Any]]:
    """Every output of a call, its own and its items' in item order, each once."""
    seen, out = set(), []
    for o in list(rec.get("outputs") or []) + [o for it in rec.get("items") or [] for o in it.get("outputs") or []]:
        key = (o.get("path"), o.get("sha256"))
        if key not in seen:
            seen.add(key)
            out.append(o)
    return out


def item_outputs(rec: dict[str, Any], suffix: str) -> list[list[dict[str, Any]]]:
    """Each item's outputs ending ``suffix``, in item order. Not de-duplicated: two items that draw the same pixels
    answer the same path and sha256."""
    return [[o for o in it.get("outputs") or [] if str(o.get("path", "")).endswith(suffix)]
            for it in rec.get("items") or []]


def as_input(name: str, output: dict[str, Any]) -> dict[str, Any]:
    """An output of an earlier call named as an input of the next (the engine accepts the caller's own outputs)."""
    return {"name": name, "url": output["url"], "sha256": output["sha256"], "bytes": output["bytes"]}


#: The extensions a media output may carry. Which one an op writes depends on the engine's image: H.264 with AAC in
#: MP4 where it has libx264 (the hosted service), VP9 with Opus in WebM where it does not (the open image), so
#: ``web.capture`` writes ``out/capture.mp4`` or ``out/capture.webm`` and ``video.face_replace`` ``out/matte.mp4`` or
#: ``out/matte.webm``. A driver names the role (``out/capture``) and reads the extension from the call's record.
VIDEO_SUFFIXES = (".mp4", ".webm", ".mov", ".mkv", ".m4v")
AUDIO_SUFFIXES = (".m4a", ".aac", ".opus", ".ogg", ".wav", ".flac", ".mp3")
MEDIA_SUFFIXES = VIDEO_SUFFIXES + AUDIO_SUFFIXES


def by_role(outputs: list[dict[str, Any]], role: str, *, suffixes: tuple[str, ...] = MEDIA_SUFFIXES,
            where: str = "the call") -> dict[str, Any]:
    """The one output among ``outputs`` that fills ``role``: its path is the role with one extension of ``suffixes``
    (``out/capture`` or ``out/capture.*`` matches ``out/capture.mp4`` and ``out/capture.webm``, never
    ``out/capture.log`` or ``run/calls/<id>.log``). ``Fail`` listing every returned path when none or several match."""
    stem = role[:-2] if role.endswith(".*") else role
    want = tuple(s.lower() for s in suffixes)
    found = []
    for o in outputs:
        path = str(o.get("path", ""))
        dot = path.rfind(".")
        if dot > path.rfind("/") and path[:dot] == stem and path[dot:].lower() in want:
            found.append(o)
    if len(found) != 1:
        raise Fail(f"{where}: {'no output' if not found else f'{len(found)} outputs'} {stem}.* "
                   f"({', '.join(want)}) among the {len(outputs)} it returned: {[o.get('path') for o in outputs][:16]}")
    return found[0]


def suffix_of(output: dict[str, Any]) -> str:
    """An output's extension as the engine wrote it (``.webm``), lower case."""
    return Path(str(output.get("path", ""))).suffix.lower()


def staged(stem: str, output: dict[str, Any]) -> dict[str, Any]:
    """An output named as the next call's input ``<stem><its own extension>``: ``staged("captions", capture)`` is
    ``captions.webm`` on the open image and ``captions.mp4`` on the hosted one, so no input claims a container it is
    not, and the name passes on to the argument lists that read it (``fill_args``)."""
    return as_input(stem + suffix_of(output), output)


_PLACEHOLDER = re.compile(r"(?<![%$])\{([a-z][a-z0-9_]*)\}")


def fill_args(args: list[str], names: dict[str, str]) -> list[str]:
    """A compiled argument list with each ``{key}`` replaced by ``names[key]``, the input name the call sends (its real
    extension included, ``staged``). Compiled lists name a flavour-dependent input by placeholder, so the committed
    compiled files are the same on every engine; the substitution happens here, at build time. ``Fail`` when a
    placeholder is left with no name (``%{...}`` and ``${...}`` are FFmpeg's and the shell's, never ours)."""
    out = []
    for token in args:
        for key, name in names.items():
            token = token.replace("{" + key + "}", name)
        out.append(token)
    left = sorted({m for token in out for m in _PLACEHOLDER.findall(token)})
    if left:
        raise Fail(f"the argument list still names {['{' + k + '}' for k in left]}: no input was given for them")
    return out


FRAME_RE = re.compile(r"frame_(\d+)\.png$")


def frames_of(rec: dict[str, Any]) -> dict[int, dict[str, Any]]:
    """A frame op's outputs by frame number (``.../frame_0042.png``)."""
    found: dict[int, dict[str, Any]] = {}
    for o in outputs_of(rec):
        m = FRAME_RE.search(str(o.get("path", "")))
        if m:
            found[int(m.group(1))] = o
    return found


#: Local leftovers that are never part of a world version.
SKIP_NAMES = {"__pycache__", ".DS_Store"}


def world_sources(folder: Path) -> dict[str, bytes]:
    """Every source file of a tutorial's ``world/`` folder by its path there: ``compiled/`` (rebuilt by the driver),
    caches and ``.pyc`` files left out."""
    files: dict[str, bytes] = {}
    for path in sorted(Path(folder).rglob("*")):
        rel = path.relative_to(folder).as_posix()
        if path.is_file() and not rel.startswith("compiled/") and not SKIP_NAMES & set(rel.split("/")) \
                and not rel.endswith(".pyc"):
            files[rel] = path.read_bytes()
    return files


# -- the report --------------------------------------------------------------------------------------------------

class Report:
    """The run: its folder, steps, calls and downloaded files. ``prefix`` names the idempotency keys and call tags;
    ``timeout_s``, when given, caps every call's derived deadline (``Client.deadline_s``); ``wall_s`` is sent as
    ``limits.wall_s`` on every call."""

    def __init__(self, out: Path, prefix: str, run_id: str | None = None, *, timeout_s: int | None = None,
                 wall_s: int | None = None) -> None:
        self.out, self.prefix = Path(out), prefix
        for sub in ("review", "kept", "files", "receipts"):
            (self.out / sub).mkdir(parents=True, exist_ok=True)
        self.run_id = run_id or str(int(time.time()))
        self.timeout_s, self.wall_s = timeout_s, wall_s
        self.steps: list[dict[str, Any]] = []
        self.files: dict[str, str] = {}
        self.calls: list[dict[str, Any]] = []
        self.facts: dict[str, Any] = {"run_label": self.run_id}
        self.have: dict[str, Any] = {}

    def record(self, step: str, result: str, detail: str, **extra: Any) -> None:
        detail = redact_signed_links(detail)
        self.steps.append({"step": step, "result": result, "detail": detail, **extra})
        print(f"{result} {step}: {detail}", flush=True)

    def step(self, name: str, fn: Callable[[], str | tuple[str, dict[str, Any]]]) -> bool:
        """Run one step; a ``Skip`` or ``Fail`` is its verdict, any other exception a failure with where. True on PASS."""
        try:
            got = fn()
        except Skip as reason:
            self.record(name, "SKIP", str(reason))
        except Fail as failure:
            self.record(name, "FAIL", str(failure))
        except Exception as error:  # a crash is a failed step
            tail = traceback.format_exc().strip().splitlines()[-1]
            self.record(name, "FAIL", f"{type(error).__name__} while running the step: {tail[:300]}")
        else:
            detail, extra = (got, {}) if isinstance(got, str) else got
            self.record(name, "PASS", detail, **extra)
            return True
        return False

    def need(self, *names: str) -> list[Any]:
        missing = [n for n in names if n not in self.have]
        if missing:
            raise Skip(f"needs {', '.join(missing)}, which an earlier step did not produce")
        return [self.have[n] for n in names]

    def save(self, rel: str, data: bytes) -> Path:
        path = self.out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def finish(self, title: str, schema: str) -> int:
        """Write ``report.json``, ``summary.md`` and ``files/SHA256SUMS``; 0 only when a step passed and none failed."""
        verdicts = [s["result"] for s in self.steps]
        ok = "FAIL" not in verdicts and "PASS" in verdicts
        write_json_receipt(self.out / "report.json", {"schema": schema, "ok": ok, "facts": self.facts,
                                                      "steps": self.steps, "calls": self.calls}, sort_keys=True)
        write_lf(self.out / "files" / "SHA256SUMS", "".join(f"{h}  {n}\n" for n, h in sorted(self.files.items())))
        lines = [f"## {title}", "", f"Result: **{'PASS' if ok else 'FAIL'}**, run {self.run_id}", "",
                 "| Step | Result | What was checked |", "| --- | --- | --- |"]
        for s in self.steps:
            lines.append("| {} | {} | {} |".format(s["step"], s["result"], str(s["detail"]).replace("|", "/").replace("\n", " ")))
        skipped = [s for s in self.steps if s["result"] == "SKIP"]
        if skipped:
            lines += ["", "Skipped:", ""] + [f"- {s['step']}: {s['detail']}" for s in skipped]
        write_lf(self.out / "summary.md", "\n".join(lines) + "\n")
        print("RESULT " + ("PASS" if ok else "FAIL"), flush=True)
        return 0 if ok else 1


# -- one engine --------------------------------------------------------------------------------------------------

class Client:
    """One engine and one key: uploads, calls (started, waited, receipts kept), downloads checked by hash, worlds."""

    def __init__(self, label: str, url: str, key: str, report: Report) -> None:
        self.label, self.e, self.r = label, Engine(url, key), report
        self.ops: dict[str, dict[str, Any]] = {}
        self.host: dict[str, Any] = {}

    # plain routes
    def get(self, path: str) -> tuple[int, Any]:
        return self.e.json("GET", path)

    def post(self, path: str, doc: Any = None) -> tuple[int, Any]:
        return self.e.json("POST", path, doc)

    def ok(self, what: str, status: int, doc: Any) -> Any:
        if status >= 300 or not isinstance(doc, dict):
            raise Fail(f"{self.label}: {what} answered {status}: {redact_signed_links(json.dumps(doc))[:300]}")
        return doc

    def health(self, wait_s: int) -> dict[str, Any]:
        deadline, last = time.time() + wait_s, "no answer"
        while time.time() < deadline:
            try:
                status, doc = self.e.json("GET", "/health", key="")
                if status == 200:
                    self.host = (doc or {}).get("host") or self.host
                    return doc
                last = f"status {status}"
            except OSError as error:
                last = type(error).__name__
            time.sleep(1)
        raise Fail(f"{self.label}: /health did not answer in {wait_s} s ({last})")

    def list_ops(self) -> None:
        doc = self.ok("GET /render/ops", *self.get("/render/ops"))
        self.ops = {row["name"]: row for row in doc.get("ops") or []}
        self.host = doc.get("host") or self.host
        write_json_receipt(self.r.out / "receipts" / f"{self.label}-ops.json", doc)

    def usable(self, op: str) -> str | None:
        row = self.ops.get(op)
        if row is None:
            return f"{op} is not in the engine's table"
        if row.get("available", True) and not row.get("unavailable"):
            return None
        return f"{op} is listed unavailable: {json.dumps(row.get('unavailable'))[:200]}"

    def require(self, ops: tuple[str, ...]) -> None:
        blocked = [w for w in (self.usable(o) for o in ops) if w]
        if blocked:
            raise Fail("; ".join(blocked))

    # uploads
    def upload(self, files: list[tuple[str, bytes]]) -> list[dict[str, Any]]:
        """Inputs named as given (a name may hold folders: ``art/chart.js``), one upload slot each, in requests of at
        most 256; bytes the engine already holds are not sent again."""
        inputs: list[dict[str, Any]] = []
        for at in range(0, len(files), 256):
            part = files[at:at + 256]
            doc = self.ok("POST /render/uploads", *self.post("/render/uploads", {"files": [
                {"name": Path(n).name, "sha256": sha256(d), "bytes": len(d)} for n, d in part]}))
            for (name, data), slot in zip(part, doc.get("uploads") or []):
                if not slot.get("present"):
                    status, body = self.e.raw("PUT", slot["upload_url"], body=data, key="",
                                              headers={"x-ms-blob-type": "BlockBlob"}, timeout=900)
                    if status >= 300:
                        raise Fail(f"{self.label}: uploading {name} answered {status}: {body[:200].decode('utf-8', 'replace')}")
                inputs.append({"name": name, "url": slot["url"], "sha256": sha256(data), "bytes": len(data)})
        if len(inputs) != len(files):
            raise Fail(f"{self.label}: asked for {len(files)} upload slots, got {len(inputs)}")
        return inputs

    # calls
    def body(self, op: str, params: dict[str, Any], tag: str, *, inputs: list[dict[str, Any]] | None = None,
             world: dict[str, Any] | None = None, items: list[dict[str, Any]] | None = None) -> dict[str, Any]:
        why = self.usable(op)
        if why:
            raise Fail(why)
        body: dict[str, Any] = {"schema": "render.call.v2", "op": op, "op_version": self.ops[op]["version"],
                                "idempotency_key": f"{self.r.prefix}-{self.r.run_id}-{self.label}-{tag}"[:128],
                                "params": params, "tag": f"{self.r.prefix}-{self.r.run_id}"[:63]}
        for name, value in (("inputs", inputs), ("world", world), ("items", items)):
            if value is not None:
                body[name] = value
        wall = self.r.wall_s or self.host_wall(op)
        if wall:
            body["limits"] = {"wall_s": wall}
        return body

    def host_wall(self, op: str) -> int | None:
        """The wall a call gets on a local engine whose host has fewer vCPUs than the hosted machine every row's
        ``default_wall_s`` was set for (``HOSTED_VCPU``): that default times ``HOSTED_VCPU / vcpu``, rounded up to a
        minute, never above the row's ceiling ``wall_s_max``. None elsewhere, where the engine's own default stands.
        On the 2 vCPU CI runner (one machine) the defaults are too tight for a whole page in VP9 (``web.capture``,
        300 s) or a PNG-in-MOV edit (``ffmpeg.run``, 120 s); the measured slowdowns there are 2.7x for face
        replacement (192 1080p frames in 108 s, against 4.9 s an input second on 16 vCPU) and about 10 s a Cycles
        frame, so the vCPU ratio (8x) bounds them from above."""
        host = self.host or {}
        try:
            vcpu = float(host.get("vcpu") or 0)
        except (TypeError, ValueError):
            return None
        row = self.ops.get(op) or {}
        default, ceiling = row.get("default_wall_s"), row.get("wall_s_max")
        if host.get("adapter") != "local" or not 0 < vcpu < HOSTED_VCPU or not default or not ceiling:
            return None
        return int(min(int(ceiling), 60 * math.ceil(float(default) * HOSTED_VCPU / vcpu / 60)))

    def role(self, rec: dict[str, Any], role: str, *, item: int | None = None,
             suffixes: tuple[str, ...] = MEDIA_SUFFIXES) -> dict[str, Any]:
        """The output of ``rec`` (or of its item ``item``) that fills ``role`` (``by_role``): ``out/capture`` answers
        ``out/capture.mp4`` or ``out/capture.webm``, whichever this engine wrote."""
        where = f"{self.label}: {rec.get('op')} ({rec.get('_tag')})"
        if item is None:
            return by_role(outputs_of(rec), role, suffixes=suffixes, where=where)
        items = rec.get("items") or []
        if not 0 <= item < len(items):
            raise Fail(f"{where} has {len(items)} items, not an item {item}")
        return by_role(list(items[item].get("outputs") or []), role, suffixes=suffixes, where=f"{where} item {item}")

    # what the engine can run at once, and how long a call may take
    def machines(self) -> int:
        """The machines the engine runs calls on (``host.machines`` of ``/health`` and the ops listing); 1 when it
        does not say."""
        try:
            return max(1, int(self.host.get("machines") or 1))
        except (TypeError, ValueError):
            return 1

    def _shape(self, body: dict[str, Any]) -> tuple[bool, int, int]:
        """``(shared, seats, items)`` of a call: whether its op runs on a shared machine (a row of more than one seat
        with declared outputs), the row's seats, and its item count (1 without items)."""
        row = self.ops.get(body.get("op"), {})
        seats = max(1, int(row.get("seats") or 1))
        return seats > 1 and row.get("output_rule") == "declared", seats, max(1, len(body.get("items") or ()))

    def units(self, body: dict[str, Any]) -> float:
        """The share of the engine's machines a call holds while it runs: one machine an item, or one seat
        (``1 / seats`` of a machine) an item for an op on a shared machine; never more than the engine has."""
        shared, seats, items = self._shape(body)
        return min(float(self.machines()), items / seats if shared else float(items))

    def wall_s(self, body: dict[str, Any]) -> int:
        """The longest one piece of the call may run: its ``limits.wall_s``, else the op's ceiling ``wall_s_max``
        (a frame range's default is the ceiling while the row has no per-frame measurement)."""
        named = (body.get("limits") or {}).get("wall_s")
        row = self.ops.get(body.get("op"), {})
        return int(named or row.get("wall_s_max") or row.get("default_wall_s") or LINE_MAX_S)

    def deadline_s(self, body: dict[str, Any]) -> int:
        """How long the driver waits for a call before it calls it stuck: its wall for each round of items it runs on
        the machines (or seats) it may hold, plus the engine's line, plus ``DEADLINE_SLACK_S``; capped by
        ``--timeout`` when one is given."""
        shared, seats, items = self._shape(body)
        side_by_side = max(1, int(self.units(body) * seats) if shared else int(self.units(body)))
        derived = self.wall_s(body) * math.ceil(items / side_by_side) + LINE_MAX_S + DEADLINE_SLACK_S
        return min(derived, self.r.timeout_s) if self.r.timeout_s else derived

    def cost(self, body: dict[str, Any]) -> float:
        """A rough run time for ordering a batch, cheapest first: the row's ``estimate.run_s`` (per frame for a frame
        op, times its frames) or its default wall, times its items."""
        row, params = self.ops.get(body.get("op"), {}), body.get("params") or {}
        est = row.get("estimate") or {}
        base = float(est.get("run_s") or row.get("default_wall_s") or row.get("wall_s_max") or 60)
        if row.get("frames") and "frame_start" in params and "frame_end" in params:
            base *= max(1, int(params["frame_end"]) - int(params["frame_start"]) + 1)
        return base * max(1, len(body.get("items") or ()))

    # starting, polling and settling one call
    def submit(self, body: dict[str, Any], tag: str) -> tuple[dict[str, Any] | None, dict[str, Any]]:
        """POST the call. ``(record, {})`` when it started, else ``(None, {status, code, message, retry_after_s})``."""
        status, rec = self.post("/render/calls", body)
        if status < 300 and isinstance(rec, dict) and "call_id" in rec:
            rec["_tag"] = tag
            return rec, {}
        error = (rec.get("error") or {}) if isinstance(rec, dict) else {}
        retry = rec.get("retry_after_s") if isinstance(rec, dict) else None
        return None, {"status": status, "code": error.get("code"), "message": redact_signed_links(json.dumps(rec))[:300],
                      "retry_after_s": retry if isinstance(retry, (int, float)) else None}

    def start(self, body: dict[str, Any], tag: str) -> dict[str, Any]:
        """Start one call now, outside any batch (a check that needs the record at once); ``Fail`` when refused."""
        rec, refused = self.submit(body, tag)
        if rec is None:
            raise Fail(f"{self.label}: {body['op']} ({tag}) was refused ({refused['status']}): {refused['message']}")
        return rec

    def poll(self, rec: dict[str, Any], seconds: int) -> dict[str, Any]:
        """The call's record after waiting up to ``seconds`` for it to settle (the same record when the engine did
        not answer)."""
        status, got = self.post(f"/render/calls/{rec['call_id']}/wait?seconds={max(1, int(seconds))}")
        if status == 200 and isinstance(got, dict) and "call_id" in got:
            return {**got, "_tag": rec.get("_tag", "call")}
        time.sleep(2)
        return rec

    def cancel(self, rec: dict[str, Any]) -> bool:
        """Ask the engine to cancel a call this driver has given up on (best effort), so no work outlives the driver
        and a later version's call of the same stage never runs beside it. True when the engine accepted."""
        try:
            status, _doc = self.post(f"/render/calls/{rec['call_id']}/cancel")
        except Exception:  # noqa: BLE001 - best effort: the Fail that follows names the call either way
            return False
        return status < 300

    def settle(self, rec: dict[str, Any], *, waited_s: float | None = None) -> dict[str, Any]:
        """Keep the call's receipt and answer it when it succeeded; ``Fail`` naming its state and error otherwise."""
        tag = rec.get("_tag", "call")
        write_json_receipt(self.r.out / "receipts" / f"{self.label}-{tag}.json",
                           {k: v for k, v in rec.items() if not k.startswith("_")})
        self.r.calls.append({"engine": self.label, "tag": tag, "call_id": rec.get("call_id"), "op": rec.get("op"),
                             "state": rec.get("state")})
        if rec.get("state") in ("queued", "running"):
            asked = rec.get("_cancel")
            raise Fail(f"{self.label}: {rec.get('op')} ({tag}) was still {rec.get('state')} after {int(waited_s or 0)} s, "
                       f"past its deadline (its wall plus the engine's {LINE_MAX_S} s line, or --timeout); "
                       f"{'the engine was asked to cancel it' if asked else 'cancelling it failed: it may still run'}"
                       f"{self.keep_failed(tag, rec)}")
        if rec.get("state") != "succeeded":
            raise Fail(f"{self.label}: {rec.get('op')} ({tag}) ended {rec.get('state')}: "
                       f"{redact_signed_links(json.dumps(rec.get('error')))[:300]}{self.keep_failed(tag, rec)}")
        return rec

    # the batch every call goes through
    def batch(self) -> "Batch":
        return Batch(self)

    def wait(self, rec: dict[str, Any]) -> dict[str, Any]:
        """Wait for one call already started, with its derived deadline; ``Fail`` unless it succeeded."""
        return Batch(self).adopt(rec.get("_tag", "call"), rec).one()

    def run(self, op: str, params: dict[str, Any], tag: str, **kw: Any) -> dict[str, Any]:
        """One call through a batch of its own: started when the engine has room, retried on ``RENDER_CAPACITY_FULL``,
        waited with its derived deadline. ``Fail`` unless it succeeded."""
        return Batch(self).add(tag, op, params, **kw).one()

    def keep_failed(self, tag: str, rec: dict[str, Any]) -> str:
        folder = self.r.out / "calls"
        folder.mkdir(parents=True, exist_ok=True)
        write_json_receipt(folder / f"{self.label}-{tag}.json", {k: v for k, v in rec.items() if k != "_tag"})
        kept = [f"calls/{self.label}-{tag}.json"]
        for output in outputs_of(rec):
            if str(output.get("path", "")).endswith(".log") and output.get("url"):
                try:
                    status, body = self.e.raw("GET", output["url"], key="")
                except OSError:
                    continue
                if status == 200:
                    (folder / f"{self.label}-{tag}.log").write_bytes(body)
                    kept.append(f"calls/{self.label}-{tag}.log")
        return " (kept: " + ", ".join(kept) + ")"

    def take(self, output: dict[str, Any], rel: str) -> bytes:
        """Download one output, check its size and sha256 against the record, save it under ``<out>/rel``."""
        status, body = self.e.raw("GET", output["url"], key="", timeout=900)
        if status != 200:
            raise Fail(f"{self.label}: downloading {output['path']} answered {status}")
        if sha256(body) != output["sha256"] or len(body) != output.get("bytes", len(body)):
            raise Fail(f"{self.label}: {output['path']}: the downloaded bytes differ from the call record's size or sha256")
        self.r.save(rel, body)
        self.r.files[rel] = output["sha256"]
        return body

    def one(self, rec: dict[str, Any], suffix: str) -> dict[str, Any]:
        match = [o for o in outputs_of(rec) if str(o.get("path", "")).endswith(suffix)]
        if len(match) != 1:
            raise Fail(f"{self.label}: {rec.get('op')} ({rec.get('_tag')}) has {len(match)} outputs ending {suffix}: "
                       f"{[o.get('path') for o in outputs_of(rec)][:12]}")
        return match[0]

    def verify(self, clip: dict[str, Any], tag: str, expect: dict[str, Any]) -> dict[str, Any]:
        """``media.verify`` of one file with expectations; answers its report (``passed`` is the verdict)."""
        rec = self.run("media.verify", {"file": clip["name"], **expect}, tag, inputs=[clip])
        return json.loads(self.take(self.one(rec, "verify.json"), f"files/{self.label}/{tag}.json"))

    # worlds
    def world_files(self, world: str, version: int) -> dict[str, tuple[str, int]]:
        doc = self.ok("world_files", *self.get(f"/render/worlds/{world}/files?version={version}"))
        return {f["path"]: (f["sha256"], int(f["bytes"])) for f in doc.get("files") or []}

    def world_rows(self, files: dict[str, bytes]) -> list[dict[str, Any]]:
        """A world request's files: each small file inline (``content_base64``, at most ``WORLD_INLINE_MAX_BYTES``
        decoded, as the engine takes) while the request's inline bytes stay under ``WORLD_INLINE_TOTAL_BYTES``, every
        other file uploaded first and named by its link (``{path, url, sha256, bytes}``). A world that carried its
        3.4 MB insert clip inline was refused 413 by the engine's 4 MiB body (Weather in a Jar, rc-4)."""
        rows: list[dict[str, Any]] = []
        linked: list[tuple[str, bytes]] = []
        total = 0
        for path, data in sorted(files.items()):
            if len(data) <= WORLD_INLINE_MAX_BYTES and total + len(data) <= WORLD_INLINE_TOTAL_BYTES:
                rows.append({"path": path, "content_base64": base64.b64encode(data).decode()})
                total += len(data)
            else:
                linked.append((path, data))
        for (path, _data), up in zip(linked, self.upload(linked) if linked else []):
            rows.append({"path": path, "url": up["url"], "sha256": up["sha256"], "bytes": up["bytes"]})
        return sorted(rows, key=lambda row: row["path"])

    def world_create(self, files: dict[str, bytes], actor: str) -> str:
        doc = self.ok("world_create", *self.post("/render/worlds", {"actor": actor, "files": self.world_rows(files)}))
        if doc.get("version") != 0:
            raise Fail(f"world_create answered version {doc.get('version')}, not 0")
        return doc["world"]

    def world_change(self, world: str, if_version: int, write: dict[str, bytes], actor: str) -> int:
        doc = self.ok("world_change", *self.post(f"/render/worlds/{world}/files", {
            "if_version": if_version, "actor": actor, "write": self.world_rows(write)}))
        return int(doc.get("version", -1))

    def world_matches(self, world: str, version: int, local: dict[str, bytes]) -> None:
        listed = self.world_files(world, version)
        want = {p: (sha256(d), len(d)) for p, d in local.items()}
        if listed != want:
            diff = sorted(set(listed.items()) ^ set(want.items()))[:6]
            raise Fail(f"world version {version} reads back differently from the local files: {diff}")

    def export(self, world: str) -> tuple[bytes, dict[str, Any], int]:
        """Every version of a world as one ``.rwb``, checked: each blob holds its bytes, the manifest is the answer's
        bundle id and content, and a second export is the same file. Answers (raw, export answer, member count)."""
        ex = self.ok("world_export", *self.post(f"/render/worlds/{world}/export", {"versions": "all"}))
        status, raw = self.e.raw("GET", ex["url"], key="", timeout=900)
        if status != 200:
            raise Fail(f"downloading the export answered {status}")
        manifest, manifest_sha, members = bundle_manifest(raw)
        problems = []
        if len(raw) != ex.get("bytes"):
            problems.append(f"{len(raw)} bytes, the answer says {ex.get('bytes')}")
        if manifest_sha != ex.get("bundle"):
            problems.append("the manifest's sha256 is not the answer's bundle id")
        if manifest.get("content") != ex.get("content"):
            problems.append("the manifest's content differs from the answer's")
        again = self.ok("world_export", *self.post(f"/render/worlds/{world}/export", {"versions": "all"}))
        if (again.get("bundle"), again.get("content")) != (ex.get("bundle"), ex.get("content")):
            problems.append("exporting the same versions again answered another bundle or content")
        if problems:
            raise Fail("; ".join(problems))
        ex["versions_in_bundle"] = sorted(v.get("version") for v in manifest.get("versions") or [])
        return raw, ex, members


# -- the scheduler -----------------------------------------------------------------------------------------------

class Batch:
    """Calls for one engine, run within what it can run at once. ``add`` (or ``add_body``) queues a call, ``adopt``
    takes one a check already started, ``run`` starts the queue cheapest first (``Client.cost``, or the ``cost``
    given) while the calls in flight hold no more than the engine's machines (``Client.units``), waits for each with
    its own deadline (``Client.deadline_s``), and answers itself. A call refused or ended ``RENDER_CAPACITY_FULL`` is
    sent again under a fresh idempotency key (the old key answers the old record), at most ``retries`` times, once the
    batch's other calls in flight have settled and the refusal's ``retry_after_s`` has passed: a full line is the
    engine's state, not the tutorial's failure. After ``run``: ``done`` (tag: succeeded record), ``failed`` (tag:
    ``Fail``) and ``records`` (tag: last record, whatever its state)."""

    def __init__(self, client: Client, *, retries: int = CAPACITY_RETRIES) -> None:
        self.c, self.retries = client, retries
        self.pending: list[dict[str, Any]] = []
        self.flying: dict[str, dict[str, Any]] = {}
        self.done: dict[str, dict[str, Any]] = {}
        self.failed: dict[str, Fail] = {}
        self.records: dict[str, dict[str, Any]] = {}
        self._order = 0

    def add(self, tag: str, op: str, params: dict[str, Any], *, cost: float | None = None,
            inputs: list[dict[str, Any]] | None = None, world: dict[str, Any] | None = None,
            items: list[dict[str, Any]] | None = None) -> "Batch":
        try:
            body = self.c.body(op, params, tag, inputs=inputs, world=world, items=items)
        except Fail as failure:   # an op the engine does not offer: this call fails, the rest still run
            self.failed[tag] = failure
            return self
        return self.add_body(tag, body, cost=cost)

    def add_body(self, tag: str, body: dict[str, Any], *, cost: float | None = None) -> "Batch":
        self.pending.append({"tag": tag, "body": body, "key": body["idempotency_key"], "attempt": 0,
                             "cost": self.c.cost(body) if cost is None else float(cost), "order": self._order})
        self._order += 1
        return self

    def adopt(self, tag: str, rec: dict[str, Any], body: dict[str, Any] | None = None) -> "Batch":
        """A call already started, waited for with the rest (its body, when given, sets its deadline)."""
        job = {"tag": tag, "body": body or {"op": rec.get("op"), "items": rec.get("items") or []}, "attempt": 0,
               "key": (body or {}).get("idempotency_key"), "cost": 0.0, "order": -1}
        self.flying[tag] = {"job": job, "rec": {**rec, "_tag": tag}, "since": time.time()}
        return self

    def _used(self) -> float:
        return sum(self.c.units(f["job"]["body"]) for f in self.flying.values())

    def _again(self, job: dict[str, Any], why: str) -> bool:
        """Queue a call answered ``RENDER_CAPACITY_FULL`` again at the front, under a fresh key; False when it has had
        its retries (or was adopted, so the driver holds no body to send again)."""
        if job["attempt"] >= self.retries or not job.get("key"):
            return False
        job["attempt"] += 1
        job["body"] = {**job["body"], "idempotency_key": f"{job['key'][:120]}-r{job['attempt']}"}
        self.pending.insert(0, job)
        note = f"{job['tag']}: {why} RENDER_CAPACITY_FULL; sent again ({job['attempt']} of {self.retries}) once the line drained"
        self.c.r.facts.setdefault("capacity_retries", []).append(f"{self.c.label}: {note}")
        print(f"NOTE {self.c.label}: {note}", flush=True)
        return True

    def _settle(self, tag: str, rec: dict[str, Any], waited: float) -> None:
        self.records[tag] = rec
        try:
            self.done[tag] = self.c.settle(rec, waited_s=waited)
        except Fail as failure:
            self.failed[tag] = failure

    def run(self) -> "Batch":
        self.pending.sort(key=lambda j: (j["cost"], j["order"]))
        capacity = float(self.c.machines())
        draining, hold_until = False, 0.0
        while self.pending or self.flying:
            if draining and not self.flying and time.time() >= hold_until:
                draining = False
            while self.pending and not draining:
                job = self.pending[0]
                if self.flying and self._used() + self.c.units(job["body"]) > capacity + 1e-9:
                    break
                self.pending.pop(0)
                rec, refused = self.c.submit(job["body"], job["tag"])
                if rec is not None:
                    self.flying[job["tag"]] = {"job": job, "rec": rec, "since": time.time()}
                elif refused.get("code") == "RENDER_CAPACITY_FULL" and self._again(job, "refused at start"):
                    draining, hold_until = True, time.time() + float(refused.get("retry_after_s") or 30)
                else:
                    self.failed[job["tag"]] = Fail(f"{self.c.label}: {job['body'].get('op')} ({job['tag']}) was refused "
                                                   f"({refused.get('status')}): {refused.get('message')}")
            if not self.flying:
                if self.pending:
                    time.sleep(max(1.0, min(30.0, hold_until - time.time())))
                continue
            share = max(5, 40 // len(self.flying))
            for tag in list(self.flying):
                f = self.flying[tag]
                f["rec"] = self.c.poll(f["rec"], share)
                waited, state = time.time() - f["since"], f["rec"].get("state")
                if state in ("queued", "running") and waited < self.c.deadline_s(f["job"]["body"]):
                    continue
                del self.flying[tag]
                if state in ("queued", "running"):   # past its deadline: the driver stops waiting, so the work stops
                    f["rec"] = {**f["rec"], "_cancel": self.c.cancel(f["rec"])}
                if state == "failed" and (f["rec"].get("error") or {}).get("code") == "RENDER_CAPACITY_FULL":
                    write_json_receipt(self.c.r.out / "receipts" / f"{self.c.label}-{tag}-capacity-{f['job']['attempt']}.json",
                                       {k: v for k, v in f["rec"].items() if k != "_tag"})
                    if self._again(f["job"], "ended"):
                        draining, hold_until = True, time.time()
                        continue
                self._settle(tag, f["rec"], waited)
        return self

    def one(self) -> dict[str, Any]:
        """``run``, for a batch of one call: its succeeded record, or its ``Fail``."""
        self.run()
        if self.failed:
            raise next(iter(self.failed.values()))
        return next(iter(self.done.values()))


# -- the download gate and the second engine ---------------------------------------------------------------------

#: What each bad download must be refused with (the codes ``render/download.py`` names).
GATE_CASES = ("corrupt", "corrupt, manifest rewritten", "truncated", "oversized", "inflates past raw.bytes")


def gzip_gate(raw: bytes, ex: dict[str, Any], name: str, *, level: int = 6) -> tuple[bytes, dict[str, Any], dict[str, Any]]:
    """Pack an export as ``name`` (``.rwb.gz``) with ``render/download.py`` and prove the pack contract: the same
    bytes when packed twice, no file name, mtime 0, the deflate body zlib's at ``level``, a manifest naming the
    export's sizes and hashes, an unpack that gives back the ``.rwb``, and a named refusal for each bad download.
    Answers (gz, manifest, facts)."""
    download = download_tools()

    def pack() -> tuple[bytes, dict[str, Any]]:
        dst = io.BytesIO()
        manifest = download.pack(io.BytesIO(raw), dst, name=name)
        return dst.getvalue(), manifest

    def refused(data: bytes, manifest: dict[str, Any]) -> str | None:
        try:
            download.unpack(io.BytesIO(data), io.BytesIO(), manifest)
        except download.RenderRefusal as refusal:
            return refusal.code
        return None

    gz, manifest = pack()
    gz2, manifest2 = pack()
    problems = []
    if gz != gz2 or manifest != manifest2:
        problems.append("packing the same .rwb twice gave different bytes or manifests")
    head = gzip_header(gz)
    if head["name"] or head["mtime"] != 0:
        problems.append(f"the gzip header is {head} (want no name, mtime 0)")
    deflate = zlib.compressobj(level, zlib.DEFLATED, -zlib.MAX_WBITS)
    if gz[10:-8] != deflate.compress(raw) + deflate.flush():
        problems.append(f"the deflate stream is not zlib's at level {level}")
    if gzip.decompress(gz) != raw:
        problems.append("the .rwb.gz does not decompress to the .rwb")
    recorded = {"kind": "render.world_download.v1", "name": name, "bundle": ex["bundle"], "content": ex["content"],
                "compressed": {"bytes": len(gz), "sha256": sha256(gz)}, "raw": {"bytes": len(raw), "sha256": sha256(raw)}}
    if manifest != recorded:
        problems.append(f"the manifest is {json.dumps(manifest)[:300]}, not the export's names, sizes and hashes")
    checked = download.unpack(io.BytesIO(gz), io.BytesIO(), manifest)
    if (checked.get("sha256"), checked.get("bytes")) != (sha256(raw), len(raw)):
        problems.append(f"unpack answered {checked}, not the .rwb")
    mid = len(gz) // 2
    flipped = gz[:mid] + bytes([gz[mid] ^ 0xFF]) + gz[mid + 1:]
    rehashed = {**manifest, "compressed": {"bytes": len(flipped), "sha256": sha256(flipped)}}
    smaller = {**manifest, "raw": {**manifest["raw"], "bytes": manifest["raw"]["bytes"] - 512}}
    cases = ((GATE_CASES[0], flipped, manifest, {"DOWNLOAD_HASH_MISMATCH"}),
             (GATE_CASES[1], flipped, rehashed,
              {"DOWNLOAD_CORRUPT", "DOWNLOAD_OVERSIZED", "DOWNLOAD_TRUNCATED", "DOWNLOAD_HASH_MISMATCH"}),
             (GATE_CASES[2], gz[:-9], manifest, {"DOWNLOAD_TRUNCATED"}),
             (GATE_CASES[3], gz + b"\0", manifest, {"DOWNLOAD_OVERSIZED"}),
             (GATE_CASES[4], gz, {**smaller, "compressed": manifest["compressed"]}, {"DOWNLOAD_OVERSIZED"}))
    codes = {}
    for case, data, doc, allowed in cases:
        codes[case] = refused(data, doc)
        if codes[case] not in allowed:
            problems.append(f"a {case} download answered {codes[case]}, not {sorted(allowed)}")
    if problems:
        raise Fail("; ".join(problems))
    return gz, manifest, {"bytes": len(gz), "sha256": sha256(gz), "raw_bytes": len(raw), "refusals": codes}


def import_into(b: Client, gz_path: Path, manifest: dict[str, Any], raw: bytes, ex: dict[str, Any], a: Client,
                world: str, versions: list[int], actor: str) -> str:
    """Hand the ``.rwb.gz`` to engine ``b`` with ``render/download.py``'s ``fetch`` (which checks it against its
    manifest before anything is imported), then prove the move: a new world with the same versions, every file's
    sha256 equal to engine ``a``'s, the same content fingerprint, and a plain ``.rwb`` reimport that answers the same
    world with ``already: true``. Answers the new world's id."""
    download = download_tools()
    try:
        first = download.fetch(str(gz_path), manifest, url=b.e.url, key=b.e.key, actor=actor)["import"]
    except download.RenderRefusal as refusal:
        raise Fail(f"fetch into the second engine was refused {refusal.code}: {refusal.message}") from None
    new = first.get("world")
    if not new or new == world:
        raise Fail(f"the import answered world {new}")
    if (first.get("imported") or {}).get("already") is not False:
        raise Fail(f"the first import says already {json.dumps((first.get('imported') or {}).get('already'))}")
    slot = b.upload([("bundle.rwb", raw)])[0]
    again = b.ok("world_import", *b.post("/render/worlds/import", {"bundle": {"url": slot["url"], "bytes": len(raw)}}))
    if again.get("world") != new or (again.get("imported") or {}).get("already") is not True:
        raise Fail(f"reimporting answered world {again.get('world')}, already {(again.get('imported') or {}).get('already')}")
    history = b.ok("world_history", *b.get(f"/render/worlds/{new}"))
    if [v.get("version") for v in history.get("versions") or []] != versions:
        raise Fail(f"the imported world has versions {[v.get('version') for v in history.get('versions') or []]}")
    for n in versions:
        if b.world_files(new, n) != a.world_files(world, n):
            raise Fail(f"version {n}'s paths, sizes or sha256 differ between the two engines")
    ex2 = b.ok("world_export", *b.post(f"/render/worlds/{new}/export", {"versions": "all"}))
    if ex2.get("content") != ex["content"]:
        raise Fail(f"the second engine's content fingerprint {ex2.get('content')} is not {ex['content']}")
    return new


def second_engine_fresh(b: Client, wait_s: int, ops: tuple[str, ...]) -> str:
    """The second engine answers, the ops are available and its library catalogue is empty (a fresh instance)."""
    b.health(wait_s)
    b.list_ops()
    b.require(ops)
    status, doc = b.get("/render/library/collections")
    rows = (doc or {}).get("collections") if isinstance(doc, dict) else None
    if status != 200 or rows:
        raise Fail(f"the second engine's library catalogue is not empty ({status}, {len(rows or [])} collections): not a fresh instance")
    return f"the second engine answers, {', '.join(ops)} are available, its library catalogue is empty"


# -- command line ------------------------------------------------------------------------------------------------

def engine_args(ap: argparse.ArgumentParser) -> None:
    """The flags every example driver takes: one engine, an optional fresh second one, the run's folder and limits."""
    ap.add_argument("--url", default="http://127.0.0.1:8080")
    ap.add_argument("--tenants-file", help="the engine's tenants.json; its first key is used and never printed")
    ap.add_argument("--key-env", default="RENDER_KEY", help="the variable holding the key when no tenants file is given")
    ap.add_argument("--second-url", help="a fresh second engine to import the .rwb.gz into and rerender there")
    ap.add_argument("--second-tenants-file")
    ap.add_argument("--second-key-env", default="RENDER_KEY_2")
    ap.add_argument("--out", default="out")
    ap.add_argument("--run", help="a label for the idempotency keys (default: the start time)")
    ap.add_argument("--wait", type=int, default=120, help="seconds /health and the tenants file may take")
    ap.add_argument("--timeout", type=int, help="an upper bound on any one call's wait in seconds (default: the call's "
                    "own deadline, its op's wall ceiling plus the engine's line)")
    ap.add_argument("--wall", type=int, help="limits.wall_s for every call (default: each op's own)")


def key_from(tenants_file: str | None, env: str, wait_s: int) -> str | None:
    """The key from a tenants file (its first key) or from an environment variable; never printed."""
    return first_key(Path(tenants_file), wait_s) if tenants_file else os.environ.get(env)


def connect(report: Report, args: argparse.Namespace, required: tuple[str, ...]) -> Client | None:
    """The first engine, checked: it answers and every op the plan needs is available. None (and a FAIL step) when not."""
    key = key_from(args.tenants_file, args.key_env, args.wait)
    if not key:
        raise SystemExit(f"FAIL no key: pass --tenants-file or set {args.key_env}")
    a = Client("a", args.url, key, report)

    def first() -> str:
        doc = a.health(args.wait)
        a.list_ops()
        a.require(required)
        report.facts["host"] = doc.get("host")
        return f"/health answered; all {len(required)} ops the plan needs are available; host {json.dumps(doc.get('host'))[:160]}"
    return a if report.step("engine", first) else None
