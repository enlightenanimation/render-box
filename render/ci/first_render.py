#!/usr/bin/env python3
"""The first-render walk: one running engine, every output opened, a verdict nobody has to take on trust.

Run it against an engine that is already serving (the Docker door, the native door or the package door):

    python3 ci/first_render.py --tenants-file <data>/tenants.json --out out --expect typst,media,chrome

Standard library only, so it runs unchanged on Linux, macOS and Windows runners. ``pypdf`` is used when it is importable
(CI installs it into a throw-away venv, never into the engine) to read a PDF's pages and words.

Every output is downloaded, checked against the sha256 in the call record and then opened here: PNG pixels are decoded
with ``zlib``, a PDF's pages are counted and its words read, and video is opened by the engine's own ``media.verify`` and
``video.frames`` ops. A step that cannot open an output fails; nothing is "probably fine". The script never prints or
writes the key or the tenants file.

Writes ``<out>/summary.md`` (a table a reader can follow without running anything), ``<out>/report.json``,
``<out>/host.json``, ``<out>/ops.json``, ``<out>/files/`` (every downloaded output, with ``SHA256SUMS``, LF line
ends on every platform) and ``<out>/calls/`` (each call that did not succeed: its whole record and the op's full log).
Exit 0 only when every step that ran passed; a skipped step is named, with its reason, in the summary.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import math
import re
import struct
import sys
import time
import traceback
import ipaddress
import urllib.error
import urllib.parse
import urllib.request
import wave
import zlib
from pathlib import Path
from typing import Any, Callable

WORDS = ("Render door check", "Page two")
RUN = str(int(time.time()))
GROUPS = {"typst", "media", "chrome", "kit"}
#: The kit's self-test measures 24 ten-second films: about 40 s on a laptop, several minutes on a two-core runner.
KIT_WAIT_S = 1200
_SIGNED_LINK = re.compile(
    r"""https?://[^\s"'<>\\?#]+\?(?:[^\s"'<>\\#]*&)?(?:sig|signature|x-amz-signature)=[^\s"'<>\\#,;)\]}]*""",
    re.IGNORECASE,
)


class Fail(Exception):
    """A step's own verdict: what did not open or did not match, in one sentence."""


def write_lf(path: Path, text: str) -> None:
    """``text`` as UTF-8 with LF line ends on every platform (text mode on Windows would write CRLF)."""
    path.write_text(text, encoding="utf-8", newline="\n")


def redact_signed_links(text: str) -> str:
    return _SIGNED_LINK.sub("[signed URL omitted]", text)


def write_json_receipt(path: Path, doc: Any, *, sort_keys: bool = False) -> None:
    """Save JSON evidence without carrying the signed URLs used for transfers."""
    write_lf(path, redact_signed_links(json.dumps(doc, indent=1, sort_keys=sort_keys)))


# -- HTTP -----------------------------------------------------------------------------------------------------------------

class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """A keyed request never follows a redirect: urllib would send the key on to whatever host the answer names."""

    def redirect_request(self, *_args: Any, **_kwargs: Any) -> None:
        return None


_KEYED_OPENER = urllib.request.build_opener(_NoRedirect)


def key_may_go_to(url: str) -> bool:
    """Whether a request carrying the key may go to ``url``: https, or plain http to this computer's own loopback (the
    rule ``render/download.py`` keeps), so the key is never sent in the clear."""
    parts = urllib.parse.urlsplit(url)
    if parts.scheme == "https":
        return True
    if parts.scheme != "http":
        return False
    if parts.hostname == "localhost":
        return True
    try:
        return ipaddress.ip_address(parts.hostname or "").is_loopback
    except ValueError:
        return False


class Engine:
    def __init__(self, url: str, key: str | None = None) -> None:
        self.url, self.key = url.rstrip("/"), key

    def raw(self, method: str, path: str, *, body: bytes | None = None, key: str | None = None,
            headers: dict[str, str] | None = None, timeout: int = 240) -> tuple[int, bytes]:
        use = self.key if key is None else key
        target = path if path.startswith("http") else self.url + path
        if use and not key_may_go_to(target):
            raise Fail(f"the engine's address must be https, or http on this computer (127.0.0.1, ::1, localhost), "
                       f"to send it the key: {urllib.parse.urlsplit(target).scheme}://{urllib.parse.urlsplit(target).hostname}")
        head = {**({"Authorization": "Bearer " + use} if use else {}), **(headers or {})}
        req = urllib.request.Request(target, data=body, method=method, headers=head)
        try:
            with (_KEYED_OPENER.open if use else urllib.request.urlopen)(req, timeout=timeout) as response:
                return response.status, response.read()
        except urllib.error.HTTPError as error:
            return error.code, error.read()

    def json(self, method: str, path: str, doc: Any = None, **kw: Any) -> tuple[int, Any]:
        status, body = self.raw(method, path, body=None if doc is None else json.dumps(doc).encode(), **kw)
        try:
            return status, json.loads(body or b"null")
        except ValueError:
            return status, {"unreadable": body[:200].decode("utf-8", "replace")}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


# -- opening what the engine returns ----------------------------------------------------------------------------------------

def read_png(data: bytes) -> tuple[int, int, list[bytes]]:
    """A PNG's size and its rows as 8-bit RGB (three bytes a pixel, transparency over white). All five filters."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise Fail("not a PNG: the signature is wrong")
    pos, header, palette, idat = 8, None, b"", []
    while pos + 8 <= len(data):
        size, kind = struct.unpack(">I4s", data[pos:pos + 8])
        chunk = data[pos + 8:pos + 8 + size]
        if kind == b"IHDR":
            header = struct.unpack(">IIBBBBB", chunk)
        elif kind == b"PLTE":
            palette = chunk
        elif kind == b"IDAT":
            idat.append(chunk)
        pos += 12 + size
    if header is None or not idat:
        raise Fail("the PNG has no header or no image data")
    width, height, depth, color, _, _, interlace = header
    if depth != 8 or interlace != 0 or color not in (0, 2, 3, 4, 6):
        raise Fail(f"unsupported PNG layout (depth {depth}, colour type {color}, interlace {interlace})")
    step = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color]
    raw = zlib.decompress(b"".join(idat))
    stride = width * step
    if len(raw) != height * (stride + 1):
        raise Fail(f"the PNG's data is {len(raw)} bytes, not the {height * (stride + 1)} its size needs")
    rows, prev = [], bytearray(stride)
    for y in range(height):
        base = y * (stride + 1)
        kind, line = raw[base], bytearray(raw[base + 1:base + 1 + stride])
        if kind == 1:
            for i in range(step, stride):
                line[i] = (line[i] + line[i - step]) & 255
        elif kind == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif kind == 3:
            for i in range(stride):
                left = line[i - step] if i >= step else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 255
        elif kind == 4:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                b, c = prev[i], (prev[i - step] if i >= step else 0)
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        elif kind != 0:
            raise Fail(f"the PNG uses an unknown filter {kind}")
        prev = line
        rows.append(bytes(_rgb(line, color, palette)))
    return width, height, rows


def _rgb(line: bytearray, color: int, palette: bytes) -> bytearray:
    if color == 2:
        return line
    out = bytearray()
    if color == 0:
        for v in line:
            out += bytes((v, v, v))
    elif color == 3:
        for v in line:
            out += palette[3 * v:3 * v + 3]
    elif color == 4:
        for i in range(0, len(line), 2):
            v, a = line[i], line[i + 1]
            out += bytes(3 * [(v * a + 255 * (255 - a)) // 255])
    else:
        for i in range(0, len(line), 4):
            a = line[i + 3]
            out += bytes((line[i + k] * a + 255 * (255 - a)) // 255 for k in range(3))
    return out


def png_stats(data: bytes) -> dict[str, Any]:
    width, height, rows = read_png(data)
    dark = white = 0
    total = [0, 0, 0]
    for row in rows:
        for i in range(0, len(row), 3):
            r, g, b = row[i], row[i + 1], row[i + 2]
            total[0] += r
            total[1] += g
            total[2] += b
            if r < 100 and g < 100 and b < 100:
                dark += 1
            elif r > 240 and g > 240 and b > 240:
                white += 1
    n = width * height
    return {"width": width, "height": height, "pixels": n, "dark": dark, "white_share": round(white / n, 3),
            "mean_rgb": [round(t / n) for t in total]}


def pdf_facts(data: bytes) -> dict[str, Any]:
    """Pages and words of a PDF: pypdf when importable, else the page objects counted in the bytes (words unread)."""
    if not data.startswith(b"%PDF-"):
        raise Fail("not a PDF: the header is wrong")
    counted = len(re.findall(rb"/Type\s*/Page(?![a-zA-Z])", data))
    try:
        from pypdf import PdfReader
    except ImportError:
        return {"pages": counted or None, "counted": counted, "text": None, "reader": "byte count (pypdf is not installed)"}
    reader = PdfReader(io.BytesIO(data))
    text = "\n".join((page.extract_text() or "") for page in reader.pages)
    if counted and counted != len(reader.pages):
        raise Fail(f"pypdf reads {len(reader.pages)} pages but the file holds {counted} page objects")
    return {"pages": len(reader.pages), "counted": counted, "text": text, "reader": "pypdf"}


def sine_wav(seconds: int = 1, rate: int = 48000) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(struct.pack("<h", int(8000 * math.sin(2 * math.pi * 440 * i / rate))) for i in range(rate * seconds)))
    return buf.getvalue()


def animated_gif(width: int = 320, height: int = 240, frames: int = 10, centis: int = 20) -> bytes:
    """A green page with a dark box that moves, as a GIF (so the engine's own FFmpeg makes the video from it).

    Palette: 0 is #22aa66, 1 a dark grey, 2 white, 3 red. The LZW stream is the plain one: a clear code before every two
    pixels, so the code size never grows and no table is built.
    """
    out = bytearray(b"GIF89a" + struct.pack("<HHBBB", width, height, 0xF1, 0, 0))
    out += bytes([0x22, 0xAA, 0x66, 0x20, 0x20, 0x20, 0xFF, 0xFF, 0xFF, 0xDD, 0x22, 0x22])
    out += b"\x21\xFF\x0BNETSCAPE2.0\x03\x01\x00\x00\x00"
    for f in range(frames):
        x0, y0 = 20 + 20 * f, 100
        out += b"\x21\xF9\x04\x00" + struct.pack("<H", centis) + b"\x00\x00"
        out += b"\x2C" + struct.pack("<HHHHB", 0, 0, width, height, 0) + b"\x02"
        bits, nbits, data = 0, 0, bytearray()

        def put(code: int) -> None:
            nonlocal bits, nbits
            bits |= code << nbits
            nbits += 3
            while nbits >= 8:
                data.append(bits & 255)
                bits >>= 8
                nbits -= 8

        pixels = bytearray(width * height)
        for y in range(y0, y0 + 40):
            pixels[y * width + x0:y * width + x0 + 60] = b"\x01" * 60
        for i in range(0, len(pixels), 2):
            put(4)
            put(pixels[i])
            put(pixels[i + 1])
        put(4)
        put(5)
        if nbits:
            data.append(bits & 255)
        for i in range(0, len(data), 255):
            block = data[i:i + 255]
            out += bytes([len(block)]) + block
        out += b"\x00"
    return bytes(out) + b"\x3B"


CAPTURE_PAGE = (b'<!doctype html><html><body style="margin:0;background:#22aa66"><div id="root" data-composition-id="main" '
                b'data-width="320" data-height="240" data-duration="1" style="width:320px;height:240px">'
                b'<div style="position:absolute;left:60px;top:90px;width:200px;height:60px;background:#202020;color:#fff">box</div>'
                b'</div></body></html>')
TYPST_DOC = ('#set page(width: 200mm, height: 100mm)\n= Render door check\nThis page was typeset by the engine.\n'
             '#pagebreak()\n#text(size: 24pt)[Page two]\n').encode()


# -- the walk -------------------------------------------------------------------------------------------------------------

class Walk:
    def __init__(self, engine: Engine, out: Path, expect: set[str], arch: str | None, require_text: bool) -> None:
        self.e, self.out, self.expect, self.arch, self.require_text = engine, out, expect, arch, require_text
        self.steps: list[dict[str, Any]] = []
        self.files: dict[str, str] = {}
        self.ops: dict[str, dict[str, Any]] = {}
        self.host: dict[str, Any] = {}

    # recording
    def record(self, step: str, result: str, detail: str, **extra: Any) -> None:
        detail = redact_signed_links(detail)
        self.steps.append({"step": step, "result": result, "detail": detail, **extra})
        print(f"{result} {step}: {detail}", flush=True)

    def run(self, step: str, fn: Callable[[], tuple[str, dict[str, Any]] | None]) -> None:
        try:
            got = fn()
        except Fail as failure:
            self.record(step, "FAIL", str(failure))
        except Exception as error:  # a step that crashes is a failed step, with where
            tail = traceback.format_exc().strip().splitlines()[-1]
            self.record(step, "FAIL", f"{type(error).__name__} while running the step: {tail[:300]}")
        else:
            if got is not None:
                self.record(step, "PASS", got[0], **got[1])

    def skip(self, step: str, reason: str) -> None:
        self.record(step, "SKIP", reason)

    # engine calls
    def usable(self, name: str) -> str | None:
        """None when the op can be called, else why not."""
        row = self.ops.get(name)
        if row is None:
            return f"{name} is not in the engine's table"
        if row.get("available", True) and not row.get("unavailable"):
            return None
        return f"{name} is listed unavailable: {json.dumps(row.get('unavailable'))[:300]}"

    def upload(self, name: str, data: bytes) -> dict[str, Any]:
        status, doc = self.e.json("POST", "/render/uploads", {"files": [{"name": name, "sha256": sha256(data), "bytes": len(data)}]})
        if status != 200 or not doc.get("uploads"):
            raise Fail(f"POST /render/uploads answered {status}: {json.dumps(doc)[:200]}")
        slot = doc["uploads"][0]
        if not slot.get("present"):
            status, body = self.e.raw("PUT", slot["upload_url"], body=data, key="", headers={"x-ms-blob-type": "BlockBlob"})
            if status >= 300:
                raise Fail(f"uploading {name} answered {status}: {body[:200].decode('utf-8', 'replace')}")
        return {"name": name, "url": slot["url"], "sha256": sha256(data), "bytes": len(data)}

    def call(self, op: str, inputs: list[dict[str, Any]], params: dict[str, Any], tag: str, *, via_mcp: bool = False,
             wait_s: int = 600) -> dict[str, Any]:
        why = self.usable(op)
        if why:
            raise Fail(why)
        body = {"schema": "render.call.v2", "op": op, "op_version": self.ops[op]["version"], "idempotency_key": f"door-{RUN}-{tag}",
                "inputs": inputs, "params": params}
        if via_mcp:
            results = self.tool("docs_list", {"q": op})
            for path in results.get("skills", []):
                skill = self.tool("docs_get", {"path": path})
                if op in skill.get("skill_ops", []) and skill.get("skill_receipt"):
                    body["skill_receipt"] = skill["skill_receipt"]
                    break
            else:
                raise Fail(f"No skill for {op} in the installed guidebook")
            rec = self.tool("call_start", body)
        else:
            status, rec = self.e.json("POST", "/render/calls", body)
            if status >= 300 or "call_id" not in rec:
                raise Fail(f"{op} was refused ({status}): {json.dumps(rec)[:300]}")
        deadline = time.time() + wait_s
        while rec.get("state") in ("queued", "running") and time.time() < deadline:
            rec = self.tool("call_wait", {"call_id": rec["call_id"], "seconds": 45}) if via_mcp \
                else self.e.json("POST", f"/render/calls/{rec['call_id']}/wait?seconds=45")[1]
        if rec.get("state") != "succeeded":
            kept = self.keep_failed(tag, rec)
            raise Fail(f"{op} ended {rec.get('state')}: {json.dumps(rec.get('error'))}{kept}")
        return rec

    def keep_failed(self, tag: str, rec: dict[str, Any]) -> str:
        """Keep the failed call's receipt without signed links, and download the op's full
        log (``<tag>.log``, the call's ``run/calls/<id>.log`` output), so a reason the one-line error cuts short can
        still be read. Returns where they went, for the step's detail."""
        folder = self.out / "calls"
        folder.mkdir(parents=True, exist_ok=True)
        write_json_receipt(folder / f"{tag}.json", rec)
        kept = [f"calls/{tag}.json"]
        for output in rec.get("outputs") or []:
            if str(output.get("path", "")).endswith(".log") and output.get("url"):
                try:
                    status, body = self.e.raw("GET", output["url"], key="")
                except OSError as error:
                    kept.append(f"log unread ({type(error).__name__})")
                    continue
                if status == 200:
                    (folder / f"{tag}.log").write_bytes(body)
                    kept.append(f"calls/{tag}.log")
                else:
                    kept.append(f"log answered {status}")
        return " (kept: " + ", ".join(kept) + ")"

    def fetch(self, rec: dict[str, Any], suffix: str) -> tuple[str, bytes]:
        """One output of the call by its name's ending: downloaded, its sha256 checked against the record, saved."""
        match = [o for o in rec.get("outputs", []) if str(o["path"]).lower().endswith(suffix)]
        if not match:
            raise Fail(f"the call has no output ending {suffix}: {[o['path'] for o in rec.get('outputs', [])]}")
        return self.take(match[0])

    def take(self, output: dict[str, Any]) -> tuple[str, bytes]:
        status, body = self.e.raw("GET", output["url"], key="")
        if status != 200:
            raise Fail(f"downloading {output['path']} answered {status}")
        if sha256(body) != output["sha256"]:
            raise Fail(f"{output['path']}: the downloaded bytes' sha256 differs from the call record's")
        name = f"{len(self.files):02d}-{Path(output['path']).name}"
        (self.out / "files").mkdir(parents=True, exist_ok=True)
        (self.out / "files" / name).write_bytes(body)
        self.files[name] = output["sha256"]
        return name, body

    def mcp(self, method: str, params: dict[str, Any] | None = None) -> Any:
        status, doc = self.e.json("POST", "/render/mcp", {"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}})
        if status != 200 or "result" not in doc:
            raise Fail(f"MCP {method} answered {status}: {json.dumps(doc)[:300]}")
        return doc["result"]

    def tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        return json.loads(self.mcp("tools/call", {"name": name, "arguments": arguments})["content"][0]["text"])

    # opening video the way a viewer would: the engine's own ops, no FFmpeg on this machine
    def open_video(self, body: bytes, name: str, tag: str, expect: dict[str, Any]) -> dict[str, Any]:
        clip = self.upload(name, body)
        verify = self.call("media.verify", [clip], {"file": name, **expect}, f"verify-{tag}")
        _, raw = self.fetch(verify, "verify.json")
        report = json.loads(raw)
        if not report.get("passed"):
            raise Fail(f"media.verify: the file did not pass: {report.get('failures')} {json.dumps(report.get('checks'))[:300]}")
        decode = report.get("decode") or {}
        seeks = [s for s in report.get("seeks", []) if s.get("ok")]
        if decode.get("error") or not decode.get("video_frames") or len(seeks) != 3:
            raise Fail(f"media.verify: decode {json.dumps(decode)[:200]}, {len(seeks)} of 3 pictures decoded")
        frames = self.call("video.frames", [clip], {"video": name, "times": [0.5], "format": "png"}, f"frames-{tag}")
        _, picture = self.fetch(frames, ".png")
        stats = png_stats(picture)
        return {"verify": report, "frame": stats}

    # the steps
    def health(self, wait_s: int) -> None:
        deadline, last = time.time() + wait_s, "no answer"
        while time.time() < deadline:
            try:
                status, doc = self.e.json("GET", "/health")
                if status == 200:
                    self.record("health", "PASS", f"/health answered within {wait_s} s: {json.dumps(doc)[:160]}")
                    return
                last = f"status {status}"
            except OSError as error:
                last = type(error).__name__
            time.sleep(1)
        self.record("health", "FAIL", f"/health did not answer in {wait_s} s ({last})")
        raise SystemExit(self.finish())

    def listing(self) -> None:
        def refused() -> tuple[str, dict[str, Any]]:
            none = self.e.json("GET", "/render/ops", key="")[0]
            wrong = self.e.json("GET", "/render/ops", key="x" * 43)[0]
            if none not in (401, 403) or wrong not in (401, 403):
                raise Fail(f"no key answered {none} and a wrong key {wrong}: both must be refused (401 or 403)")
            return f"no key refused ({none}), wrong key refused ({wrong})", {}

        def listed() -> tuple[str, dict[str, Any]]:
            status, doc = self.e.json("GET", "/render/ops")
            if status != 200 or not doc.get("ops"):
                raise Fail(f"GET /render/ops with the key answered {status}")
            self.ops = {row["name"]: row for row in doc["ops"]}
            self.host = doc.get("host") or {}
            write_json_receipt(self.out / "ops.json", doc)
            write_json_receipt(self.out / "host.json", self.host)
            if not self.host:
                raise Fail("GET /render/ops carries no host block")
            down = {n: r.get("unavailable") for n, r in self.ops.items() if r.get("unavailable") or not r.get("available", True)}
            for name, why in sorted(down.items()):
                print(f"INFO unavailable {name}: {json.dumps(why)[:200]}", flush=True)
            return f"{len(self.ops)} ops listed, {len(self.ops) - len(down)} available, {len(down)} unavailable; host {json.dumps(self.host)[:200]}", {}

        self.run("keys", refused)
        self.run("ops", listed)
        if not self.ops:
            raise SystemExit(self.finish())

    def host_arch(self) -> None:
        def check() -> tuple[str, dict[str, Any]]:
            arch = self.host.get("arch")
            if self.arch and arch != self.arch:
                raise Fail(f"the host block reports arch {arch}, this job runs on {self.arch}")
            return f"arch {arch}, isolation {self.host.get('isolation')}", {}
        self.run("host", check)

    def need(self, group: str, ops: tuple[str, ...]) -> str | None:
        """None to run the group; else a reason to skip. An expected group that cannot run is a failure, not a skip."""
        blocked = [w for w in (self.usable(o) for o in ops) if w]
        if not blocked:
            return None
        if group in self.expect:
            raise Fail("; ".join(blocked))
        return "not expected here and " + "; ".join(blocked)

    def typst(self) -> None:
        def go() -> tuple[str, dict[str, Any]] | None:
            skip = self.need("typst", ("typst.compile",))
            if skip:
                self.skip("typst", skip)
                return None
            doc = self.upload("door.typ", TYPST_DOC)
            png = self.call("typst.compile", [doc], {"document": "door.typ", "format": "png", "ppi": 72}, "typst-png")
            pages = sorted((o for o in png["outputs"] if str(o["path"]).endswith(".png")), key=lambda o: o["path"])
            if len(pages) != 2:
                raise Fail(f"a two-page document gave {len(pages)} PNG pages")
            shots = [png_stats(self.take(o)[1]) for o in pages]
            for s in shots:
                if not (s["dark"] > 100 and s["dark"] / s["pixels"] < 0.2 and s["white_share"] > 0.7):
                    raise Fail(f"a PNG page is not a white page with dark marks: {json.dumps(s)}")
            pdf = self.call("typst.compile", [doc], {"document": "door.typ", "format": "pdf"}, "typst-pdf")
            _, body = self.fetch(pdf, ".pdf")
            facts = pdf_facts(body)
            if facts["pages"] != 2 and not (facts["pages"] is None and not self.require_text):
                raise Fail(f"the PDF has {facts['pages']} pages, not 2")
            if facts["text"] is None:
                if self.require_text:
                    raise Fail("the PDF's words are unread: pypdf is not installed (--require-text)")
                words = "words unread (no pypdf)"
            else:
                missing = [w for w in WORDS if w not in facts["text"]]
                if missing:
                    raise Fail(f"the PDF's words lack {missing}; it reads {facts['text'][:120]!r}")
                words = f"both phrases read by {facts['reader']}"
            return (f"two PNG pages decoded ({shots[0]['width']}x{shots[0]['height']}, {shots[0]['dark']} dark pixels, white {shots[0]['white_share']}); "
                    f"PDF of {facts['pages']} pages, {words}", {"bytes": len(body), "sha256": sha256(body)})
        self.run("typst", go)

    def media(self) -> None:
        def audio() -> tuple[str, dict[str, Any]] | None:
            skip = self.need("media", ("media.transcode", "media.probe", "media.verify", "video.frames"))
            if skip:
                self.skip("media", skip)
                return None
            tone = self.upload("tone.wav", sine_wav())
            rec = self.call("media.transcode", [tone], {"input": "tone.wav", "container": "ogg", "video": "none", "audio": "opus"}, "ogg")
            name, body = self.fetch(rec, ".ogg")
            clip = self.upload("tone.ogg", body)
            probe = json.loads(self.fetch(self.call("media.probe", [clip], {"files": ["tone.ogg"]}, "probe"), "probe.json")[1])["tone.ogg"]
            stream = (probe.get("streams") or [{}])[0]
            duration = float((probe.get("format") or {}).get("duration") or 0)
            if stream.get("codec_name") != "opus" or abs(duration - 1.0) > 0.1:
                raise Fail(f"media.probe reads codec {stream.get('codec_name')}, {duration:.3f} s: expected opus, 1.0 s")
            verify = self.call("media.verify", [clip], {"file": "tone.ogg", "audio": "required"}, "verify-ogg")
            report = json.loads(self.fetch(verify, "verify.json")[1])
            if not report.get("passed") or not (report.get("decode") or {}).get("audio_seconds"):
                raise Fail(f"media.verify of the opus file: {report.get('failures')} decode {json.dumps(report.get('decode'))}")
            return (f"wav to ogg/opus, opened by media.probe and media.verify (codec opus, {duration:.3f} s, decoded "
                    f"{report['decode']['audio_seconds']} s)", {"bytes": len(body), "sha256": sha256(body)})

        def video() -> tuple[str, dict[str, Any]] | None:
            if self.usable("media.transcode") or self.usable("media.verify") or self.usable("video.frames"):
                return None  # the audio step above already failed or skipped this group by name
            gif = self.upload("source.gif", animated_gif())
            rec = self.call("media.transcode", [gif], {"input": "source.gif", "container": "webm", "video": "vp9", "audio": "none"}, "webm")
            name, body = self.fetch(rec, ".webm")
            got = self.open_video(body, "clip.webm", "webm", {"width": 320, "height": 240})
            mean = got["frame"]["mean_rgb"]
            if any(abs(m - t) > 40 for m, t in zip(mean, (0x22, 0xAA, 0x66))):
                raise Fail(f"the extracted frame's mean colour {mean} is not near the source's 34,170,102")
            v = got["verify"]
            return (f"gif to VP9 webm 320x240, media.verify passed ({v['decode']['video_frames']} frames decoded, 3 of 3 pictures), "
                    f"frame 0.5 s decoded here, mean rgb {mean}", {"bytes": len(body), "sha256": sha256(body)})
        self.run("media", audio)
        self.run("video", video)

    def chrome(self) -> None:
        def go() -> tuple[str, dict[str, Any]] | None:
            skip = self.need("chrome", ("web.capture", "media.verify", "video.frames"))
            if skip:
                self.skip("chrome", skip)
                return None
            page = self.upload("index.html", CAPTURE_PAGE)
            rec = self.call("web.capture", [page], {"fps": 1, "seconds": 1}, "capture")
            clips = [o for o in rec["outputs"] if str(o["path"]).lower().endswith((".webm", ".mp4", ".mkv"))]
            if not clips:
                raise Fail(f"web.capture left no video: {[o['path'] for o in rec['outputs']]}")
            name, body = self.take(clips[0])
            got = self.open_video(body, "capture" + Path(name).suffix, "capture", {})
            mean = got["frame"]["mean_rgb"]
            if any(abs(m - t) > 40 for m, t in zip(mean, (0x22, 0xAA, 0x66))):
                raise Fail(f"the captured frame's mean colour {mean} is not near the page's 34,170,102")
            return (f"web.capture of a plain page opened by media.verify and video.frames, {got['frame']['width']}x"
                    f"{got['frame']['height']}, mean rgb {mean}", {"bytes": len(body), "sha256": sha256(body)})
        self.run("chrome", go)

    def mcp_step(self) -> None:
        def go() -> tuple[str, dict[str, Any]]:
            info = self.mcp("initialize", {"protocolVersion": "2025-06-18"}).get("serverInfo")
            names = [t["name"] for t in self.mcp("tools/list")["tools"]]
            status, doc = self.e.json("GET", "/render/verbs")
            verbs = [v["name"] for v in doc.get("verbs", [])] if status == 200 else []
            if not names or names != verbs:
                raise Fail(f"MCP tools/list ({len(names)}) differs from GET /render/verbs ({len(verbs)}) in names or order")
            note = ""
            if not self.usable("typst.compile"):
                doc_in = self.upload("door.typ", TYPST_DOC)
                rec = self.call("typst.compile", [doc_in], {"document": "door.typ", "format": "png", "ppi": 72}, "typst-mcp", via_mcp=True)
                shot = png_stats(self.take(sorted(rec["outputs"], key=lambda o: o["path"])[0])[1])
                note = f"; a Typst call through MCP opened as {shot['width']}x{shot['height']} pixels"
            return f"initialize {json.dumps(info)}; {len(names)} tools equal the {len(verbs)} verbs in order{note}", {}
        self.run("mcp", go)

    def world(self) -> None:
        def go() -> tuple[str, dict[str, Any]]:
            def enc(b: bytes) -> str:
                return base64.b64encode(b).decode()

            status, made = self.e.json("POST", "/render/worlds", {"files": [{"path": "a.txt", "content_base64": enc(b"v0")}]})
            if status >= 300 or "world" not in made:
                raise Fail(f"creating a world answered {status}: {json.dumps(made)[:200]}")
            status, changed = self.e.json("POST", f"/render/worlds/{made['world']}/files", {"if_version": 0, "write": [{"path": "a.txt", "content_base64": enc(b"v1")}]})
            if status >= 300 or changed.get("version") != 1:
                raise Fail(f"changing the world with if_version 0 answered {status}: {json.dumps(changed)[:200]}")
            files = self.e.json("GET", f"/render/worlds/{made['world']}/files")[1].get("files", [])
            if [(f["path"], f["sha256"]) for f in files] != [("a.txt", sha256(b"v1"))]:
                raise Fail(f"reading the world back gave {json.dumps(files)[:200]}")
            return "world created, changed at version 1 and read back byte for byte", {}
        self.run("world", go)

    def kit(self) -> None:
        """The studio kit's own proof that this host measures sound the way the mix gate expects: a clean synthetic
        film passes, and each planted fault fails exactly its blockers. Runs only where asked for (``--expect kit``):
        the measures need the image's numpy, FFmpeg and whisper-cli, which a native install may lack."""
        def go() -> tuple[str, dict[str, Any]] | None:
            if "kit" not in self.expect:
                self.skip("kit", "not asked for here (--expect kit)")
                return None
            self.need("kit", ("sandbox.run",))
            sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
            from studio import kit  # standard library only: the kit lists its own sandbox-side files
            inputs = [self.upload(f["name"], Path(f["path"]).read_bytes()) for f in kit.kit_inputs()]
            rec = self.call("sandbox.run", inputs, {"runtime": "python", "entry": kit.ENTRY_NAME, "argv": ["mix-gate", "--self-test"]},
                            "kit-self-test", wait_s=KIT_WAIT_S)
            _, body = self.fetch(rec, "self_test.json")
            cases = json.loads(body)["cases"]
            wrong = [f"{c['fault'] or 'the clean film'}: {'; '.join(c['problems'])}"[:200] for c in cases if not c["ok"]]
            if wrong or not cases:
                raise Fail(f"the mix gate's self-test got {len(wrong)} of {len(cases)} cases wrong: {wrong}")
            return (f"mix gate self-test: all {len(cases)} cases as expected (kit {kit.code_digest()[:12]}, "
                    f"{round((rec.get('meters') or {}).get('wall_s') or 0)} s)", {"bytes": len(body), "sha256": sha256(body)})
        self.run("kit", go)

    def recorded(self) -> None:
        """Blender and media.evidence: what the engine says about them on this machine. Never gating."""
        for name in ("blender.render", "media.evidence"):
            row = self.ops.get(name)
            if row is None:
                state = "not in the table"
            elif self.usable(name):
                state = "unavailable: " + json.dumps(row.get("unavailable"))[:240]
            else:
                state = "available"
            self.record(f"info:{name}", "INFO", state)

    # the report
    def finish(self) -> int:
        self.out.mkdir(parents=True, exist_ok=True)
        verdicts = [s["result"] for s in self.steps]
        ok = "FAIL" not in verdicts and "PASS" in verdicts
        write_json_receipt(self.out / "report.json", {"ok": ok, "steps": self.steps, "host": self.host})
        (self.out / "files").mkdir(exist_ok=True)
        # LF on every runner: Windows' text mode wrote CRLF, and `shasum -c` then read no line (doors run 2)
        write_lf(self.out / "files" / "SHA256SUMS", "".join(f"{h}  {n}\n" for n, h in sorted(self.files.items())))
        lines = ["## First render", "", f"Result: **{'PASS' if ok else 'FAIL'}**", "", "| Step | Result | Bytes | sha256 | What was opened |", "| --- | --- | --- | --- | --- |"]
        for s in self.steps:
            lines.append("| {} | {} | {} | {} | {} |".format(s["step"], s["result"], s.get("bytes", ""), s.get("sha256", "")[:16],
                                                            str(s["detail"]).replace("|", "/").replace("\n", " ")))
        write_lf(self.out / "summary.md", "\n".join(lines) + "\n")
        print("RESULT " + ("PASS" if ok else "FAIL"), flush=True)
        return 0 if ok else 1


def first_key(path: Path, wait_s: int) -> str:
    deadline = time.time() + wait_s
    while True:
        try:
            return next(iter(json.loads(path.read_text())))
        except (OSError, ValueError, StopIteration):
            if time.time() > deadline:
                raise SystemExit(f"FAIL the tenants file {path} holds no key after {wait_s} s")
            time.sleep(1)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--url", default="http://127.0.0.1:8080")
    ap.add_argument("--tenants-file", required=True, help="the engine's tenants.json; its first key is used and never printed")
    ap.add_argument("--out", default="out")
    ap.add_argument("--expect", default="typst,media,chrome",
                    help="groups that must run: typst, media, chrome; kit also runs the studio kit's self-test")
    ap.add_argument("--arch", help="what the host block must report (x86_64, aarch64)")
    ap.add_argument("--require-text", action="store_true", help="fail when a PDF's words cannot be read")
    ap.add_argument("--wait", type=int, default=120, help="seconds /health may take")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    expect = {g.strip() for g in args.expect.split(",") if g.strip()}
    if expect - GROUPS:
        raise SystemExit(f"--expect names unknown groups: {sorted(expect - GROUPS)}")
    anon = Engine(args.url)
    walk = Walk(anon, out, expect, args.arch, args.require_text)
    walk.health(args.wait)
    anon.key = first_key(Path(args.tenants_file), args.wait)
    walk.listing()
    walk.host_arch()
    walk.typst()
    walk.media()
    walk.chrome()
    walk.mcp_step()
    walk.world()
    walk.kit()
    walk.recorded()
    return walk.finish()


if __name__ == "__main__":
    sys.exit(main())
