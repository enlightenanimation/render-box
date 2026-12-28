"""The consent record a people operation reads before any weight is pulled or any model loads: every operation that
puts a person's face or voice onto new content, or changes what a person says or how their face looks.

The record is the caller's own small JSON file, ``render.consent.v1``::

    {"schema": "render.consent.v1", "project": "...", "document": "where the signed permission is kept",
     "disclosure": true, "<role>": true, ..., "inputs": {"<input>": "<sha256 of that input file>"}}

Every role the operation names must be exactly ``true``, ``disclosure`` (the piece will be labelled as made by a
machine) too, and every named input's hash must be the hash of the file the call carries, so a record made for one
face or one voice sample cannot be reused for another. The record proves nothing about who a person is: it is the
caller's statement, kept beside the call's report by hash only, never copied to ``out/``.

The hosted presenter operations also accept a separate, signed render.tracked_self.v1 account binding.
It verifies the submitting owner and scope asserted by Product. It makes no claim that a consent sentence
was recorded or that the person on screen has been identified.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any, Mapping

SCHEMA = "render.consent.v1"
TRACKED = "render.tracked_self.v1"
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


def _url_bytes(text: str) -> bytes:
    if not isinstance(text, str) or not text:
        raise ValueError
    raw = base64.b64decode(text + "=" * (-len(text) % 4), altchars=b"-_", validate=True)
    if base64.urlsafe_b64encode(raw).decode().rstrip("=") != text:
        raise ValueError
    return raw


def _verify(payload: str, signature: bytes) -> None:
    """Ed25519 over the exact base64url payload string. The key comes only from the managed worker."""
    key = _url_bytes(os.environ.get("CHARACTER_SELF_PUBLIC_KEY", ""))
    if len(key) != 32 or not any(key) or len(signature) != 64:
        raise ValueError
    with tempfile.TemporaryDirectory() as work:
        # RFC 8410 Ed25519 SubjectPublicKeyInfo. Use the system implementation in both Python environments.
        Path(work, "public.der").write_bytes(bytes.fromhex("302a300506032b6570032100") + key)
        Path(work, "payload").write_bytes(payload.encode("ascii"))
        Path(work, "signature").write_bytes(signature)
        checked = subprocess.run(["/usr/bin/openssl", "pkeyutl", "-verify", "-rawin", "-pubin", "-keyform", "DER",
                                  "-inkey", "public.der", "-in", "payload", "-sigfile", "signature"],
                                 cwd=work, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
        if checked.returncode:
            raise ValueError


def tracked(params: Mapping[str, Any], files: Mapping[str, Path], *, op: str, mode: str,
            speaking: bool) -> dict[str, Any] | None:
    """Accept only Product's signed account binding. A regular record stays on the standalone path.

    The assertion identifies the verified account association, never a biometric identity or a recorded
    statement. Every subsequent operation needs its own signature over its exact files and purpose.
    """
    try:
        with Path(params["consent"]).open("rb") as source:
            raw = source.read(MAX_BYTES + 1)
        envelope = json.loads(raw) if len(raw) <= MAX_BYTES else None
        if not isinstance(envelope, dict) or envelope.get("schema") != TRACKED:
            return None
        if set(envelope) != {"schema", "payload", "signature"}:
            raise ValueError
        encoded = envelope["payload"]
        data = _url_bytes(encoded)
        _verify(encoded, _url_bytes(envelope["signature"]))
        claim = json.loads(data.decode("utf-8"))
        scope = ("project", "accountId", "ownerId", "enrollmentId")
        keys = {*scope, "op", "mode", "speaking", "inputs", "issuedAt", "expiresAt"}
        if not isinstance(claim, dict):
            raise ValueError
        tracked_post = "sourceKind" in claim
        if tracked_post:
            if claim["sourceKind"] != "tracked_post" or op != "video.character_reference" or mode != "prepare":
                raise ValueError
            keys.add("sourceKind")
        if set(claim) != keys:
            raise ValueError
        if any(not isinstance(claim[k], str) or not claim[k].strip() or len(claim[k]) > 256 for k in scope):
            raise ValueError
        now, issued, expiry = int(time.time()), claim["issuedAt"], claim["expiresAt"]
        if (type(issued) is not int or type(expiry) is not int or issued > now + 300 or expiry <= now
                or not 0 < expiry - issued <= 86400 or claim["op"] != op or claim["mode"] != mode
                or type(speaking) is not bool or claim["speaking"] is not speaking):
            raise ValueError
        hashes = {name: sha256_file(file) for name, file in files.items()}
        if claim["inputs"] != hashes:
            raise ValueError
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired):
        raise ConsentRefusal("CONSENT_MISMATCH", "Refresh the verified account binding for this request and its files.") from None
    binding = json.dumps([claim[k] for k in scope], separators=(",", ":")).encode()
    return {"schema": TRACKED, "sha256": hashlib.sha256(raw).hexdigest(), "project": claim["project"],
            "bindingSha256": hashlib.sha256(binding).hexdigest(), "inputs": hashes, "trackedPost": tracked_post}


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
