#!/usr/bin/env python3
"""Offline v0.2.9 pre-bake readiness checker (stdlib-only, cloud-free).

Validates the eight pre-bake gates without making network requests, starting
paid image bakes, or claiming any cloud service is deployed:

1. ``preflight``: ``images/preflight.py`` offline (``faults == 0``).
2. ``engineering_catalog``: ``v029_engineering_catalog.py --audit`` (22 packages, 0 faults).
3. ``audio_music_catalog``: ``v029_audio_music_catalog.py --audit`` (110 packages, 0 faults).
4. ``shell_syntax_and_dry_run``: ``/bin/bash -n`` and ``--dry-run`` on v0.2.9 layer
   scripts (15 combined venvs), plus ``/bin/bash -n`` on optional checkout deploy scripts when present.
5. ``indexes_and_skills``: ``build_index.py --check``, ``skill_dedup_audit.py --check``
   (``canonical_unique_skill_count >= 350``), and optional sibling brief-pack ``--check``.
6. ``op_packs_union``: ``V029_AUDIO_PACK`` (12 ops) + ``V029_ENGINEERING_PACK`` (7 ops)
   merged with ``ops.CORE`` via ``ops.build_table`` (19 new ops, zero collisions).
7. ``mcp_perf_eval``: optional ``--with-perf`` invocation of ``ci/mcp_perf_eval.py``.
8. ``deploy_and_bake_checklist``: truthful offline checklist with zero live claims.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

IMAGES_DIR = Path(__file__).resolve().parent
RENDER_DIR = IMAGES_DIR.parent

EXPECTED_ENGINEERING_PACKAGES = 22
EXPECTED_AUDIO_PACKAGES = 110
EXPECTED_COMBINED_VENVS = 15
EXPECTED_MIN_CANONICAL_SKILLS = 350
EXPECTED_AUDIO_OPS = 12
EXPECTED_ENGINEERING_OPS = 7
EXPECTED_NEW_OPS = EXPECTED_AUDIO_OPS + EXPECTED_ENGINEERING_OPS

# Repo-relative optional paths assembled from segments so this exported file holds no
# private workspace path literals.
_DEPLOY_SCRIPT_SEGMENTS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("gateway_deploy", ("execution", "video", "runner", "deploy_gateway.sh")),
    (
        "autodeploy_container",
        ("execution", "studio_server", "deploy", "azure", "autodeploy", "container_release.sh"),
    ),
)
_OPTIONAL_PACKS_SEGMENTS: tuple[str, ...] = ("execution", "video", "creative", "build_packs.py")
_PRIVATE_SKILLS_SEGMENTS: tuple[str, ...] = ("execution", "video", "creative", "skills")

_SUBPROCESS_TIMEOUT_S = 180


def _exec_cmd(
    cmd: list[str],
    *,
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
    timeout: int = _SUBPROCESS_TIMEOUT_S,
) -> subprocess.CompletedProcess[str]:
    merged_env = dict(os.environ)
    if env:
        merged_env.update(env)
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd is not None else None,
        env=merged_env,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )


def _parse_json_output(text: str) -> dict[str, Any] | None:
    stripped = text.strip()
    if not stripped:
        return None
    try:
        parsed = json.loads(stripped)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        pass
    for line in stripped.splitlines():
        candidate = line.strip()
        if candidate.startswith("{") and candidate.endswith("}"):
            try:
                parsed = json.loads(candidate)
                if isinstance(parsed, dict):
                    return parsed
            except json.JSONDecodeError:
                continue
    return None


def _short_err(proc: subprocess.CompletedProcess[str]) -> str:
    detail = (proc.stderr or proc.stdout or "").strip()
    return detail[:400] if detail else f"exit code {proc.returncode}"


def gate_preflight(python_bin: str, images_dir: Path) -> dict[str, Any]:
    script = images_dir / "preflight.py"
    if not script.is_file():
        return {"ok": False, "error": f"missing {script.name}"}
    proc = _exec_cmd([python_bin, "-I", str(script)])
    data = _parse_json_output(proc.stdout)
    ok = (
        proc.returncode == 0
        and data is not None
        and data.get("preflight") == "pass"
        and data.get("faults") == 0
        and data.get("online") is False
    )
    result: dict[str, Any] = {
        "ok": ok,
        "exit_code": proc.returncode,
        "details": data or {},
    }
    if not ok:
        result["error"] = _short_err(proc)
    return result


def _gate_catalog(
    python_bin: str,
    images_dir: Path,
    script_name: str,
    expected_packages: int,
) -> dict[str, Any]:
    script = images_dir / script_name
    if not script.is_file():
        return {"ok": False, "error": f"missing {script_name}"}
    proc = _exec_cmd([python_bin, "-I", str(script), "--audit"])
    data = _parse_json_output(proc.stdout)
    faults = data.get("faults") if data is not None else None
    package_count = data.get("package_count") if data is not None else None
    ok = (
        proc.returncode == 0
        and data is not None
        and data.get("ok") is True
        and faults == []
        and package_count == expected_packages
    )
    result: dict[str, Any] = {
        "ok": ok,
        "exit_code": proc.returncode,
        "expected_packages": expected_packages,
        "package_count": package_count,
        "fault_count": len(faults) if isinstance(faults, list) else None,
        "domain_count": data.get("domain_count") if data is not None else None,
        "total_disk_mb": data.get("total_disk_mb") if data is not None else None,
        "max_ram_mb": data.get("max_ram_mb") if data is not None else None,
    }
    if not ok:
        result["error"] = _short_err(proc) if proc.returncode != 0 else (
            f"expected ok=True, faults=[], package_count={expected_packages}; got {data}"
        )
    return result


def gate_shell_syntax_and_dry_run(
    python_bin: str,
    images_dir: Path,
    repo_root: Path,
    arch: str,
) -> dict[str, Any]:
    layer_scripts = (
        ("combined", "render_v029_all_layers.sh", "v029-all-layers-plan.v1"),
        ("engineering", "render_engineering_v029.sh", "v029-engineering-catalog.v1"),
        ("audio_music", "render_audio_music_v029.sh", "v029-audio-music-catalog.v1"),
    )
    checks: dict[str, Any] = {}
    all_ok = True
    env = {"PYTHON_BIN": python_bin}

    for label, name, expected_schema in layer_scripts:
        script = images_dir / name
        if not script.is_file():
            checks[label] = {"ok": False, "error": f"missing {name}"}
            all_ok = False
            continue
        syn = _exec_cmd(["/bin/bash", "-n", str(script)])
        if syn.returncode != 0:
            checks[label] = {"ok": False, "syntax_ok": False, "error": _short_err(syn)}
            all_ok = False
            continue
        dry = _exec_cmd(
            ["/bin/bash", str(script), "--arch", arch, "--dry-run"],
            env=env,
        )
        plan = _parse_json_output(dry.stdout)
        plan_ok = (
            dry.returncode == 0
            and plan is not None
            and plan.get("schema") == expected_schema
        )
        if label == "combined" and plan is not None:
            plan_ok = (
                plan_ok
                and plan.get("mode") == "dry_run"
                and plan.get("network_calls") is False
                and plan.get("ok") is True
                and plan.get("venv_count") == EXPECTED_COMBINED_VENVS
                and plan.get("venv_conflicts") == []
                and plan.get("protected_venv_hits") == []
            )
        entry: dict[str, Any] = {
            "ok": plan_ok,
            "syntax_ok": True,
            "dry_run_exit_code": dry.returncode,
            "schema": plan.get("schema") if plan else None,
        }
        if label == "combined":
            entry["expected_venv_count"] = EXPECTED_COMBINED_VENVS
        if plan is not None:
            entry["venv_count"] = plan.get("venv_count", len(plan.get("venv_groups", {})))
            entry["total_disk_mb"] = plan.get("total_disk_mb")
            entry["peak_ram_mb"] = plan.get("peak_ram_mb")
            if "venv_conflicts" in plan:
                entry["venv_conflicts"] = plan["venv_conflicts"]
            if "skipped" in plan:
                entry["skipped_count"] = len(plan["skipped"])
        if not plan_ok:
            entry["error"] = _short_err(dry)
            all_ok = False
        checks[label] = entry

    optional_scripts: dict[str, Any] = {}
    for label, segments in _DEPLOY_SCRIPT_SEGMENTS:
        target = repo_root.joinpath(*segments)
        if not target.is_file():
            optional_scripts[label] = {"ok": True, "status": "not_in_layout"}
            continue
        syn = _exec_cmd(["/bin/bash", "-n", str(target)])
        s_ok = syn.returncode == 0
        optional_scripts[label] = {
            "ok": s_ok,
            "status": "checked",
            "syntax_ok": s_ok,
            "exit_code": syn.returncode,
        }
        if not s_ok:
            optional_scripts[label]["error"] = _short_err(syn)
            all_ok = False

    return {
        "ok": all_ok,
        "arch": arch,
        "layer_scripts": checks,
        "deploy_scripts": optional_scripts,
    }


def gate_indexes_and_skills(
    python_bin: str,
    render_dir: Path,
    repo_root: Path,
    min_canonical_skills: int = EXPECTED_MIN_CANONICAL_SKILLS,
) -> dict[str, Any]:
    index_dir = render_dir / "docs" / "index"
    checks: dict[str, Any] = {}
    all_ok = True

    build_index = index_dir / "build_index.py"
    if not build_index.is_file():
        checks["build_index"] = {"ok": False, "error": "missing docs/index/build_index.py"}
        all_ok = False
    else:
        proc = _exec_cmd([python_bin, str(build_index), "--check"], cwd=render_dir)
        bi_ok = proc.returncode == 0
        checks["build_index"] = {"ok": bi_ok, "exit_code": proc.returncode}
        if not bi_ok:
            checks["build_index"]["error"] = _short_err(proc)
            all_ok = False

    dedup = index_dir / "skill_dedup_audit.py"
    private_skills = repo_root.joinpath(*_PRIVATE_SKILLS_SEGMENTS)
    if not dedup.is_file():
        checks["skill_dedup_audit"] = {"ok": False, "error": "missing docs/index/skill_dedup_audit.py"}
        all_ok = False
    elif not private_skills.is_dir():
        checks["skill_dedup_audit"] = {
            "ok": True,
            "status": "not_in_layout",
            "note": "sibling private skills tree absent in this layout",
        }
    else:
        proc = _exec_cmd(
            [
                python_bin,
                str(dedup),
                "--check",
                "--min-canonical",
                str(min_canonical_skills),
            ],
            cwd=repo_root,
        )
        summary = _parse_json_output(proc.stdout)
        canon = summary.get("canonical_unique_skill_count") if summary else None
        dup_pairs = summary.get("new_duplicate_pair_count") if summary else None
        priv_viol = summary.get("privacy_violation_count") if summary else None
        sd_ok = (
            proc.returncode == 0
            and summary is not None
            and isinstance(canon, int)
            and canon >= min_canonical_skills
            and dup_pairs == 0
            and priv_viol == 0
        )
        checks["skill_dedup_audit"] = {
            "ok": sd_ok,
            "status": "checked",
            "exit_code": proc.returncode,
            "min_canonical": min_canonical_skills,
            "canonical_unique_skill_count": canon,
            "new_duplicate_pair_count": dup_pairs,
            "privacy_violation_count": priv_viol,
        }
        if not sd_ok:
            checks["skill_dedup_audit"]["error"] = _short_err(proc)
            all_ok = False

    packs_script = repo_root.joinpath(*_OPTIONAL_PACKS_SEGMENTS)
    if not packs_script.is_file():
        checks["sibling_brief_packs"] = {"ok": True, "status": "not_in_layout"}
    else:
        proc = _exec_cmd([python_bin, str(packs_script), "--check"], cwd=repo_root)
        bp_ok = proc.returncode == 0
        checks["sibling_brief_packs"] = {
            "ok": bp_ok,
            "status": "checked",
            "exit_code": proc.returncode,
        }
        if not bp_ok:
            checks["sibling_brief_packs"]["error"] = _short_err(proc)
            all_ok = False

    return {"ok": all_ok, "checks": checks}


def gate_op_packs_union(python_bin: str, render_dir: Path) -> dict[str, Any]:
    audio_mod = render_dir / "worker" / "ops_v029_audio.py"
    eng_mod = render_dir / "worker" / "ops_v029_engineering.py"
    missing = [p.name for p in (audio_mod, eng_mod) if not p.is_file()]
    if missing:
        return {
            "ok": False,
            "error": f"missing op-pack module(s): {', '.join(missing)}",
            "expected_audio_ops": EXPECTED_AUDIO_OPS,
            "expected_engineering_ops": EXPECTED_ENGINEERING_OPS,
            "expected_new_ops": EXPECTED_NEW_OPS,
        }

    pkg_name = render_dir.name
    pkg_parent = os.path.dirname(os.fspath(render_dir.resolve()))
    probe = (
        "import importlib, json, sys\n"
        "pkg = sys.argv[1]\n"
        "ops = importlib.import_module(f'{pkg}.ops')\n"
        "aud = importlib.import_module(f'{pkg}.worker.ops_v029_audio')\n"
        "eng = importlib.import_module(f'{pkg}.worker.ops_v029_engineering')\n"
        "audio_pack = aud.V029_AUDIO_PACK\n"
        "eng_pack = eng.V029_ENGINEERING_PACK\n"
        "core_table = ops.build_table((ops.CORE,))\n"
        "merged = ops.build_table((ops.CORE, audio_pack, eng_pack))\n"
        "audio_names = sorted(r.name for r in audio_pack.rows)\n"
        "eng_names = sorted(r.name for r in eng_pack.rows)\n"
        "print(json.dumps({\n"
        "    'core_op_count': len(core_table),\n"
        "    'audio_op_count': len(audio_pack.rows),\n"
        "    'audio_ops': audio_names,\n"
        "    'engineering_op_count': len(eng_pack.rows),\n"
        "    'engineering_ops': eng_names,\n"
        "    'combined_op_count': len(merged),\n"
        "    'new_op_count': len(merged) - len(core_table),\n"
        "    'overlap_with_core': sorted(set(core_table) & (set(audio_names) | set(eng_names))),\n"
        "    'overlap_between_packs': sorted(set(audio_names) & set(eng_names)),\n"
        "}))\n"
    )
    existing_pp = os.environ.get("PYTHONPATH", "")
    new_pp = f"{pkg_parent}{os.pathsep}{existing_pp}" if existing_pp else pkg_parent
    proc = _exec_cmd([python_bin, "-c", probe, pkg_name], env={"PYTHONPATH": new_pp})
    data = _parse_json_output(proc.stdout)
    ok = (
        proc.returncode == 0
        and data is not None
        and data.get("audio_op_count") == EXPECTED_AUDIO_OPS
        and data.get("engineering_op_count") == EXPECTED_ENGINEERING_OPS
        and data.get("new_op_count") == EXPECTED_NEW_OPS
        and data.get("overlap_with_core") == []
        and data.get("overlap_between_packs") == []
    )
    result: dict[str, Any] = {
        "ok": ok,
        "exit_code": proc.returncode,
        "expected_audio_ops": EXPECTED_AUDIO_OPS,
        "expected_engineering_ops": EXPECTED_ENGINEERING_OPS,
        "expected_new_ops": EXPECTED_NEW_OPS,
    }
    if data is not None:
        result.update(data)
    if not ok:
        result["error"] = _short_err(proc) if proc.returncode != 0 else (
            f"op-pack union invariant mismatch: {data}"
        )
    return result


def gate_mcp_perf_eval(
    python_bin: str,
    render_dir: Path,
    *,
    with_perf: bool,
    perf_baseline: Path | None = None,
    perf_split: str | None = None,
    perf_sample: int | None = None,
) -> dict[str, Any]:
    if not with_perf:
        return {
            "ok": True,
            "status": "skipped",
            "enabled": False,
            "note": "optional gate; pass --with-perf to evaluate ci/mcp_perf_eval.py",
        }
    script = render_dir / "ci" / "mcp_perf_eval.py"
    baseline = perf_baseline or (render_dir / "ci" / "mcp_perf_baseline.json")
    if not script.is_file():
        return {"ok": False, "status": "checked", "enabled": True, "error": "missing ci/mcp_perf_eval.py"}
    if not baseline.is_file():
        return {"ok": False, "status": "checked", "enabled": True, "error": f"missing baseline {baseline.name}"}

    with tempfile.TemporaryDirectory(prefix="v029-perf-") as tmp_dir:
        out_json = Path(tmp_dir) / "report.json"
        cmd = [python_bin, str(script), "--baseline", str(baseline), "--json", str(out_json)]
        if perf_split:
            cmd.extend(["--split", perf_split])
        if perf_sample is not None:
            cmd.extend(["--sample", str(perf_sample)])
        proc = _exec_cmd(cmd, cwd=render_dir, timeout=300)
        report = _parse_json_output(out_json.read_text(encoding="utf-8")) if out_json.is_file() else None
        evaluation = report.get("evaluation") if isinstance(report, dict) else None
        passed = bool(evaluation.get("passed")) if isinstance(evaluation, dict) else False
        checks = evaluation.get("checks") if isinstance(evaluation, dict) else None
        total_gates = len(checks) if isinstance(checks, list) else None
        passed_gates = (
            sum(1 for row in checks if isinstance(row, dict) and row.get("passed"))
            if isinstance(checks, list)
            else None
        )
        ok = proc.returncode == 0 and passed
        result: dict[str, Any] = {
            "ok": ok,
            "status": "checked",
            "enabled": True,
            "exit_code": proc.returncode,
            "passed": passed,
            "passed_gates": passed_gates,
            "total_gates": total_gates,
        }
        if not ok:
            result["error"] = _short_err(proc)
        return result


def build_deploy_and_bake_checklist(arch: str, repo_root: Path) -> dict[str, Any]:
    gateway_script = next(
        repo_root.joinpath(*segs).relative_to(repo_root).as_posix()
        for label, segs in _DEPLOY_SCRIPT_SEGMENTS
        if label == "gateway_deploy"
    )
    autodeploy_script = next(
        repo_root.joinpath(*segs).relative_to(repo_root).as_posix()
        for label, segs in _DEPLOY_SCRIPT_SEGMENTS
        if label == "autodeploy_container"
    )
    has_studio_scripts = (
        (repo_root / gateway_script).is_file() and (repo_root / autodeploy_script).is_file()
    )
    steps = [
        "1. Verify git tree is clean on the intended commit and CI checks are green before any bake.",
        f"2. Preview the exact opt-in v0.2.9 layer plan locally: bash images/render_v029_all_layers.sh --arch {arch} --dry-run",
        "3. On the bake host (with operator approval), bake CPU/GPU base images separately from opt-in v0.2.9 layers; keep core image venvs untouched.",
        f"4. Inside an Ubuntu image build stage for v0.2.9 layers, invoke: bash images/render_v029_all_layers.sh --arch {arch}",
        "5. Confirm every isolated /opt/tools/{eng,audio}-v029-* venv smoke check passes and /opt/tools/gfx remains clean.",
    ]
    if has_studio_scripts:
        steps.extend([
            f"6. Verify gateway deployment script on the operator Mac before live rollout: bash -n {gateway_script}",
            f"7. Verify container rollout script on the operator Mac before live rollout: bash -n {autodeploy_script}",
            "8. Observe live health endpoints and one real smoke task after rollout; offline readiness does not certify live status.",
        ])
    else:
        steps.append(
            "6. Deploy through your own host pipeline and verify one real smoke task; offline readiness does not certify live status."
        )
    return {
        "ok": True,
        "bake_executed": False,
        "cloud_deployed": False,
        "live_status": "unverified_offline",
        "arch": arch,
        "steps": steps,
    }


def evaluate_readiness(
    *,
    arch: str = "amd64",
    with_perf: bool = False,
    perf_baseline: Path | None = None,
    perf_split: str | None = None,
    perf_sample: int | None = None,
    python_bin: str | None = None,
    render_dir: Path | None = None,
    repo_root: Path | None = None,
    min_canonical_skills: int = EXPECTED_MIN_CANONICAL_SKILLS,
) -> dict[str, Any]:
    py = python_bin or sys.executable
    rdir = (render_dir or RENDER_DIR).resolve()
    idir = rdir / "images"
    root = (repo_root or Path.cwd()).resolve()

    gates: dict[str, dict[str, Any]] = {
        "preflight": gate_preflight(py, idir),
        "engineering_catalog": _gate_catalog(
            py, idir, "v029_engineering_catalog.py", EXPECTED_ENGINEERING_PACKAGES
        ),
        "audio_music_catalog": _gate_catalog(
            py, idir, "v029_audio_music_catalog.py", EXPECTED_AUDIO_PACKAGES
        ),
        "shell_syntax_and_dry_run": gate_shell_syntax_and_dry_run(py, idir, root, arch),
        "indexes_and_skills": gate_indexes_and_skills(
            py, rdir, root, min_canonical_skills=min_canonical_skills
        ),
        "op_packs_union": gate_op_packs_union(py, rdir),
        "mcp_perf_eval": gate_mcp_perf_eval(
            py,
            rdir,
            with_perf=with_perf,
            perf_baseline=perf_baseline,
            perf_split=perf_split,
            perf_sample=perf_sample,
        ),
        "deploy_and_bake_checklist": build_deploy_and_bake_checklist(arch, root),
    }

    failed_gates = [name for name, g in gates.items() if not g.get("ok")]
    passed_count = len(gates) - len(failed_gates)
    return {
        "schema": "v029-bake-readiness.v1",
        "ok": len(failed_gates) == 0,
        "offline": True,
        "network_calls": False,
        "bake_executed": False,
        "cloud_deployed": False,
        "arch": arch,
        "gate_count": len(gates),
        "passed_count": passed_count,
        "failed_gates": failed_gates,
        "gates": gates,
    }


def _detect_arch() -> str:
    machine = os.uname().machine.lower()
    if machine in ("x86_64", "amd64"):
        return "amd64"
    if machine in ("aarch64", "arm64"):
        return "arm64"
    return "amd64"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arch", choices=("amd64", "arm64"), default=_detect_arch())
    parser.add_argument("--with-perf", action="store_true", help="Execute offline ci/mcp_perf_eval.py gate.")
    parser.add_argument("--perf-baseline", type=Path, default=None)
    parser.add_argument("--perf-split", choices=("dev", "heldout", "all"), default=None)
    parser.add_argument("--perf-sample", type=int, default=None)
    parser.add_argument("--python", dest="python_bin", default=sys.executable)
    parser.add_argument("--render-dir", type=Path, default=RENDER_DIR)
    parser.add_argument("--repo-root", type=Path, default=None)
    parser.add_argument("--min-canonical-skills", type=int, default=EXPECTED_MIN_CANONICAL_SKILLS)
    parser.add_argument("--out", type=Path, default=None, help="Optional path to also write the JSON report.")
    args = parser.parse_args(argv)

    report = evaluate_readiness(
        arch=args.arch,
        with_perf=args.with_perf,
        perf_baseline=args.perf_baseline,
        perf_split=args.perf_split,
        perf_sample=args.perf_sample,
        python_bin=args.python_bin,
        render_dir=args.render_dir,
        repo_root=args.repo_root,
        min_canonical_skills=args.min_canonical_skills,
    )
    rendered = json.dumps(report, indent=2)
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
