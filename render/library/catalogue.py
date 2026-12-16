"""The render library's data: entries, collections, addresses, licences and the versioned catalogue format.

The render library is a read-only dataset of openly licensed assets for video (``design-v5-library.md``), kept in
the private container ``render-library`` of the gateway's storage account. It is not the Runtime's brand asset
library. This module holds only data rules and the file format; ``store.py`` reads and writes blobs, ``index.py``
searches a loaded version, and ``ingest/`` builds versions from curated sources.

What lives here:

- the kinds and families, the SPDX ids the library admits and the verdict each one carries (``SPDX_VERDICT``);
- the address grammar ``lib://<collection>/<path>`` (``parse_address``) and the normaliser that builds a path from a
  source path (``normalise_path``, ``assign_paths``);
- entry and collection validation (``validate_entry``, ``validate_collection``);
- the version's parts: ``entries.jsonl.gz`` (``write_entries``/``read_entries``), ``collections.json`` and
  ``manifest.json`` (``build_version``), the pointer ``current.json`` and the takedown list.

Standard library only, plus ``render.protocol.RenderRefusal`` so a library refusal answers like any render refusal.
"""
from __future__ import annotations

import gzip
import hashlib
import io
import json
import re
import unicodedata
from typing import Any, Iterable, Mapping, Sequence

from ..protocol import RenderRefusal
from .formats import MEDIA_TYPES

SCHEMA = "render.library.v1"
CONTAINER = "render-library"
#: The only lifecycle rule the library adds: ingest scratch goes two days after it is made.
LIFECYCLE_RULE = {"name": "render-library-ingest-2d", "enabled": True, "type": "Lifecycle",
                  "definition": {"filters": {"blobTypes": ["blockBlob"], "prefixMatch": [f"{CONTAINER}/ingest/"]},
                                 "actions": {"baseBlob": {"delete": {"daysAfterCreationGreaterThan": 2}}}}}
LIBRARY_MAX_ENTRIES = 400_000
VERSION_KEEP_DAYS = 90
BLOB_KEEP_DAYS = 30
POINTER = "catalogue/current.json"
TAKEDOWN = "catalogue/takedown.json"

FAMILIES: dict[str, tuple[str, ...]] = {
    "audio": ("sfx", "music", "ambience", "voice"),
    "image": ("photo", "illustration", "background", "texture", "hdri", "meme", "sticker", "emoji", "icon"),
    "video": ("footage", "overlay", "transition", "chroma"),
    "motion": ("lottie", "motion-code"),
    "graphics": ("label", "shape"),
    "type": ("font",),
    "code": ("css", "component", "shader"),
    "3d": ("model", "scene", "material", "procedural", "mocap"),
    "grade": ("lut",),
}
KIND_FAMILY = {kind: family for family, kinds in FAMILIES.items() for kind in kinds}
KINDS = frozenset(KIND_FAMILY)
#: Kinds whose files run when they are used: they always carry the ``code`` flag.
CODE_KINDS = frozenset({"motion-code", "css", "component", "shader", "procedural", "scene"})

VERDICTS = ("none", "credit", "share-alike", "notice")
SPDX_VERDICT: dict[str, str] = {
    "CC0-1.0": "none", "Unlicense": "none", "0BSD": "none", "MIT-0": "none", "LicenseRef-PublicDomain": "none",
    "CC-BY-3.0": "credit", "CC-BY-4.0": "credit",
    "CC-BY-SA-3.0": "share-alike", "CC-BY-SA-4.0": "share-alike",
    "MIT": "notice", "Apache-2.0": "notice", "BSD-2-Clause": "notice", "BSD-3-Clause": "notice", "ISC": "notice",
    "Zlib": "notice", "OFL-1.1": "notice",
}
LICENCE_URL: dict[str, str] = {
    "CC0-1.0": "https://creativecommons.org/publicdomain/zero/1.0/",
    "Unlicense": "https://unlicense.org/",
    "0BSD": "https://opensource.org/license/0bsd",
    "MIT-0": "https://opensource.org/license/mit-0",
    "LicenseRef-PublicDomain": "https://creativecommons.org/publicdomain/mark/1.0/",
    "CC-BY-3.0": "https://creativecommons.org/licenses/by/3.0/",
    "CC-BY-4.0": "https://creativecommons.org/licenses/by/4.0/",
    "CC-BY-SA-3.0": "https://creativecommons.org/licenses/by-sa/3.0/",
    "CC-BY-SA-4.0": "https://creativecommons.org/licenses/by-sa/4.0/",
    "MIT": "https://opensource.org/license/mit",
    "Apache-2.0": "https://www.apache.org/licenses/LICENSE-2.0",
    "BSD-2-Clause": "https://opensource.org/license/bsd-2-clause",
    "BSD-3-Clause": "https://opensource.org/license/bsd-3-clause",
    "ISC": "https://opensource.org/license/isc-license-txt",
    "Zlib": "https://opensource.org/license/zlib",
    "OFL-1.1": "https://openfontlicense.org/open-font-license-official-text/",
}
FLAGS = ("trademark", "code", "people")


COLLECTION_RE = re.compile(r"[a-z0-9][a-z0-9-]{1,47}")
SEGMENT_RE = re.compile(r"[a-z0-9][a-z0-9._-]{0,127}")
PATH_MAX = 400
PATH_SEGMENTS_MAX = 16
SHA256_RE = re.compile(r"[0-9a-f]{64}")
TAG_RE = re.compile(r"[a-z0-9][a-z0-9 ._+&-]{0,47}")
TITLE_MAX, DESCRIPTION_MAX, TAGS_MAX, META_MAX = 120, 400, 24, 2048
DESCRIPTION_SOURCES = ("source", "template", "model")


class LibraryRefusal(RenderRefusal):
    """A named library refusal (design-v5 section 5): ``LIBRARY_*`` codes, with a retry time where one applies."""

    def __init__(self, code: str, message: str, http: int = 400, retry_after_s: float | None = None) -> None:
        super().__init__(code, message, http)
        self.retry_after_s = retry_after_s


def _bad_entry(message: str) -> LibraryRefusal:
    return LibraryRefusal("LIBRARY_ENTRY_INVALID", message, 422)


# -- addresses ---------------------------------------------------------------------------------------------------

def parse_address(address: Any, *, directory_ok: bool = False) -> tuple[str, str]:
    """``lib://<collection>/<path>`` -> ``(collection, path)``. ``lib://`` alone is ``("", "")`` and ``lib://c/`` or
    ``lib://c/dir/`` are directories (path ``""`` or ``"dir/"``), accepted only with ``directory_ok``."""
    if not isinstance(address, str) or not address.startswith("lib://"):
        raise LibraryRefusal("LIBRARY_ADDRESS_INVALID", "an address starts with lib://")
    rest = address[len("lib://"):]
    if "%" in rest or "\\" in rest or rest != rest.lower() or any(ord(ch) < 33 for ch in rest):
        raise LibraryRefusal("LIBRARY_ADDRESS_INVALID", f"{address!r}: lower case, no %, backslash or space")
    if rest == "":
        if directory_ok:
            return "", ""
        raise LibraryRefusal("LIBRARY_ADDRESS_INVALID", "lib:// alone names no file")
    collection, _, path = rest.partition("/")
    if not COLLECTION_RE.fullmatch(collection):
        raise LibraryRefusal("LIBRARY_ADDRESS_INVALID", f"{collection!r} is not a collection id")
    is_dir = path == "" or path.endswith("/")
    if is_dir and not directory_ok:
        raise LibraryRefusal("LIBRARY_ADDRESS_INVALID", f"{address!r} names a folder, not a file")
    body = path[:-1] if path.endswith("/") else path
    if body:
        check_path(body)
    return collection, path


def check_path(path: str) -> None:
    if len(path) > PATH_MAX:
        raise LibraryRefusal("LIBRARY_ADDRESS_INVALID", f"a path is at most {PATH_MAX} characters")
    segments = path.split("/")
    if len(segments) > PATH_SEGMENTS_MAX:
        raise LibraryRefusal("LIBRARY_ADDRESS_INVALID", f"a path has at most {PATH_SEGMENTS_MAX} segments")
    for segment in segments:
        if segment in ("", ".", "..") or not SEGMENT_RE.fullmatch(segment):
            raise LibraryRefusal("LIBRARY_ADDRESS_INVALID", f"{segment!r} is not a path segment")


def address_of(collection: str, path: str) -> str:
    return f"lib://{collection}/{path}"


def _slug(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^a-z0-9._-]+", "-", text.lower()).strip("-.")
    return re.sub(r"-{2,}", "-", text)[:120].strip("-.")


def normalise_path(source_path: str, strip_prefix: str = "") -> str:
    """A library path from a source path: backslashes become ``/``, the declared prefix goes, each segment is lower-cased
    with every run of other characters replaced by ``-``, and the extension is kept. ``""`` when nothing usable is
    left."""
    source_path = source_path.replace("\\", "/").lstrip("/")
    if strip_prefix and source_path.startswith(strip_prefix):
        source_path = source_path[len(strip_prefix):].lstrip("/")
    segments = [s for s in source_path.split("/") if s not in ("", ".", "..")]
    out = []
    for i, segment in enumerate(segments):
        last = i == len(segments) - 1
        stem, dot, ext = segment.rpartition(".") if last and "." in segment[1:] else (segment, "", "")
        stem = _slug(stem) or "file"
        if not stem[0].isalnum():
            stem = "f" + stem
        out.append(f"{stem}.{_slug(ext)}" if dot and _slug(ext) else stem)
    path = "/".join(out[-PATH_SEGMENTS_MAX:])
    while len(path) > PATH_MAX and "/" in path:
        path = path.split("/", 1)[1]
    return path[:PATH_MAX]


def _with_suffix(path: str, n: int) -> str:
    head, slash, name = path.rpartition("/")
    stem, dot, ext = name.rpartition(".") if "." in name else (name, "", "")
    return f"{head}{slash}{stem}-{n}{dot}{ext}"


def assign_paths(source_paths: Iterable[str], strip_prefix: str = "", taken: Iterable[str] = ()) -> dict[str, str]:
    """``{source path: library path}``, deterministic: sources are taken in sorted order and a colliding name gets
    ``-2``, ``-3`` and so on. ``taken`` holds paths already used in the collection."""
    used = set(taken)
    out: dict[str, str] = {}
    for source in sorted(set(source_paths)):
        base = normalise_path(source, strip_prefix)
        if not base:
            continue
        path, n = base, 1
        while path in used:
            n += 1
            path = _with_suffix(base, n)
        used.add(path)
        out[source] = path
    return out


# -- licences -----------------------------------------------------------------------------------------------------

def verdict_of(spdx: str) -> str:
    verdict = SPDX_VERDICT.get(spdx)
    if verdict is None:
        raise _bad_entry(f"{spdx!r} is not a licence the library admits")
    return verdict


def media_type_of(fmt: str) -> str:
    return MEDIA_TYPES.get(fmt, "application/octet-stream")


# -- entries ------------------------------------------------------------------------------------------------------

ENTRY_FIELDS = ("address", "collection", "path", "kind", "title", "description", "description_source", "tags", "spdx",
                "verdict", "attribution", "licence_url", "source_url", "flags", "sha256", "bytes", "media_type",
                "format", "width", "height", "duration_s", "fps", "preview", "preview_wave", "pack", "companions",
                "meta", "added_version")


def _number_or_none(entry: Mapping[str, Any], name: str, *, integer: bool) -> None:
    value = entry.get(name)
    if value is None:
        return
    ok = isinstance(value, int) if integer else isinstance(value, (int, float))
    if not ok or isinstance(value, bool) or value < 0:
        raise _bad_entry(f"{entry.get('address')}: {name} is a non-negative number or null")


def validate_entry(entry: Any) -> dict[str, Any]:
    """One catalogue entry, checked field by field (design-v5 section 2.2). Returns it with the fields in order."""
    if not isinstance(entry, Mapping):
        raise _bad_entry("an entry is an object")
    missing = [name for name in ENTRY_FIELDS if name not in entry]
    extra = sorted(set(entry) - set(ENTRY_FIELDS))
    if missing or extra:
        raise _bad_entry(f"{entry.get('address')}: missing {missing}, unknown {extra}")
    collection, path = parse_address(entry["address"])
    if (collection, path) != (entry["collection"], entry["path"]):
        raise _bad_entry(f"{entry['address']}: collection and path disagree with the address")
    if entry["kind"] not in KINDS:
        raise _bad_entry(f"{entry['address']}: kind {entry['kind']!r} is not one of the library's kinds")
    for name, limit in (("title", TITLE_MAX), ("description", DESCRIPTION_MAX)):
        if not isinstance(entry[name], str) or not entry[name].strip() or len(entry[name]) > limit:
            raise _bad_entry(f"{entry['address']}: {name} is text of 1 to {limit} characters")
    if entry["description_source"] not in DESCRIPTION_SOURCES:
        raise _bad_entry(f"{entry['address']}: description_source is one of {DESCRIPTION_SOURCES}")
    tags = entry["tags"]
    if (not isinstance(tags, list) or len(tags) > TAGS_MAX or len(set(tags)) != len(tags)
            or not all(isinstance(t, str) and TAG_RE.fullmatch(t) for t in tags)):
        raise _bad_entry(f"{entry['address']}: tags are at most {TAGS_MAX} distinct lower-case tags")
    verdict = verdict_of(entry["spdx"])
    if entry["verdict"] != verdict:
        raise _bad_entry(f"{entry['address']}: {entry['spdx']} carries the verdict {verdict}")
    attribution = entry["attribution"]
    if verdict == "none":
        if attribution is not None:
            raise _bad_entry(f"{entry['address']}: a verdict of none carries no attribution")
    elif not isinstance(attribution, str) or not attribution.strip() or len(attribution) > 400:
        raise _bad_entry(f"{entry['address']}: a {verdict} verdict needs its attribution line")
    for name in ("licence_url", "source_url"):
        if not isinstance(entry[name], str) or not entry[name].startswith("https://"):
            raise _bad_entry(f"{entry['address']}: {name} is an https URL")
    flags = entry["flags"]
    if not isinstance(flags, list) or sorted(set(flags)) != flags or not set(flags) <= set(FLAGS):
        raise _bad_entry(f"{entry['address']}: flags are a sorted subset of {FLAGS}")
    if entry["kind"] in CODE_KINDS and "code" not in flags:
        raise _bad_entry(f"{entry['address']}: a {entry['kind']} entry carries the code flag")
    if not isinstance(entry["sha256"], str) or not SHA256_RE.fullmatch(entry["sha256"]):
        raise _bad_entry(f"{entry['address']}: sha256 is 64 lower-case hex")
    if not isinstance(entry["bytes"], int) or isinstance(entry["bytes"], bool) or entry["bytes"] < 0:
        raise _bad_entry(f"{entry['address']}: bytes is a non-negative integer")
    fmt = entry["format"]
    if not isinstance(fmt, str) or fmt != fmt.lower() or not path.endswith("." + fmt):
        raise _bad_entry(f"{entry['address']}: format is the path's lower-case extension")
    if not isinstance(entry["media_type"], str) or "/" not in entry["media_type"]:
        raise _bad_entry(f"{entry['address']}: media_type is a media type")
    for name in ("width", "height"):
        _number_or_none(entry, name, integer=True)
    for name in ("duration_s", "fps"):
        _number_or_none(entry, name, integer=False)
    for name, suffix in (("preview", ".webp"), ("preview_wave", ".wave.png")):
        value = entry[name]
        if value is not None and not (isinstance(value, str) and value.startswith("previews/") and value.endswith(suffix)):
            raise _bad_entry(f"{entry['address']}: {name} is previews/<sha256>{suffix} or null")
    pack = entry["pack"]
    if not isinstance(pack, Mapping) or set(pack) != {"id", "path"} or not all(isinstance(pack[k], str) for k in pack):
        raise _bad_entry(f"{entry['address']}: pack is {{id, path}}")
    companions = entry["companions"]
    if not isinstance(companions, list) or not all(isinstance(c, str) and c and not c.startswith("/")
                                                   and ".." not in c.split("/") for c in companions):
        raise _bad_entry(f"{entry['address']}: companions are relative paths")
    meta = entry["meta"]
    if not isinstance(meta, Mapping) or len(canonical_json(meta)) > META_MAX:
        raise _bad_entry(f"{entry['address']}: meta is an object of at most {META_MAX} bytes")
    if not isinstance(entry["added_version"], int) or entry["added_version"] < 1:
        raise _bad_entry(f"{entry['address']}: added_version is a version number")
    return {name: entry[name] for name in ENTRY_FIELDS}


COLLECTION_FIELDS = ("id", "title", "description", "kinds", "formats", "counts", "spdx", "verdicts", "licence_url",
                     "source", "flags", "rank_weight", "recipe_id", "registry_id", "updated_version")


def validate_collection(collection: Any) -> dict[str, Any]:
    if not isinstance(collection, Mapping):
        raise _bad_entry("a collection is an object")
    missing = [name for name in COLLECTION_FIELDS if name not in collection]
    extra = sorted(set(collection) - set(COLLECTION_FIELDS))
    if missing or extra:
        raise _bad_entry(f"collection {collection.get('id')}: missing {missing}, unknown {extra}")
    if not isinstance(collection["id"], str) or not COLLECTION_RE.fullmatch(collection["id"]):
        raise _bad_entry(f"{collection['id']!r} is not a collection id")
    if not set(collection["kinds"]) <= KINDS:
        raise _bad_entry(f"collection {collection['id']}: unknown kinds")
    if collection["spdx"] != "per-item":
        verdict_of(collection["spdx"])
    if not set(collection["verdicts"]) <= set(VERDICTS):
        raise _bad_entry(f"collection {collection['id']}: unknown verdicts")
    weight = collection["rank_weight"]
    if not isinstance(weight, (int, float)) or not 0.5 <= weight <= 1.5:
        raise _bad_entry(f"collection {collection['id']}: rank_weight is 0.5 to 1.5")
    description = collection["description"]
    if not isinstance(description, str) or not description.strip() or len(description.split()) > 120:
        raise _bad_entry(f"collection {collection['id']}: the description is at most 120 words")
    return {name: collection[name] for name in COLLECTION_FIELDS}


def collection_summary(base: Mapping[str, Any], entries: Sequence[Mapping[str, Any]], version: int) -> dict[str, Any]:
    """A collection record with its kinds, formats, counts, verdicts and flags measured from its entries."""
    spdx = sorted({e["spdx"] for e in entries})
    return validate_collection({
        **{k: base[k] for k in ("id", "title", "description", "licence_url", "source", "rank_weight", "recipe_id",
                                "registry_id")},
        "kinds": sorted({e["kind"] for e in entries}),
        "formats": sorted({e["format"] for e in entries}),
        "counts": {"entries": len(entries), "bytes": sum(e["bytes"] for e in entries)},
        "spdx": spdx[0] if len(spdx) == 1 else "per-item",
        "verdicts": [v for v in VERDICTS if any(e["verdict"] == v for e in entries)],
        "flags": sorted({f for e in entries for f in e["flags"]}),
        "updated_version": version,
    })


# -- the version's files ------------------------------------------------------------------------------------------

def canonical_json(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_entries(entries: Iterable[Mapping[str, Any]]) -> bytes:
    """``entries.jsonl.gz``: one canonical entry a line, sorted by address, gzip with no time stamp, so equal
    entries give equal bytes."""
    lines = b"".join(canonical_json(e) + b"\n" for e in sorted(entries, key=lambda e: e["address"]))
    out = io.BytesIO()
    with gzip.GzipFile(fileobj=out, mode="wb", mtime=0, compresslevel=6) as gz:
        gz.write(lines)
    return out.getvalue()


def read_entries(data: bytes) -> list[dict[str, Any]]:
    return [json.loads(line) for line in gzip.decompress(data).splitlines() if line.strip()]


def entries_digest(entries: Iterable[Mapping[str, Any]], collections: Iterable[Mapping[str, Any]]) -> str:
    """The hash a publish compares to decide that nothing changed. ``added_version`` and ``updated_version`` are left
    out, since they record when, not what."""
    body = [{k: v for k, v in e.items() if k != "added_version"} for e in sorted(entries, key=lambda e: e["address"])]
    cols = [{k: v for k, v in c.items() if k != "updated_version"} for c in sorted(collections, key=lambda c: c["id"])]
    return sha256_hex(canonical_json({"entries": body, "collections": cols}))


def version_prefix(version: int) -> str:
    return f"catalogue/v{version:06d}/"


def build_version(entries: Sequence[Mapping[str, Any]], collections: Sequence[Mapping[str, Any]], *, version: int,
                  parent: int, created_at: str, recipes: Mapping[str, str]) -> tuple[dict[str, bytes], dict[str, Any]]:
    """The parts of one catalogue version and its manifest. Every entry and collection is validated, addresses are
    unique, every entry belongs to a listed collection, and the version holds at most ``LIBRARY_MAX_ENTRIES``."""
    if len(entries) > LIBRARY_MAX_ENTRIES:
        raise LibraryRefusal("LIBRARY_TOO_LARGE", f"a version holds at most {LIBRARY_MAX_ENTRIES} entries", 422)
    checked = [validate_entry(e) for e in entries]
    addresses = [e["address"] for e in checked]
    if len(set(addresses)) != len(addresses):
        raise _bad_entry("an address appears twice in one version")
    cols = sorted((validate_collection(c) for c in collections), key=lambda c: c["id"])
    ids = {c["id"] for c in cols}
    stray = sorted({e["collection"] for e in checked} - ids)
    if stray:
        raise _bad_entry(f"entries name collections the version does not list: {stray}")
    parts = {"entries.jsonl.gz": write_entries(checked),
             "collections.json": canonical_json({"collections": cols})}
    manifest = {"schema": SCHEMA, "version": version, "parent": parent, "created_at": created_at,
                "entries": len(checked), "collections": len(cols), "bytes_total": sum(e["bytes"] for e in checked),
                "digest": entries_digest(checked, cols),
                "parts": {name: sha256_hex(data) for name, data in parts.items()}, "recipes": dict(recipes)}
    return parts, manifest


def check_manifest(manifest: Any) -> dict[str, Any]:
    if (not isinstance(manifest, Mapping) or manifest.get("schema") != SCHEMA
            or not isinstance(manifest.get("version"), int) or not isinstance(manifest.get("parts"), Mapping)
            or set(manifest["parts"]) != {"entries.jsonl.gz", "collections.json"}):
        raise LibraryRefusal("LIBRARY_VERSION_REJECTED", "the manifest is not a render.library.v1 manifest", 502)
    return dict(manifest)


def pointer_doc(version: int, manifest_sha256: str, published_at: str) -> dict[str, Any]:
    return {"version": version, "manifest_sha256": manifest_sha256, "published_at": published_at}


# -- takedown -----------------------------------------------------------------------------------------------------

def parse_takedown(data: Any) -> list[dict[str, Any]]:
    """``takedown.json`` is ``{items: [{sha256 | address, reason, at}]}``."""
    items = (data or {}).get("items") if isinstance(data, Mapping) else None
    out = []
    for item in items or []:
        if not isinstance(item, Mapping) or not isinstance(item.get("reason"), str):
            continue
        sha, address = item.get("sha256"), item.get("address")
        if isinstance(sha, str) and SHA256_RE.fullmatch(sha):
            out.append({"sha256": sha, "reason": item["reason"], "at": item.get("at")})
        elif isinstance(address, str) and address.startswith("lib://"):
            out.append({"address": address, "reason": item["reason"], "at": item.get("at")})
    return out


class Takedown:
    def __init__(self, items: Iterable[Mapping[str, Any]] = ()) -> None:
        self.items = list(items)
        self.shas = {i["sha256"] for i in self.items if "sha256" in i}
        self.addresses = {i["address"] for i in self.items if "address" in i}

    def hit(self, entry: Mapping[str, Any]) -> bool:
        return entry["sha256"] in self.shas or entry["address"] in self.addresses
