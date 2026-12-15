"""Local rights attestations and checked input transfers for the identity skill.

A record links human-reviewed permissions to a project, intended use and exact input
bytes. It is a caller's attestation. The engine cannot establish the rights itself.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
import uuid


def consent_template(files: dict[str, Path], roles: tuple[str, ...], project: str, *, scope=None) -> dict:
    """Prepare an unsigned record locally. Never infer consent from a filename or a face score."""
    if not project.strip() or not roles or not files or set(roles) & {"project", "document", "scope", "inputs"}:
        raise ValueError("Provide a project, participants and input files.")
    result = {"project": project, "document": "", "disclosure": False, **dict.fromkeys(roles, False)}
    if scope is not None:
        result["scope"] = scope
    digests = {}
    for name, path in files.items():
        if not re.fullmatch(r"[a-z][a-z0-9_]*", name) or not re.fullmatch(r"\.[a-zA-Z0-9]{1,8}", path.suffix):
            raise ValueError("Use a simple input role and a file with a media extension.")
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f"Missing or empty {name} file.")
        with path.open("rb") as stream:
            digests[name] = hashlib.file_digest(stream, "sha256").hexdigest()
    result["inputs"] = digests
    return result


def check_consent(consent: Path, files: dict[str, Path], roles: tuple[str, ...], project: str, *, scope=None) -> dict:
    """Require true booleans for all parties and disclosure. Never transmit the local rights record."""
    if not consent:
        raise ValueError("Execution requires a local consent record.")
    expected = consent_template(files, roles, project, scope=scope)
    doc = json.loads(consent.read_bytes())
    if not isinstance(doc, dict) or not isinstance(doc.get("document"), str) or not doc["document"].strip():
        raise ValueError("Reference the documented permission for this project and use.")
    expected.update(document=doc["document"], disclosure=True, **dict.fromkeys(roles, True))
    # Strict comparison distinguishes true from 1, even in nested scope fields.
    if json.dumps(doc, sort_keys=True, allow_nan=False) != json.dumps(expected, sort_keys=True, allow_nan=False):
        raise ValueError("Check the parties, disclosure, project, settings and input hashes against the consent record.")
    return expected["inputs"]


def make_client(url: str, key_env: str, out: Path, workflow: str):
    """Connect to the self-hosted checkout only after consent, with a fresh private review folder."""
    parsed = urlsplit(url)
    if (not parsed.hostname or parsed.username is not None or parsed.query or parsed.fragment or
            not (parsed.scheme == "https" or
                 (parsed.scheme == "http" and parsed.hostname in ("127.0.0.1", "::1", "localhost")))):
        raise ValueError("Use a trusted HTTPS engine or loopback HTTP, with no credentials in the URL.")
    key = os.environ.get(key_env)
    if not key:
        raise ValueError("Set the selected environment variable to the self-hosted engine key.")
    examples = Path(__file__).resolve().parents[2] / "examples"
    if not (examples / "common/client.py").is_file():
        raise ValueError("Run this attachment from a complete Render Box checkout.")
    sys.path.insert(0, str(examples))
    from common import client
    out.mkdir(mode=0o700, exist_ok=False, parents=True)
    report = client.Report(out, workflow, run_id=uuid.uuid4().hex, wall_s=300)
    api = client.Client("a", url, key, report)
    api.list_ops()
    return api


def upload_checked(api, files: dict[str, Path], hashes: dict[str, str]) -> dict[str, dict]:
    """Upload the reviewed bytes under generic names. Refuse changes after approval."""
    if not hashes or set(files) != set(hashes):
        raise ValueError("Input roles differ from consent.")
    result = {}
    for name, path in files.items():
        blob = path.read_bytes()
        if hashlib.sha256(blob).hexdigest() != hashes[name]:
            raise ValueError(f"The {name} file changed after consent.")
        slot, = api.upload([(name + path.suffix.lower(), blob)])
        if slot["sha256"] != hashes[name] or slot["bytes"] != len(blob):
            raise ValueError("Upload receipt differs from the approved input.")
        result[name] = slot
        del blob
    return result


#: The roles the engine's record grants for each people operation (worker/consent_record.py), beside disclosure.
ENGINE_ROLES = {"video.face_replace": ("face_rights", "target_rights", "non_deceptive"),
                "video.portrait_animate": ("face_rights", "performance_rights", "non_deceptive"),
                "audio.voice_convert": ("voice_owner", "performance_rights", "non_deceptive")}


def engine_record(api, consent: Path, project: str, op: str, label: str, **inputs: dict) -> dict:
    """Upload the engine's own render.consent.v1 record for one call: the project, where the checked local record
    says the permission is kept, the roles and the hash of each input. The engine refuses a people operation
    without it. The local rights record itself is never sent."""
    document = json.loads(Path(consent).read_bytes())["document"]
    doc = {"schema": "render.consent.v1", "project": project, "document": document, "disclosure": True,
           **dict.fromkeys(ENGINE_ROLES[op], True), "inputs": {param: slot["sha256"] for param, slot in inputs.items()}}
    slot, = api.upload([(f"consent_{label}.json", json.dumps(doc, sort_keys=True).encode())])
    return slot


def as_input(name: str, output: dict) -> dict:
    """Use a completed call's output as the next input, retaining the engine's size and checksum."""
    return {"name": name, **{k: output[k] for k in ("url", "sha256", "bytes")}}
