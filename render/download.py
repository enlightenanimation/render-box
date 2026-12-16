"""A compressed world download: a world bundle (``.rwb``, ``bundle.py``) gzipped for a person to fetch, and the
manifest that proves it on the way back in.

``world_export`` answers a plain ``.rwb``. To hand a world to someone as a file, ``pack`` writes it as ``.rwb.gz``
beside an integrity manifest, and ``fetch`` takes the ``.rwb.gz`` (a path or a link) and the manifest, restores the
exact ``.rwb`` and imports it into an engine through an upload slot and ``world_import``. The engine never sees the
compressed file: ``world_import`` of a plain ``.rwb`` stays the one way in, unchanged.

The ``.rwb.gz`` is one gzip member of the ``.rwb``: a fixed ten-byte header (``HEADER``: no flags, so no file name;
mtime 0; XFL 0; OS 255, unknown), raw deflate at level 6, then CRC-32 and the size. The same ``.rwb`` packs to the
same bytes with the same zlib. The manifest, ``render.world_download.v1``, is JSON (written with sorted keys)::

    {"kind": "render.world_download.v1", "name": "<file>.rwb.gz",
     "compressed": {"bytes": n, "sha256": h}, "raw": {"bytes": n, "sha256": h},
     "bundle": "<the .rwb's bundle id>", "content": "<its content fingerprint>"}

Reading one back trusts nothing before it is checked, in this order (``unpack``): the compressed file has exactly
``compressed.bytes`` bytes and that sha256 (``verify``); it inflates, as a stream, never past ``raw.bytes`` (so a gzip
bomb stops at the expected size, whatever its manifest says); the result has exactly ``raw.bytes`` bytes and that
sha256; and it is a world bundle whose bundle id and ``content`` are the manifest's (``bundle.read``). Each failure is
one ``RenderRefusal`` (400) by name:

- ``DOWNLOAD_MANIFEST_INVALID``: the manifest is not a ``render.world_download.v1``.
- ``DOWNLOAD_TRUNCATED``: fewer bytes than the manifest says, compressed or inflated, or a gzip member that stops.
- ``DOWNLOAD_OVERSIZED``: more bytes than the manifest says, compressed or inflated.
- ``DOWNLOAD_HASH_MISMATCH``: the right size and another sha256, compressed or inflated.
- ``DOWNLOAD_CORRUPT``: not one well-formed gzip member (a bad header, bad deflate data, a CRC or size trailer that
  does not match, or bytes after the member).
- ``DOWNLOAD_CONTENT_MISMATCH``: the inflated file is not a world bundle, or not the bundle and ``content`` named.
- ``DOWNLOAD_FAILED``: a link or upload slot that did not answer (HTTP layer only; the message names no link).

The checks are pure functions on binary streams (``pack``, ``check_manifest``, ``verify``, ``inflate``, ``unpack``)
and touch no network and no store. The HTTP layer over them (``download``, ``import_raw``, ``fetch``) uses the
standard library only, and ``main`` runs the two local commands ``render world pack`` and ``render world fetch``
(dispatched by ``cli.entry``).
"""
from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
import os
import re
import struct
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zlib
from pathlib import Path
from typing import Any, BinaryIO, Callable, Mapping, Sequence, TextIO

from . import bundle
from .protocol import SHA256_RE, RenderRefusal

KIND = "render.world_download.v1"
SUFFIX = ".rwb.gz"
LEVEL = 6
#: The gzip header ``pack`` writes: magic, deflate, no flags, mtime 0, XFL 0, OS 255 (unknown).
HEADER = b"\x1f\x8b\x08\x00\x00\x00\x00\x00\x00\xff"
CHUNK_BYTES = 1024 * 1024
#: A link, upload slot or engine that does not answer in this long is ``DOWNLOAD_FAILED``.
TIMEOUT_S = 300.0
#: A manifest's ``name``: a plain file name, no folder.
NAME_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,200}\.rwb\.gz")
MANIFEST_FIELDS = frozenset({"kind", "name", "compressed", "raw", "bundle", "content"})


def _refuse(code: str, message: str) -> RenderRefusal:
    return RenderRefusal(code, message[:500])


class _Head:
    """Keeps the start of a ``.rwb`` as it streams past, its first block and the ``manifest.json`` that block
    announces, so the bundle is checked (``bundle.read``) without holding the whole file."""

    def __init__(self) -> None:
        self.data, self.want = bytearray(), bundle.BLOCK
        self.fault: RenderRefusal | None = None   # kept for ``identity``, so the stream's own checks come first

    def feed(self, chunk: bytes) -> None:
        while chunk and self.fault is None and len(self.data) < self.want:
            take = chunk[:self.want - len(self.data)]
            self.data += take
            chunk = chunk[len(take):]
            if self.want == bundle.BLOCK and len(self.data) == bundle.BLOCK:
                try:
                    self.want += bundle.manifest_size(bytes(self.data))
                except RenderRefusal as refusal:   # BUNDLE_INVALID: the first block is not a bundle's header
                    self.fault = refusal

    def identity(self, total: int) -> tuple[str, str]:
        """``(bundle id, content)`` of the ``.rwb`` of ``total`` bytes this head began; ``BUNDLE_INVALID`` when it is
        not a whole world bundle."""
        if self.fault is not None:
            raise self.fault
        if len(self.data) < self.want:
            raise RenderRefusal("BUNDLE_INVALID", "the bundle is not a world bundle this engine reads: it ends "
                                "before its manifest.json does")
        doc, bundle_id = bundle.read(bytes(self.data[bundle.BLOCK:]), total)
        return bundle_id, doc["content"]


#: The largest ``.rwb`` a bundle can be (``bundle.BUNDLE_MAX_BYTES`` of files, its manifest, a header and padding block
#: per member and the archive's end), so a manifest cannot have the fetcher inflate more than any bundle holds.
RAW_MAX_BYTES = (bundle.BUNDLE_MAX_BYTES + bundle.MANIFEST_MAX_BYTES + (bundle.BUNDLE_MAX_FILES + 1) * 2 * bundle.BLOCK
                 + 2 * 10240)


def check_manifest(doc: Any) -> dict[str, Any]:
    """``doc`` when it is a ``render.world_download.v1``, else ``DOWNLOAD_MANIFEST_INVALID``."""
    def sized(part: Any) -> bool:
        return (isinstance(part, dict) and set(part) == {"bytes", "sha256"} and isinstance(part["bytes"], int)
                and not isinstance(part["bytes"], bool) and part["bytes"] > 0 and isinstance(part["sha256"], str)
                and bool(SHA256_RE.fullmatch(part["sha256"])))

    ok = (isinstance(doc, dict) and set(doc) == MANIFEST_FIELDS and doc["kind"] == KIND
          and isinstance(doc["name"], str) and bool(NAME_RE.fullmatch(doc["name"]))
          and sized(doc["compressed"]) and sized(doc["raw"]) and doc["raw"]["bytes"] % bundle.BLOCK == 0
          and doc["raw"]["bytes"] <= RAW_MAX_BYTES
          and all(isinstance(doc[k], str) and SHA256_RE.fullmatch(doc[k]) for k in ("bundle", "content")))
    if not ok:
        raise _refuse("DOWNLOAD_MANIFEST_INVALID", f"the manifest is not a {KIND}: {{kind, name (a file name ending "
                      f"{SUFFIX}), compressed: {{bytes, sha256}}, raw: {{bytes, sha256}} (a whole number of "
                      f"{bundle.BLOCK}-byte blocks), bundle, content}}")
    return doc


def pack(src: BinaryIO, dst: BinaryIO, *, name: str | None = None) -> dict[str, Any]:
    """Writes the ``.rwb`` read from ``src`` to ``dst`` as ``.rwb.gz`` and answers its manifest; ``name`` is the file
    name it records (default ``<bundle id>.rwb.gz``). ``BUNDLE_INVALID`` when ``src`` is not a world bundle, and then
    ``dst`` holds a partial file for the caller to discard."""
    head, raw_hash, packed_hash = _Head(), hashlib.sha256(), hashlib.sha256()
    deflate = zlib.compressobj(LEVEL, zlib.DEFLATED, -zlib.MAX_WBITS)   # raw deflate: the header is ours
    crc = raw_bytes = packed_bytes = 0

    def emit(data: bytes) -> None:
        nonlocal packed_bytes
        dst.write(data)
        packed_hash.update(data)
        packed_bytes += len(data)

    emit(HEADER)
    while chunk := src.read(CHUNK_BYTES):
        head.feed(chunk)
        raw_hash.update(chunk)
        crc = zlib.crc32(chunk, crc)
        raw_bytes += len(chunk)
        emit(deflate.compress(chunk))
    emit(deflate.flush() + struct.pack("<II", crc, raw_bytes & 0xFFFFFFFF))
    bundle_id, content = head.identity(raw_bytes)
    return check_manifest({"kind": KIND, "name": f"{bundle_id}{SUFFIX}" if name is None else name,
                           "bundle": bundle_id, "content": content,
                           "compressed": {"bytes": packed_bytes, "sha256": packed_hash.hexdigest()},
                           "raw": {"bytes": raw_bytes, "sha256": raw_hash.hexdigest()}})


def _sized(what: str, seen: int, want: int, digest: str, expected: str) -> None:
    """The one size-then-hash rule for both the compressed and the inflated file."""
    if seen < want:
        raise _refuse("DOWNLOAD_TRUNCATED", f"the {what} file is {seen} bytes, short of the manifest's {want}")
    if seen > want:
        raise _refuse("DOWNLOAD_OVERSIZED", f"the {what} file runs past the manifest's {want} bytes")
    if digest != expected:
        raise _refuse("DOWNLOAD_HASH_MISMATCH", f"the {what} file's sha256 is {digest}, not the manifest's {expected}")


def verify(src: BinaryIO, manifest: Mapping[str, Any]) -> None:
    """The compressed file read from ``src`` is ``manifest.compressed``: its size (reading at most one byte past it)
    and its sha256."""
    want, digest, seen = manifest["compressed"]["bytes"], hashlib.sha256(), 0
    while seen <= want and (chunk := src.read(min(CHUNK_BYTES, want + 1 - seen))):
        digest.update(chunk)
        seen += len(chunk)
    _sized("compressed", seen, want, digest.hexdigest(), manifest["compressed"]["sha256"])


def inflate(src: BinaryIO, dst: BinaryIO, manifest: Mapping[str, Any]) -> dict[str, Any]:
    """Inflates the ``.rwb.gz`` read from ``src`` into ``dst``, never writing or holding more than ``raw.bytes``
    (each step asks zlib for at most one byte past what is left), and checks the result against the manifest: its
    size, its sha256, and its bundle id and ``content``. Answers ``{bundle, content, bytes, sha256}``."""
    want = manifest["raw"]["bytes"]
    gunzip = zlib.decompressobj(16 + zlib.MAX_WBITS)   # one gzip member; zlib checks the CRC and size trailer
    head, digest, written = _Head(), hashlib.sha256(), 0
    try:
        data, ended = b"", False
        while not gunzip.eof:
            if not data and not ended:
                data = src.read(CHUNK_BYTES)
                ended = not data
            piece = gunzip.decompress(data, want - written + 1)   # b"" input flushes what zlib still holds
            data = gunzip.unconsumed_tail
            if written + len(piece) > want:
                raise _refuse("DOWNLOAD_OVERSIZED", f"the file inflates past the manifest's {want} raw bytes")
            if piece:
                dst.write(piece)
                digest.update(piece)
                head.feed(piece)
                written += len(piece)
            elif ended and not data:
                break   # no input left and nothing more comes out: the member stops early
        if gunzip.eof and (gunzip.unused_data or src.read(1)):
            raise _refuse("DOWNLOAD_CORRUPT", "the file holds bytes after its gzip member")
    except zlib.error as error:
        raise _refuse("DOWNLOAD_CORRUPT", f"the file is not one well-formed gzip member ({error})") from None
    if not gunzip.eof:
        raise _refuse("DOWNLOAD_TRUNCATED", "the gzip member stops before its end")
    _sized("inflated", written, want, digest.hexdigest(), manifest["raw"]["sha256"])
    try:
        bundle_id, content = head.identity(written)
    except RenderRefusal as refusal:
        raise _refuse("DOWNLOAD_CONTENT_MISMATCH", f"the inflated file is not a world bundle: {refusal.message}") \
            from None
    if (bundle_id, content) != (manifest["bundle"], manifest["content"]):
        raise _refuse("DOWNLOAD_CONTENT_MISMATCH", f"the inflated file is bundle {bundle_id} with content {content}, "
                      f"not the manifest's {manifest['bundle']} with {manifest['content']}")
    return {"bundle": bundle_id, "content": content, "bytes": written, "sha256": digest.hexdigest()}


def unpack(src: BinaryIO, dst: BinaryIO, manifest: Any) -> dict[str, Any]:
    """``check_manifest``, ``verify``, then (from the start of ``src`` again) ``inflate``: the exact ``.rwb``."""
    manifest = check_manifest(manifest)
    verify(src, manifest)
    src.seek(0)
    return inflate(src, dst, manifest)


# The HTTP layer: the standard library only. A link is never put in a message, since it may be signed.

class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """A redirect answered as the error it is: a call carrying the engine's key never follows one, since urllib would
    send the key on to whatever host the answer names."""

    def redirect_request(self, *_args: Any, **_kwargs: Any) -> None:
        return None


_ENGINE_OPENER = urllib.request.build_opener(_NoRedirect)


def _open(request: urllib.request.Request,
          opener: Callable[..., Any] | None = None) -> tuple[int, bytes, Any, str | None]:
    """``(status, body, response, error code)``: the body unread for a 2xx (the caller streams ``response``), read for
    an error, when ``response`` is None and the error code is the answer's ``x-ms-error-code`` (Blob's and the local
    blob route's, e.g. ``AuthenticationFailed``) or None. ``opener`` defaults to ``urllib.request.urlopen``, looked up
    at each call."""
    try:
        response = (opener or urllib.request.urlopen)(request, timeout=TIMEOUT_S)  # noqa: S310 - http(s) only
        return response.status, b"", response, None
    except urllib.error.HTTPError as error:
        code = error.headers.get("x-ms-error-code") if error.headers is not None else None
        return error.code, error.read(), None, code if isinstance(code, str) and re.fullmatch(r"\w{1,64}", code) else None
    except (urllib.error.URLError, OSError) as error:
        reason = getattr(error, "reason", None) or type(error).__name__
        raise _refuse("DOWNLOAD_FAILED", f"the {request.get_method()} did not answer ({reason})") from None


def _loopback(host: str | None) -> bool:
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host or "").is_loopback
    except ValueError:
        return False


def _web(url: Any) -> bool:
    return isinstance(url, str) and urllib.parse.urlsplit(url).scheme in ("http", "https")


def download(url: str, dst: BinaryIO, limit: int) -> int:
    """GETs ``url`` into ``dst``, stopping one byte past ``limit`` (``verify`` then names it oversized); answers the
    bytes written."""
    if not _web(url):
        raise _refuse("DOWNLOAD_FAILED", "the download is an http or https link")
    status, _, response, _code = _open(urllib.request.Request(url, method="GET"))
    if response is None:
        raise _refuse("DOWNLOAD_FAILED", f"the download answered HTTP {status}")
    seen = 0
    with response:
        while seen <= limit and (chunk := response.read(min(CHUNK_BYTES, limit + 1 - seen))):
            dst.write(chunk)
            seen += len(chunk)
    return seen


def _engine(url: str, key: str, method: str, path: str, body: Any) -> Any:
    """One JSON call to the engine; its refusal is raised as the engine's own code. The key goes only over https, or
    plain http to this computer's own loopback, and never follows a redirect."""
    parts = urllib.parse.urlsplit(url)
    if not (parts.scheme == "https" or (parts.scheme == "http" and _loopback(parts.hostname))):
        raise _refuse("DOWNLOAD_FAILED", "the engine's address is https, or http on this computer (127.0.0.1, ::1, "
                      "localhost): the key is never sent in the clear")
    request = urllib.request.Request(url + path, data=json.dumps(body).encode(), method=method, headers={
        "Authorization": f"Bearer {key}", "Accept": "application/json", "Content-Type": "application/json"})
    status, raw, response, _code = _open(request, _ENGINE_OPENER.open)
    if response is not None:
        with response:
            raw = response.read()
    try:
        doc = json.loads(raw)
    except ValueError:
        raise _refuse("DOWNLOAD_FAILED", f"the engine answered {path} with HTTP {status} and no JSON") from None
    if status >= 400:
        error = doc.get("error") if isinstance(doc, dict) else None
        if isinstance(error, dict) and isinstance(error.get("code"), str):
            raise RenderRefusal(error["code"], str(error.get("message", "")), status,
                                details={k: v for k, v in error.items() if k not in ("code", "message")})
        raise _refuse("DOWNLOAD_FAILED", f"the engine refused {path} with HTTP {status}")
    return doc


def _origin(url: str) -> tuple[str, str, int | None]:
    parts = urllib.parse.urlsplit(url)
    try:
        port = parts.port or {"http": 80, "https": 443}.get(parts.scheme)
    except ValueError:
        port = None
    return parts.scheme, (parts.hostname or "").lower(), port


def _elsewhere(engine: str, slot: str, status: int) -> str:
    """What to say when a refused slot is on this computer at another address than the engine was reached at: a
    local engine signs its links for ``RENDER_PUBLIC_URL`` (default ``http://127.0.0.1:<RENDER_PORT>``), so an engine
    published on another port than the one it listens on hands out slots that reach a different engine, whose own
    secret refuses the signature (403). The message names ports, never a link."""
    here, there = _origin(engine), _origin(slot)
    if status != 403 or here == there or not (_loopback(here[1]) and _loopback(there[1])):
        return ""
    return (f": the slot is on port {there[2]} while the engine was reached on port {here[2]}, so it went to "
            "another engine; start this engine with RENDER_PUBLIC_URL set to the address it is reached at (or "
            "RENDER_PORT equal to the published port)")


def import_raw(raw: Path, checked: Mapping[str, Any], *, url: str, key: str, scope: str | None = None,
               actor: str | None = None) -> dict[str, Any]:
    """Stages the checked ``.rwb`` at ``raw`` in an upload slot (``upload_slots``, then one PUT unless the engine
    holds those bytes already) and answers ``world_import`` of that slot. ``checked`` is ``inflate``'s answer."""
    scoped = {} if scope is None else {"scope": scope}
    slots = _engine(url, key, "POST", "/render/uploads", {**scoped, "files": [
        {"name": f"{checked['bundle']}.rwb", "sha256": checked["sha256"], "bytes": checked["bytes"]}]})
    slot = slots["uploads"][0]
    if not slot["present"]:
        with raw.open("rb") as body:
            put = urllib.request.Request(slot["upload_url"], data=body, method="PUT", headers={
                "x-ms-blob-type": "BlockBlob", "Content-Length": str(checked["bytes"]),
                "Content-Type": "application/octet-stream"})
            status, _, response, code = _open(put)
        if response is None:
            raise _refuse("DOWNLOAD_FAILED", f"the upload slot answered HTTP {status}"
                          f"{f' ({code})' if code else ''}{_elsewhere(url, slot['upload_url'], status)}")
        response.close()
    sent = {**scoped, **({} if actor is None else {"actor": actor}),
            "bundle": {"url": slot["url"], "bytes": checked["bytes"]}}
    return _engine(url, key, "POST", "/render/worlds/import", sent)


def fetch(source: str, manifest: Any, *, url: str, key: str, scope: str | None = None,
          actor: str | None = None) -> dict[str, Any]:
    """The whole way in: ``source`` (a path, or an http(s) link downloaded into a private temporary folder) unpacked
    and checked, then imported (``import_raw``). Answers ``{download: {name, bundle, content, bytes, sha256}, import:
    <world_import's answer>}``; nothing is sent to the engine before every check has passed."""
    manifest = check_manifest(manifest)
    with tempfile.TemporaryDirectory(prefix="render-fetch-") as work:
        packed = Path(work) / manifest["name"] if _web(source) else Path(source)
        raw = Path(work) / "world.rwb"
        try:
            if _web(source):
                with packed.open("wb") as out:
                    download(source, out, manifest["compressed"]["bytes"])
            with packed.open("rb") as src, raw.open("wb") as dst:
                checked = unpack(src, dst, manifest)
        except OSError as error:
            raise _refuse("DOWNLOAD_FAILED", f"the download cannot be read or written ({error.strerror})") from None
        answer = import_raw(raw, checked, url=url, key=key, scope=scope, actor=actor)
    return {"download": {"name": manifest["name"], **checked}, "import": answer}


def _replace(target: Path, write: Callable[[BinaryIO], Any]) -> Any:
    """Writes ``target`` whole or not at all (``write`` fills a sibling temporary file, renamed over ``target`` when it
    returns) and answers what ``write`` answered."""
    target.parent.mkdir(parents=True, exist_ok=True)
    handle, temp = tempfile.mkstemp(prefix=f".{target.name}.", dir=target.parent)
    try:
        with os.fdopen(handle, "wb") as out:
            answer = write(out)
        os.replace(temp, target)
    except BaseException:
        Path(temp).unlink(missing_ok=True)
        raise
    return answer


def _print(out: TextIO, doc: Any) -> None:
    out.write(json.dumps(doc, indent=2, sort_keys=True) + "\n")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="render world", description="Compressed world downloads (.rwb.gz).")
    words = parser.add_subparsers(dest="command", required=True)
    packing = words.add_parser("pack", help="gzip a world_export .rwb and write its integrity manifest")
    packing.add_argument("bundle", type=Path, help="the .rwb file world_export answered")
    packing.add_argument("--out", type=Path, help="the .rwb.gz to write (default: the .rwb's path plus .gz)")
    packing.add_argument("--manifest", type=Path, help="the manifest to write (default: the .rwb.gz's path plus .json)")
    fetching = words.add_parser("fetch", help="check a .rwb.gz against its manifest and world_import it "
                                "(RENDER_URL, RENDER_KEY)")
    fetching.add_argument("source", help="the .rwb.gz: a path or an http(s) link")
    fetching.add_argument("--manifest", type=Path, required=True, help="its render.world_download.v1 manifest")
    fetching.add_argument("--scope", help="the scope to import into")
    fetching.add_argument("--actor", help="the label the imported versions carry")
    return parser


def main(argv: Sequence[str], env: Mapping[str, str] | None = None, out: TextIO | None = None,
         err: TextIO | None = None) -> int:
    """``render world pack`` and ``render world fetch``: print a JSON answer and exit 0; print ``{error}`` and exit 2
    for a refusal; exit 3 when a link or the engine did not answer (``DOWNLOAD_FAILED``)."""
    env = os.environ if env is None else env
    out, err = out or sys.stdout, err or sys.stderr
    args = _parser().parse_args(list(argv))
    try:
        if args.command == "pack":
            target = args.out or args.bundle.with_name(args.bundle.name + ".gz")
            try:
                with args.bundle.open("rb") as src:
                    manifest = _replace(target, lambda dst: pack(src, dst, name=target.name))
                _replace(args.manifest or target.with_name(target.name + ".json"),
                         lambda dst: dst.write(json.dumps(manifest, indent=2, sort_keys=True).encode() + b"\n"))
            except OSError as error:
                err.write(f"render: {error.filename or args.bundle}: {error.strerror}\n")
                return 2
            _print(out, manifest)
            return 0
        url, key = (env.get("RENDER_URL") or "").rstrip("/"), env.get("RENDER_KEY") or ""
        if not _web(url) or not key:
            err.write("render: set RENDER_URL to the engine's http(s) address and RENDER_KEY to your key\n")
            return 2
        try:
            manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            err.write(f"render: {args.manifest} is not a readable JSON manifest\n")
            return 2
        _print(out, fetch(args.source, manifest, url=url, key=key, scope=args.scope, actor=args.actor))
        return 0
    except RenderRefusal as refusal:
        _print(out, {"error": refusal.doc()})
        return 3 if refusal.code == "DOWNLOAD_FAILED" else 2
