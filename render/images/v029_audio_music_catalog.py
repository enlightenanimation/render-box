"""Catalog, commercial-license audit, and opt-in install planner for v0.2.9 audio/music layers.

Stdlib-only and cloud-free: reads ``v029_audio_music_packages.json`` directly and emits
deterministic audit reports, domain summaries, capability maps, and offline install plans
for ``render_audio_music_v029.sh``.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

IMAGES_DIR = Path(__file__).resolve().parent
DEFAULT_CATALOG_PATH = IMAGES_DIR / "v029_audio_music_packages.json"
DEFAULT_MANIFEST_PATH = IMAGES_DIR / "MANIFEST.json"
DEFAULT_OPEN_MANIFEST_PATH = IMAGES_DIR / "open" / "MANIFEST.json"

ALLOWED_COMMERCIAL_SPDX: frozenset[str] = frozenset({
    "Apache-2.0",
    "BSD-2-Clause",
    "BSD-3-Clause",
    "ISC",
    "LGPL-2.1",
    "LGPL-2.1-or-later",
    "LGPL-3.0",
    "LGPL-3.0-or-later",
    "MIT",
    "MPL-2.0",
    "PSF-2.0",
    "Zlib",
})

DISALLOWED_LICENSE_RE = re.compile(
    r"non[- ]?commercial|research[- ]?only|\bagpl\b|(?<!l)\bgpl\b|\bcc[- ]?by[- ]?nc\b|"
    r"\bnc\b|proprietary|company[- ]?licensed|all\s+rights\s+reserved|"
    r"commercial\s+(?:arrangement|license\s+required)|source[- ]?available|"
    r"\bsspl\b|\bsupl\b|\bpolyform\b|\belastic[- ]?2\.0\b|\bmkl\b|\bfftw\b|"
    r"\bnoassertion\b|\bunknown\b|\bunspecified\b",
    re.IGNORECASE,
)

SUPPORTED_ARCHES = ("amd64", "arm64")
PROTECTED_VENVS = frozenset({
    "/opt/tools/gfx",
    "/opt/tools/ml",
    "/opt/tools/venv",
    "/opt/tools/sci",
})
BANNED_PACKAGES = frozenset({
    "rubberband",
    "pyrubberband",
    "pedalboard",
    "essentia",
    "aubio",
    "matchering",
    "mixxx",
    "surge-xt",
    "surgepy",
    "supercollider",
    "scsynth",
    "mingus",
    "faust",
    "cyfaust",
    "madmom",
    "mutagen",
    "ffmpeg-normalize",
    "dawdreamer",
    "pytsmod",
    "audioflux",
    "scamp",
    "abjad",
    "chord-extractor",
    "pyfluidsynth",
    "pymusicxml",
    # Wave 6 cross-audit rejections (GPL/AGPL/NC/WTFPL/proprietary/bundled-asset/metadata traps)
    "ssqueezepy",
    "pysfizz",
    "pesq",
    "pypesq",
    "torch-pesq",
    "audio-dsp",
    "swift-f0",
    "musicpy",
    "sf2-loader",
    "isobar",
    "pymusiclooper",
    "ten-vad",
    "python-osc",
    "soundscapy",
    "pyshroom",
    "compas-acoustics",
    "freesound-python",
    "pyFFTW",
    "lygia",
    "hydra-synth",
    "audiomotion-analyzer",
    "shaderflow",
    "signalflow",
    "pyo",
    "strudel",
    "tidalcycles",
    "sonic-pi",
    "praat-parselmouth",
    "pytaglib",
    "eyeD3",
    "traktor-nml-utils",
    "dj-crate",
    "rbox",
    "pylibcue",
    "pysrt",
    "aeneas",
    "whisper-timestamped",
    "dtw-python",
    "faster-whisper",
    "libchromaprint-tools",
    "ebooklib",
    "ketos",
    "birdnetlib",
    "birdnet",
    "pyartnet",
    "PyDMXControl",
    "aalink",
    "carabiner",
    "smpl",
    "chords2midi",
    "sf2utils",
    "python-ly",
    "lilypond",
    "abcm2ps",
    "musescore3",
    "ms3",
    "maialib",
    "leadsheet",
    "homr",
    "vocos",
    "torchcrepe",
    "torchfcpe",
    "sms-tools",
})
REQUIRED_PACKAGE_FIELDS = (
    "name",
    "domain",
    "installer",
    "version",
    "spdx",
    "architectures",
    "disk_mb",
    "ram_mb",
    "source_url",
    "smoke_cmd",
    "capabilities",
)


def load_catalog(path: Path | str | None = None) -> dict[str, Any]:
    """Read and parse the v0.2.9 audio/music package catalog JSON."""
    target = Path(path) if path is not None else DEFAULT_CATALOG_PATH
    return json.loads(target.read_text(encoding="utf-8"))


def _split_spdx_tokens(expr: str) -> list[str]:
    stripped = expr.strip()
    if not stripped:
        return []
    unwrapped = re.sub(r"[()]", " ", stripped)
    parts = re.split(r"\s+(?:AND|OR)\s+", unwrapped, flags=re.IGNORECASE)
    return [part.strip() for part in parts if part.strip()]


def reject_disallowed_license(spdx: str | None, *, context: str = "") -> None:
    """Raise ``ValueError`` unless ``spdx`` consists strictly of allowed commercial open licenses."""
    label = f" ({context})" if context else ""
    if not isinstance(spdx, str) or not spdx.strip():
        raise ValueError(f"missing or empty license expression{label}")
    raw = spdx.strip()
    if DISALLOWED_LICENSE_RE.search(raw):
        raise ValueError(f"disallowed license wording {raw!r}{label}")
    tokens = _split_spdx_tokens(raw)
    if not tokens:
        raise ValueError(f"empty license tokens in {raw!r}{label}")
    for token in tokens:
        if token not in ALLOWED_COMMERCIAL_SPDX:
            raise ValueError(
                f"license {token!r} is not in ALLOWED_COMMERCIAL_SPDX{label}"
            )


def _norm_pkg(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name.strip().lower())


def audit_catalog(
    catalog: dict[str, Any] | None = None,
    *,
    existing_manifest_names: set[str] | None = None,
) -> dict[str, Any]:
    """Validate licenses, schema, deduplication, venv isolation, and architecture metadata."""
    doc = load_catalog() if catalog is None else catalog
    faults: list[str] = []

    domains = doc.get("domains") or {}
    packages = doc.get("packages") or []
    already = doc.get("already_installed_references") or []
    native_refs = doc.get("native_dsp_references") or []
    dropped = doc.get("dropped_or_excluded") or []

    if not isinstance(domains, dict) or not domains:
        faults.append("catalog defines no domains")
    if not isinstance(packages, list) or not packages:
        faults.append("catalog defines no packages")

    policy_allowed = set((doc.get("license_policy") or {}).get("allowed_spdx") or [])
    if policy_allowed and policy_allowed != set(ALLOWED_COMMERCIAL_SPDX):
        extra = sorted(policy_allowed - set(ALLOWED_COMMERCIAL_SPDX))
        missing = sorted(set(ALLOWED_COMMERCIAL_SPDX) - policy_allowed)
        if extra:
            faults.append(f"license_policy.allowed_spdx has unexpected entries: {extra}")
        if missing:
            faults.append(f"license_policy.allowed_spdx misses entries: {missing}")

    existing_norm: set[str] = set()
    for ref in already:
        if isinstance(ref, dict) and ref.get("name"):
            existing_norm.add(_norm_pkg(ref["name"]))
            for alias in ref.get("aliases") or []:
                existing_norm.add(_norm_pkg(alias))
    if existing_manifest_names:
        for name in existing_manifest_names:
            existing_norm.add(_norm_pkg(name))

    banned_norm = {_norm_pkg(b) for b in BANNED_PACKAGES}
    seen_names: set[str] = set()
    license_counts: Counter[str] = Counter()
    total_disk_mb = 0
    max_ram_mb = 0

    for idx, pkg in enumerate(packages):
        label = pkg.get("name") or f"packages[{idx}]"
        for field in REQUIRED_PACKAGE_FIELDS:
            if field not in pkg or pkg[field] in (None, "", []):
                faults.append(f"{label}: missing required field {field!r}")
        norm = _norm_pkg(str(pkg.get("name") or ""))
        if not norm:
            continue
        if norm in seen_names:
            faults.append(f"{label}: duplicate package entry")
        seen_names.add(norm)

        if norm in banned_norm:
            faults.append(f"{label}: banned package must not appear in commercial-safe layer")
        if norm in existing_norm:
            faults.append(f"{label}: duplicates already-installed package in MANIFEST/references")
        for alias in pkg.get("aliases") or []:
            if _norm_pkg(alias) in existing_norm:
                faults.append(f"{label}: alias {alias!r} duplicates already-installed package")

        domain = pkg.get("domain")
        if domain not in domains:
            faults.append(f"{label}: unknown domain {domain!r}")

        installer = pkg.get("installer")
        if installer not in ("pypi", "apt"):
            faults.append(f"{label}: unsupported installer {installer!r}")
        if installer == "pypi":
            venv = pkg.get("venv")
            if not isinstance(venv, str) or not venv.startswith("/opt/tools/"):
                faults.append(f"{label}: pypi package requires venv under /opt/tools/")
            elif venv.rstrip("/") in PROTECTED_VENVS:
                faults.append(f"{label}: must not install into protected venv {venv}")
            elif venv.startswith("/opt/tools/eng-"):
                faults.append(f"{label}: must not install into engineering venv {venv}")
        elif installer == "apt" and not pkg.get("cli_binary"):
            faults.append(f"{label}: apt package must declare cli_binary")

        try:
            reject_disallowed_license(pkg.get("spdx"), context=label)
            license_counts[pkg["spdx"]] += 1
        except ValueError as err:
            faults.append(str(err))

        for dep in pkg.get("transitive_licenses") or []:
            comp = dep.get("component") or "transitive"
            if _norm_pkg(comp) in banned_norm:
                faults.append(f"{label}: transitive dependency {comp!r} is banned")
            try:
                reject_disallowed_license(dep.get("spdx"), context=f"{label} -> {comp}")
            except ValueError as err:
                faults.append(str(err))

        arches = pkg.get("architectures") or {}
        for arch in SUPPORTED_ARCHES:
            info = arches.get(arch)
            if not isinstance(info, dict) or not isinstance(info.get("available"), bool):
                faults.append(f"{label}: architectures.{arch} must include boolean 'available'")
            elif info.get("artifact") not in ("wheel", "sdist", "apt", "none"):
                faults.append(f"{label}: architectures.{arch}.artifact invalid: {info.get('artifact')!r}")

        disk_mb = pkg.get("disk_mb")
        ram_mb = pkg.get("ram_mb")
        if not isinstance(disk_mb, (int, float)) or disk_mb <= 0:
            faults.append(f"{label}: disk_mb must be positive")
        else:
            total_disk_mb += int(disk_mb)
        if not isinstance(ram_mb, (int, float)) or ram_mb <= 0:
            faults.append(f"{label}: ram_mb must be positive")
        else:
            max_ram_mb = max(max_ram_mb, int(ram_mb))

        source_url = str(pkg.get("source_url") or "")
        if not source_url.startswith("https://"):
            faults.append(f"{label}: source_url must be https://")

    for ref in native_refs:
        rlabel = ref.get("name") or "native_dsp_reference"
        try:
            reject_disallowed_license(ref.get("spdx"), context=f"native:{rlabel}")
        except ValueError as err:
            faults.append(str(err))
        src = str(ref.get("source_url") or "")
        if not src.startswith("https://"):
            faults.append(f"native:{rlabel}: source_url must be https://")

    return {
        "ok": not faults,
        "faults": faults,
        "package_count": len(packages),
        "domain_count": len(domains),
        "license_counts": dict(sorted(license_counts.items())),
        "total_disk_mb": total_disk_mb,
        "max_ram_mb": max_ram_mb,
        "already_installed_count": len(already),
        "native_reference_count": len(native_refs),
        "dropped_count": len(dropped),
    }


def domain_summary(catalog: dict[str, Any] | None = None) -> dict[str, dict[str, Any]]:
    """Summarize packages, footprints, licenses, and platform availability by domain."""
    doc = load_catalog() if catalog is None else catalog
    domains = doc.get("domains") or {}
    packages = doc.get("packages") or []
    summary: dict[str, dict[str, Any]] = {}
    for key, meta in domains.items():
        items = [p for p in packages if p.get("domain") == key]
        lic = Counter(p["spdx"] for p in items)
        venvs = sorted({p["venv"] for p in items if p.get("venv")})
        summary[key] = {
            "title": meta.get("title", key),
            "package_count": len(items),
            "packages": [p["name"] for p in items],
            "venvs": venvs,
            "apt_build_deps": list(meta.get("apt_build_deps") or []),
            "disk_mb": sum(int(p.get("disk_mb", 0)) for p in items),
            "peak_ram_mb": max((int(p.get("ram_mb", 0)) for p in items), default=0),
            "amd64_available": sum(1 for p in items if p.get("architectures", {}).get("amd64", {}).get("available")),
            "arm64_available": sum(1 for p in items if p.get("architectures", {}).get("arm64", {}).get("available")),
            "licenses": dict(sorted(lic.items())),
        }
    return summary


def op_capabilities(catalog: dict[str, Any] | None = None) -> dict[str, Any]:
    """Return audio/music capability mappings across domains and packages."""
    doc = load_catalog() if catalog is None else catalog
    by_feature: dict[str, dict[str, list[str]]] = {}
    by_domain: dict[str, list[str]] = {key: [] for key in (doc.get("domains") or {})}
    for pkg in doc.get("packages") or []:
        dom = pkg["domain"]
        for feat in pkg.get("capabilities") or []:
            bucket = by_feature.setdefault(feat, {"packages": [], "domains": []})
            if pkg["name"] not in bucket["packages"]:
                bucket["packages"].append(pkg["name"])
            if dom not in bucket["domains"]:
                bucket["domains"].append(dom)
            if feat not in by_domain.setdefault(dom, []):
                by_domain[dom].append(feat)
    for bucket in by_feature.values():
        bucket["packages"].sort()
        bucket["domains"].sort()
    for dom in by_domain:
        by_domain[dom].sort()
    return {
        "by_feature": dict(sorted(by_feature.items())),
        "by_domain": dict(sorted(by_domain.items())),
    }


def plan_layer_install(
    domain: str = "all",
    *,
    arch: str = "amd64",
    catalog: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a deterministic offline install plan for ``domain`` (or ``"all"``) on ``arch``."""
    doc = load_catalog() if catalog is None else catalog
    domains = doc.get("domains") or {}
    if arch not in SUPPORTED_ARCHES:
        raise ValueError(f"unsupported arch {arch!r}; expected one of {SUPPORTED_ARCHES}")
    if domain != "all" and domain not in domains:
        raise ValueError(f"unknown domain {domain!r}; expected 'all' or one of {sorted(domains)}")

    selected_domains = sorted(domains) if domain == "all" else [domain]
    packages = [p for p in (doc.get("packages") or []) if p.get("domain") in selected_domains]

    apt_build_deps: list[str] = []
    apt_packages: list[str] = []
    venv_groups: dict[str, list[dict[str, Any]]] = {}
    venv_pins: dict[str, list[str]] = {}
    skipped: list[dict[str, str]] = []
    smoke_checks: list[dict[str, str]] = []
    total_disk_mb = 0
    peak_ram_mb = 0

    for dom in selected_domains:
        for dep in domains[dom].get("apt_build_deps") or []:
            if dep not in apt_build_deps:
                apt_build_deps.append(dep)

    for pkg in packages:
        arch_info = (pkg.get("architectures") or {}).get(arch) or {}
        if not arch_info.get("available"):
            skipped.append({
                "name": pkg["name"],
                "domain": pkg["domain"],
                "reason": arch_info.get("note") or f"unavailable on {arch}",
            })
            continue
        total_disk_mb += int(pkg.get("disk_mb", 0))
        peak_ram_mb = max(peak_ram_mb, int(pkg.get("ram_mb", 0)))
        if pkg["installer"] == "apt":
            apt_packages.append(f"{pkg['name']}={pkg['version']}")
            smoke_checks.append({
                "name": pkg["name"],
                "kind": "cli",
                "venv": "",
                "cmd": pkg["smoke_cmd"],
            })
        else:
            venv = pkg["venv"]
            for pin in domains[pkg["domain"]].get("pip_pins") or []:
                if pin not in venv_pins.setdefault(venv, []):
                    venv_pins[venv].append(pin)
            venv_groups.setdefault(venv, []).append({
                "name": pkg["name"],
                "version": pkg["version"],
                "spec": f"{pkg['name']}=={pkg['version']}",
                "spdx": pkg["spdx"],
                "pin_cutoff": pkg.get("pin_cutoff") or "2026-12-27T00:00:00Z",
                "artifact": arch_info.get("artifact", "wheel"),
                "import_module": pkg.get("import_module") or "",
                "requires_torch_runtime": bool(pkg.get("requires_torch_runtime")),
                "offline_note": pkg.get("offline_note") or "",
            })
            smoke_checks.append({
                "name": pkg["name"],
                "kind": "python",
                "venv": venv,
                "cmd": pkg["smoke_cmd"],
            })

    commands: list[str] = []
    all_apt = sorted(set(apt_build_deps)) + [p.split("=", 1)[0] for p in apt_packages]
    if all_apt:
        dedup_apt = list(dict.fromkeys(all_apt))
        commands.append("apt-get install -y --no-install-recommends " + " ".join(dedup_apt))
    for venv in sorted(venv_groups):
        specs = [item["spec"] for item in venv_groups[venv]] + list(venv_pins.get(venv) or [])
        cutoff = max(item["pin_cutoff"] for item in venv_groups[venv])
        commands.append(f"uv venv {venv}")
        commands.append(
            f'UV_EXCLUDE_NEWER="{cutoff}" uv pip install --python {venv}/bin/python '
            + " ".join(f'"{spec}"' for spec in specs)
        )

    return {
        "schema": doc.get("schema", "v029-audio-music-catalog.v1"),
        "domain": domain,
        "selected_domains": selected_domains,
        "arch": arch,
        "apt_build_deps": sorted(set(apt_build_deps)),
        "apt_packages": apt_packages,
        "venv_groups": {k: venv_groups[k] for k in sorted(venv_groups)},
        "venv_pins": {k: venv_pins[k] for k in sorted(venv_pins)},
        "skipped": skipped,
        "smoke_checks": smoke_checks,
        "commands": commands,
        "total_disk_mb": total_disk_mb,
        "peak_ram_mb": peak_ram_mb,
    }


def _manifest_names(*manifest_paths: Path) -> set[str] | None:
    names: set[str] = set()
    found = False
    for path in manifest_paths:
        if path.is_file():
            found = True
            data = json.loads(path.read_text(encoding="utf-8"))
            names.update(
                str(row["name"])
                for row in data.get("binaries") or []
                if isinstance(row, dict) and row.get("name")
            )
    return names if found else None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="v0.2.9 audio/music package catalog and license audit tool")
    parser.add_argument("--catalog", default=str(DEFAULT_CATALOG_PATH), help="path to catalog JSON")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--audit", action="store_true", help="audit catalog licenses and invariants")
    group.add_argument("--summary", action="store_true", help="print per-domain summary JSON")
    group.add_argument("--capabilities", action="store_true", help="print audio/music capability map JSON")
    group.add_argument("--plan", action="store_true", help="print deterministic install plan")
    parser.add_argument("--domain", default="all", help="domain name or 'all' (for --plan)")
    parser.add_argument("--arch", default="amd64", choices=SUPPORTED_ARCHES, help="target arch (for --plan)")
    parser.add_argument("--format", default="json", choices=("json", "shell"), help="output format (for --plan)")
    args = parser.parse_args(argv)

    catalog = load_catalog(args.catalog)
    if args.summary:
        print(json.dumps(domain_summary(catalog), indent=2))
        return 0
    if args.capabilities:
        print(json.dumps(op_capabilities(catalog), indent=2))
        return 0
    if args.plan:
        plan = plan_layer_install(args.domain, arch=args.arch, catalog=catalog)
        if args.format == "shell":
            for cmd in plan["commands"]:
                print(cmd)
        else:
            print(json.dumps(plan, indent=2))
        return 0

    report = audit_catalog(
        catalog,
        existing_manifest_names=_manifest_names(DEFAULT_MANIFEST_PATH, DEFAULT_OPEN_MANIFEST_PATH),
    )
    print(json.dumps(report, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
