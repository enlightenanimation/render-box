"""The consent record a people operation reads before any weight is pulled or any model loads: every operation that
puts a person's face or voice onto new content, or changes what a person says or how their face looks.

The record is the caller's own small JSON file, ``render.consent.v1``::

    {"schema": "render.consent.v1", "project": "...", "document": "where the signed permission is kept",
     "disclosure": true, "<role>": true, ..., "inputs": {"<input>": "<sha256 of that input file>"}}

Every role the operation names must be exactly ``true``, ``disclosure`` (the piece will be labelled as made by a
machine) too, and every named input's hash must be the hash of the file the call carries, so a record made for one
face or one voice sample cannot be reused for another. The record proves nothing about who a person is: it is the
caller's statement, kept beside the call's report by hash only, never copied to ``out/``.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Mapping

SCHEMA = "render.consent.v1"
MAX_BYTES = 64 * 1024


class ConsentRefusal(Exception):
    """``CONSENT_REQUIRED`` (no usable record, or a role not granted) or ``CONSENT_MISMATCH`` (another file's record)."""

    def __init__(self, code: str, reason: str) -> None:
        super().__init__(f"{code}: {reason}")
        self.code = code


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def check(record: Any, files: Mapping[str, Path], roles: tuple[str, ...]) -> dict[str, Any]:
    """The record at ``record`` grants ``roles`` for exactly ``files``; returns what the report may say of it."""
    if not record:
        raise ConsentRefusal("CONSENT_REQUIRED", "params.consent is the render.consent.v1 record of the people involved")
    path = Path(str(record))
    try:
        raw = path.read_bytes()
        doc = json.loads(raw) if len(raw) <= MAX_BYTES else None
    except (OSError, ValueError):
        doc = None
    if not isinstance(doc, dict) or doc.get("schema") != SCHEMA:
        raise ConsentRefusal("CONSENT_REQUIRED", f"params.consent is not a readable {SCHEMA} record")
    for key in ("project", "document"):
        if not isinstance(doc.get(key), str) or not doc[key].strip():
            raise ConsentRefusal("CONSENT_REQUIRED", f"the record's {key} is empty: name the project and where the "
                                 "signed permission is kept")
    for role in ("disclosure", *roles):
        if doc.get(role) is not True:               # exactly true: 1 and "yes" are not a grant
            raise ConsentRefusal("CONSENT_REQUIRED", f"the record does not grant {role} (it must be exactly true)")
    named = doc.get("inputs")
    if not isinstance(named, dict) or set(named) != set(files):
        raise ConsentRefusal("CONSENT_MISMATCH", f"the record's inputs must name exactly {', '.join(sorted(files))}")
    hashes = {name: sha256_file(p) for name, p in files.items()}
    for name, digest in hashes.items():
        if named[name] != digest:
            raise ConsentRefusal("CONSENT_MISMATCH", f"the record was made for another {name} file")
    return {"schema": SCHEMA, "sha256": hashlib.sha256(raw).hexdigest(), "project": doc["project"],
            "roles": list(roles), "inputs": hashes}


#: The roles each people operation asks for, beside ``disclosure``, and the inputs its record is bound to by hash.
#: ``video.face_replace`` binds ``donor``, or ``replacement`` when only the composite is rendered again.
FACE_ON_FACE = ("face_rights", "target_rights", "non_deceptive")        # the face used, and the person it goes onto
NEW_LINE = ("face_rights", "voice_rights", "non_deceptive")              # the face that speaks, and the voice heard
PERFORMANCE = ("face_rights", "performance_rights", "non_deceptive")     # the still's face, and the performer filmed
VOICE_ON_VOICE = ("voice_owner", "performance_rights", "non_deceptive")  # the voice taken on, and the take converted


def gate(params: Mapping[str, Any], names: tuple[str, ...], roles: tuple[str, ...], workdir: Any = ".") -> dict[str, Any]:
    """``check`` for the input params ``names`` of one call in ``workdir``; returns what its report keeps (no path)."""
    base = Path(workdir)
    files = {name: base / str(params[name]) for name in names if params.get(name)}
    try:
        granted = check(base / str(params["consent"]) if params.get("consent") else None, files, roles)
    except OSError:
        raise ConsentRefusal("CONSENT_MISMATCH", "the record names an input that is not in the working folder") from None
    return {key: granted[key] for key in ("schema", "sha256", "project", "roles")}
