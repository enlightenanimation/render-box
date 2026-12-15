"""``media.credentials``: signs Content Credentials (a C2PA manifest) into a delivered file, or reads them back.

Signing embeds a manifest that names who made the file (the certificate's subject), with what (Render Box) and how
(an IPTC digital source type), and binds it to the file's bytes by a hash, so any later change to those bytes reads
back as a broken credential. The signing key and its certificate chain are the caller's: the worker generates none
and keeps none. The call has no open network, so no time-stamp authority is asked and the signature carries the
signer's certificate validity alone. A reader judges trust by its own list of roots: a certificate whose root is not
on it reads ``signingCredential.untrusted`` while the hash and signature still hold, and that is reported as such.
c2pa-python (Apache-2.0 or MIT, the Content Authenticity Initiative's binding of c2pa-rs)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
MAX_BYTES = 2_000_000_000
#: The file kinds this op signs and reads: suffix to the media type c2pa-rs is given.
FORMATS = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
           ".tif": "image/tiff", ".tiff": "image/tiff", ".gif": "image/gif", ".avif": "image/avif",
           ".svg": "image/svg+xml", ".mp4": "video/mp4", ".mov": "video/quicktime", ".m4a": "audio/mp4",
           ".wav": "audio/wav", ".mp3": "audio/mpeg", ".flac": "audio/flac", ".pdf": "application/pdf"}
ALGS = ("es256", "es384", "es512", "ps256", "ps384", "ps512", "ed25519")
#: The IPTC digital source types a call may name (http://cv.iptc.org/newscodes/digitalsourcetype/).
SOURCE_TYPES = ("algorithmicMedia", "trainedAlgorithmicMedia", "compositeWithTrainedAlgorithmicMedia",
                "compositeSynthetic", "composite", "digitalCapture")
IPTC = "http://cv.iptc.org/newscodes/digitalsourcetype/"
#: Validation codes that leave a credential whole: trust is the reader's own list, OCSP needs a network.
NOT_DAMAGE = ("signingCredential.untrusted", "signingCredential.ocsp.skipped", "timeStamp.untrusted")
GENERATOR = "Render Box"


class Absent(Exception):
    """The image does not hold c2pa-python."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The file gave no result worth using."""


def _c2pa() -> Any:
    try:
        import c2pa  # noqa: PLC0415 - the image's package, imported only when a call runs
    except ImportError:
        raise Absent("c2pa-python is not in this image") from None
    return c2pa


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def read_back(path: Path, mime: str) -> dict[str, Any]:
    """What a file's Content Credentials say: ``present`` false when it carries none; otherwise the validation state,
    the active manifest's signer, generator, title and source type, the failure codes and whether any of them damages
    the credential (a code outside ``NOT_DAMAGE``)."""
    c2pa = _c2pa()
    try:
        with path.open("rb") as handle:
            reader = c2pa.Reader(mime, handle)
            store = json.loads(reader.json())
            state = reader.get_validation_state()
    except c2pa.C2paError as error:
        if "ManifestNotFound" in type(error).__name__ or "no JUMBF" in str(error) or "ManifestNotFound" in str(error):
            return {"present": False}
        raise Failure(f"the credentials could not be read: {str(error)[:300]}") from None
    active = store.get("manifests", {}).get(store.get("active_manifest") or "", {})
    results = (store.get("validation_results") or {}).get("activeManifest") or {}
    failures = sorted({row.get("code", "") for row in results.get("failure", [])})
    sources = [action.get("digitalSourceType", "").removeprefix(IPTC)
               for assertion in active.get("assertions", []) if assertion.get("label", "").startswith("c2pa.actions")
               for action in (assertion.get("data") or {}).get("actions", []) if action.get("digitalSourceType")]
    signature = active.get("signature_info") or {}
    return {"present": True, "state": state, "intact": not [code for code in failures if code not in NOT_DAMAGE],
            "trusted": "signingCredential.untrusted" not in failures and "signingCredential.trusted" in
            {row.get("code") for row in results.get("success", [])},
            "failures": failures, "manifests": len(store.get("manifests", {})),
            "signer": {key: signature.get(key) for key in ("common_name", "issuer", "alg", "cert_serial_number")},
            "generator": [row.get("name") for row in active.get("claim_generator_info", [])],
            "title": active.get("title"), "digital_source_type": sources[0] if sources else None}


def credentials(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """The call: ``mode`` sign (default) writes ``out/signed<suffix>`` and ``out/credentials.json``; read writes only
    the report. A signed file is read back before it is kept, and one that does not read back whole fails."""
    source = Path(str(params["file"]))
    suffix = source.suffix.lower()
    if suffix not in FORMATS:
        raise Refusal(f"params.file is one of {', '.join(sorted(FORMATS))}")
    if not source.is_file() or source.stat().st_size > MAX_BYTES:
        raise Refusal(f"params.file is a file of at most {MAX_BYTES // 1_000_000} MB")
    mime, mode = FORMATS[suffix], str(params.get("mode", "sign"))
    OUT.mkdir(exist_ok=True)
    report: dict[str, Any] = {"mode": mode, "format": mime, "input_sha256": _sha256(source),
                              "input_bytes": source.stat().st_size}
    before = read_back(source, mime)
    if mode == "read":
        report["credentials"] = before
    else:
        report.update(_sign(source, mime, suffix, params, before))
    (OUT / "credentials.json").write_text(json.dumps(report, indent=2, sort_keys=True))
    found = report["credentials"]
    return {"credentials": "absent" if not found["present"] else ("intact" if found["intact"] else "damaged")}


def _sign(source: Path, mime: str, suffix: str, params: Mapping[str, Any], before: Mapping[str, Any]) -> dict[str, Any]:
    c2pa = _c2pa()
    if "cert" not in params or "key" not in params:
        raise Refusal("mode sign needs params.cert (the PEM certificate chain, signer first) and params.key (its PEM key)")
    chain = Path(str(params["cert"])).read_bytes()
    key = Path(str(params["key"])).read_bytes()
    if b"ENCRYPTED" in key:
        raise Refusal("params.key is an unencrypted PEM private key")
    if chain.count(b"BEGIN CERTIFICATE") < 2:
        raise Refusal("params.cert holds the signer's certificate and the CA certificates above it, at least two: "
                      "C2PA refuses a self-signed signer")
    alg, source_type = str(params.get("alg", "es256")), str(params.get("source_type", "algorithmicMedia"))
    actions: list[dict[str, Any]] = []
    if before.get("present"):
        actions.append({"action": "c2pa.opened", "parameters": {"ingredientIds": ["parent"]}})
        actions.append({"action": "c2pa.edited", "digitalSourceType": IPTC + source_type})
    else:
        actions.append({"action": "c2pa.created", "digitalSourceType": IPTC + source_type})
    manifest = {"claim_generator_info": [{"name": GENERATOR}], "title": str(params.get("title") or source.name),
                "assertions": [{"label": "c2pa.actions", "data": {"actions": actions}}]}
    target = OUT / f"signed{suffix}"
    try:
        signer = c2pa.Signer.from_info(c2pa.C2paSignerInfo(alg=alg, sign_cert=chain, private_key=key, ta_url=None))
        builder = c2pa.Builder(manifest)
        if before.get("present"):
            with source.open("rb") as parent:
                builder.add_ingredient({"title": source.name, "relationship": "parentOf", "label": "parent"}, mime, parent)
        with source.open("rb") as read, target.open("w+b") as write:
            builder.sign(signer, mime, read, write)
    except c2pa.C2paError as error:
        target.unlink(missing_ok=True)
        raise Refusal(f"c2pa refused to sign: {str(error)[:300]} (check that params.alg matches the key)") from None
    after = read_back(target, mime)
    if not after.get("present") or not after["intact"]:
        target.unlink(missing_ok=True)
        raise Failure(f"the signed file did not read back whole: {after.get('failures')}")
    return {"credentials": after, "had_credentials": bool(before.get("present")), "alg": alg,
            "output": target.as_posix(), "output_sha256": _sha256(target), "output_bytes": target.stat().st_size}
