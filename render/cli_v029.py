"""Offline JSON diagnostic CLI for Render Box v0.2.9 modules.

Usage::

    python -m render.cli_v029 <subcommand> [options]

Subcommands: ``status``, ``pack-ops``, ``catalog-audit``, ``mjx-audit <xml>``,
``skill-audit``, ``fleet-advise <input.json>``, ``coldstart-plan``,
``score``, ``resample-fx``, ``visual-reactive``, ``story-env``, ``ki-ablation``.

Pure standard library and cloud-free: performs zero network or cloud calls and
emits deterministic JSON to stdout.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Mapping, Sequence

from . import ops, staging_cache, v029_runtime_hooks
from .docs.index import skill_dedup_audit
from .images import v029_audio_music_catalog, v029_engineering_catalog
from .tiers import coldstart_optimizer, fleet_optimizer
from .worker import mjx_audit

RENDER_DIR = Path(__file__).resolve().parent
DEFAULT_MANIFEST_PATH = RENDER_DIR / "images" / "MANIFEST.json"
DEFAULT_WEIGHTS_DIR = RENDER_DIR / "images" / "weights"


def _emit(payload: Mapping[str, Any]) -> None:
    print(json.dumps(payload, indent=2, sort_keys=True))


def _load_json_file(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _cmd_status(args: argparse.Namespace) -> int:
    env_source: Mapping[str, str] = {} if args.defaults_only else os.environ
    cfg = v029_runtime_hooks.config_from_env(env_source)
    flags = cfg.as_flag_dict()
    audio_probe = v029_runtime_hooks.probe_pack("audio")
    eng_probe = v029_runtime_hooks.probe_pack("engineering")
    sibling_flags = {
        "staging_cache_module": {
            "env": staging_cache.CACHE_ENV_VAR,
            "enabled": str(env_source.get(staging_cache.CACHE_ENV_VAR, "")).strip().lower()
            in {"1", "true", "yes", "on"},
        },
        "fleet_optimizer": {
            "env": fleet_optimizer.OPTIMIZER_ENV,
            "enabled": fleet_optimizer.fleet_optimizer_enabled(env_source),
        },
        "coldstart_optimizer": {
            "env": coldstart_optimizer.COLDSTART_ENV_VAR,
            "enabled": str(env_source.get(coldstart_optimizer.COLDSTART_ENV_VAR, "")).strip().lower()
            in {"1", "true", "yes", "on"},
        },
    }
    _emit(
        {
            "schema": "render.v029_cli.status.v1",
            "cloud_calls": False,
            "all_defaults_off": True,
            "flags": flags,
            "sibling_flags": sibling_flags,
            "core_ops": {
                "row_count": len(ops.CORE.rows),
                "offered_count": len(ops.OFFERED_OPS),
            },
            "optional_packs": {
                "audio": {
                    "available": audio_probe["available"],
                    "op_count": audio_probe["op_count"],
                    "error": audio_probe["error"],
                },
                "engineering": {
                    "available": eng_probe["available"],
                    "op_count": eng_probe["op_count"],
                    "error": eng_probe["error"],
                },
            },
        }
    )
    return 0


def _cmd_pack_ops(args: argparse.Namespace) -> int:
    selected = args.pack
    audio_probe = v029_runtime_hooks.probe_pack("audio")
    eng_probe = v029_runtime_hooks.probe_pack("engineering")

    packs_to_join: list[ops.Pack] = [ops.CORE]
    if selected in ("all", "audio") and audio_probe["available"]:
        pack_obj, _ = v029_runtime_hooks._load_pack_object("audio")
        if pack_obj is not None:
            packs_to_join.append(pack_obj)
    if selected in ("all", "engineering") and eng_probe["available"]:
        pack_obj, _ = v029_runtime_hooks._load_pack_object("engineering")
        if pack_obj is not None:
            packs_to_join.append(pack_obj)

    collision_error: str | None = None
    total_ops = len(ops.CORE.rows)
    try:
        table = ops.build_table(tuple(packs_to_join))
        total_ops = len(table)
    except ValueError as exc:
        collision_error = str(exc)

    payload: dict[str, Any] = {
        "schema": "render.v029_cli.pack_ops.v1",
        "selection": selected,
        "core": {
            "row_count": len(ops.CORE.rows),
            "offered_count": len(ops.OFFERED_OPS),
        },
        "table_ok": collision_error is None,
        "total_ops": total_ops,
        "collision_error": collision_error,
        "packs": {},
    }
    if selected in ("all", "audio"):
        payload["packs"]["audio"] = audio_probe
    if selected in ("all", "engineering"):
        payload["packs"]["engineering"] = eng_probe
    _emit(payload)
    return 0 if collision_error is None else 1


def _cmd_catalog_audit(args: argparse.Namespace) -> int:
    results: dict[str, Any] = {}
    total_faults = 0
    if args.kind in ("all", "engineering"):
        audit = v029_engineering_catalog.audit_catalog()
        total_faults += len(audit.get("faults") or ())
        results["engineering"] = {
            "audit": audit,
            "domains": v029_engineering_catalog.domain_summary(),
            "plan": v029_engineering_catalog.plan_layer_install(domain=args.domain, arch=args.arch),
        }
    if args.kind in ("all", "audio"):
        audit = v029_audio_music_catalog.audit_catalog()
        total_faults += len(audit.get("faults") or ())
        results["audio"] = {
            "audit": audit,
            "domains": v029_audio_music_catalog.domain_summary(),
            "plan": v029_audio_music_catalog.plan_layer_install(domain=args.domain, arch=args.arch),
        }
    _emit(
        {
            "schema": "render.v029_cli.catalog_audit.v1",
            "kind": args.kind,
            "domain": args.domain,
            "arch": args.arch,
            "total_faults": total_faults,
            "ok": total_faults == 0,
            "catalogs": results,
        }
    )
    return 0 if total_faults == 0 else 1


def _cmd_mjx_audit(args: argparse.Namespace) -> int:
    try:
        report = mjx_audit.audit_mjcf_file(
            args.xml,
            max_explicit_pairs=args.max_explicit_pairs,
            max_hull_vertices=args.max_hull_vertices,
        )
    except (OSError, ET.ParseError) as exc:
        _emit(
            {
                "schema": mjx_audit.SCHEMA,
                "compatible": False,
                "status": "incompatible",
                "error": str(exc),
            }
        )
        return 2
    _emit(report)
    return 0 if report["compatible"] else 1


def _cmd_skill_audit(args: argparse.Namespace) -> int:
    grid_path = args.grid_path
    if args.grid_only:
        if not grid_path.is_file():
            _emit(
                {
                    "schema": "render.v029_cli.skill_audit.v1",
                    "mode": "grid_only",
                    "ok": False,
                    "errors": [f"missing grid file: {grid_path}"],
                }
            )
            return 2
        saved_text = grid_path.read_text(encoding="utf-8")
        grid = json.loads(saved_text)
        errors = skill_dedup_audit.validate_grid(
            grid, min_canonical=args.min_canonical, raw_json=saved_text
        )
        _emit(
            {
                "schema": "render.v029_cli.skill_audit.v1",
                "mode": "grid_only",
                "ok": not errors,
                "stale": None,
                "summary": grid.get("summary"),
                "similarity_stats": {
                    k: v for k, v in (grid.get("similarity_stats") or {}).items() if k != "top_20_pairs"
                },
                "errors": errors,
            }
        )
        return 0 if not errors else 1

    grid = skill_dedup_audit.build_grid(
        public_dir=args.public_dir,
        ops_path=args.ops_path,
    )
    rendered = skill_dedup_audit.serialize_grid(grid)
    stale: bool | None = None
    raw_for_check = rendered
    if grid_path.is_file():
        saved_text = grid_path.read_text(encoding="utf-8")
        stale = saved_text != rendered
        raw_for_check = saved_text
    errors = skill_dedup_audit.validate_grid(
        grid, min_canonical=args.min_canonical, raw_json=raw_for_check
    )
    if stale:
        errors.append("STALE_GRID")
    _emit(
        {
            "schema": "render.v029_cli.skill_audit.v1",
            "mode": "live_scan",
            "ok": not errors,
            "stale": stale,
            "summary": grid["summary"],
            "similarity_stats": {
                k: v for k, v in grid["similarity_stats"].items() if k != "top_20_pairs"
            },
            "errors": errors,
        }
    )
    return 0 if not errors else 1


def _cmd_fleet_advise(args: argparse.Namespace) -> int:
    try:
        doc = _load_json_file(Path(args.input))
    except (OSError, json.JSONDecodeError) as exc:
        _emit(
            {
                "schema": "render.v029_cli.fleet_advise.v1",
                "ok": False,
                "error": str(exc),
            }
        )
        return 2
    if not isinstance(doc, Mapping):
        _emit(
            {
                "schema": "render.v029_cli.fleet_advise.v1",
                "ok": False,
                "error": "input JSON must be an object",
            }
        )
        return 2

    output: dict[str, Any] = {
        "schema": "render.v029_cli.fleet_advise.v1",
        "ok": True,
        "advisory_only": True,
        "mutates_fleet": False,
        "enabled_by_env": fleet_optimizer.fleet_optimizer_enabled(os.environ),
        "catalog": {k: v.to_dict() for k, v in fleet_optimizer.default_catalog().items()},
    }

    records = doc.get("workload_records")
    if records is None:
        records = doc.get("records")
    if isinstance(records, list):
        output["right_size"] = fleet_optimizer.right_size_workload(
            records,
            mem_headroom=float(doc.get("mem_headroom", fleet_optimizer.DEFAULT_MEM_HEADROOM)),
            prefer_spot=bool(doc.get("prefer_spot", False)),
            include_home_gpu=bool(doc.get("include_home_gpu", False)),
        )

    rates = doc.get("hourly_arrival_rates")
    if isinstance(rates, list):
        output["warm_pool"] = fleet_optimizer.plan_warm_pool(
            rates,
            doc.get("boot_s", 94.0),
            sku=str(doc.get("sku", fleet_optimizer.SKU_AZURE_MEDIUM)),
            target_p95_wait_s=float(doc.get("target_p95_wait_s", fleet_optimizer.DEFAULT_TARGET_P95_WAIT_S)),
            idle_cost_weight=float(doc.get("idle_cost_weight", fleet_optimizer.DEFAULT_IDLE_COST_WEIGHT)),
            wait_penalty_usd_per_s=float(
                doc.get("wait_penalty_usd_per_s", fleet_optimizer.DEFAULT_WAIT_PENALTY_USD_PER_S)
            ),
        )

    machines = doc.get("machine_rows")
    if machines is None:
        machines = doc.get("machines")
    if isinstance(machines, list):
        output["idle_burn"] = fleet_optimizer.detect_idle_burn(machines)

    _emit(output)
    return 0


def _cmd_coldstart_plan(args: argparse.Namespace) -> int:
    manifest_path = Path(args.manifest)
    weights_dir = Path(args.weights_dir) if args.weights_dir is not None else DEFAULT_WEIGHTS_DIR
    resolved_weights = weights_dir if weights_dir.is_dir() else None
    frequencies: Mapping[str, float] | None = None
    try:
        if args.frequencies is not None:
            raw_freq = _load_json_file(Path(args.frequencies))
            if not isinstance(raw_freq, Mapping):
                raise ValueError("frequencies JSON must be an object mapping op names to floats")
            frequencies = {str(k): float(v) for k, v in raw_freq.items()}
        planner = coldstart_optimizer.ColdStartPlanner.from_paths(
            manifest_path,
            weights_dir=resolved_weights,
        )
        plan = planner.plan(op_frequencies=frequencies)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        _emit(
            {
                "schema": "render.v029_cli.coldstart_plan.v1",
                "ok": False,
                "error": str(exc),
            }
        )
        return 2
    _emit(
        {
            "schema": "render.v029_cli.coldstart_plan.v1",
            "ok": True,
            "advisory_only": True,
            "enabled_by_env": str(os.environ.get(coldstart_optimizer.COLDSTART_ENV_VAR, "")).strip().lower()
            in {"1", "true", "yes", "on"},
            "manifest": str(manifest_path),
            "weights_dir": str(resolved_weights) if resolved_weights is not None else None,
            "plan": plan,
        }
    )
    return 0


def _run_audio_engine_cli(
    schema: str,
    script_name: str,
    mode: str,
    spec_path: Path,
    out_dir: Path,
    python_bin: str,
) -> int:
    script = RENDER_DIR / "worker" / script_name
    if not script.is_file():
        _emit(
            {
                "schema": schema,
                "ok": False,
                "mode": mode,
                "error": f"missing worker/{script_name}",
            }
        )
        return 2
    if not spec_path.is_file():
        _emit(
            {
                "schema": schema,
                "ok": False,
                "mode": mode,
                "error": f"spec file not found: {spec_path}",
            }
        )
        return 2
    out_dir.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(
        [python_bin, "-I", str(script), mode, str(spec_path), str(out_dir)],
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )
    report_path = out_dir / "report.json"
    report: Any = None
    if report_path.is_file():
        try:
            report = json.loads(report_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            report = None
    payload: dict[str, Any] = {
        "schema": schema,
        "ok": proc.returncode == 0,
        "mode": mode,
        "spec": str(spec_path),
        "out_dir": str(out_dir),
        "exit_code": proc.returncode,
        "report": report,
    }
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()
        payload["error"] = detail[:800] if detail else f"exit code {proc.returncode}"
    _emit(payload)
    return 0 if proc.returncode == 0 else proc.returncode


def _cmd_score(args: argparse.Namespace) -> int:
    return _run_audio_engine_cli(
        "render.v029_cli.score.v1",
        "score_orchestration.py",
        args.mode,
        Path(args.spec),
        Path(args.out_dir),
        args.python_bin,
    )


def _cmd_resample_fx(args: argparse.Namespace) -> int:
    return _run_audio_engine_cli(
        "render.v029_cli.resample_fx.v1",
        "audio_resample_fx.py",
        args.mode,
        Path(args.spec),
        Path(args.out_dir),
        args.python_bin,
    )


def _cmd_visual_reactive(args: argparse.Namespace) -> int:
    return _run_audio_engine_cli(
        "render.v029_cli.visual_reactive.v1",
        "audio_visual_reactive.py",
        args.mode,
        Path(args.spec),
        Path(args.out_dir),
        args.python_bin,
    )


def _cmd_story_env(args: argparse.Namespace) -> int:
    return _run_audio_engine_cli(
        "render.v029_cli.story_env.v1",
        "audio_story_env.py",
        args.mode,
        Path(args.spec),
        Path(args.out_dir),
        args.python_bin,
    )


def _cmd_ki_ablation(args: argparse.Namespace) -> int:
    script = RENDER_DIR / "ci" / "ki_agent_ablation.py"
    if not script.is_file():
        _emit(
            {
                "schema": "render.v029_cli.ki_ablation.v1",
                "ok": False,
                "status": "not_in_layout",
                "error": "ci/ki_agent_ablation.py is absent in this layout",
            }
        )
        return 2

    def _invoke(json_out: Path) -> int:
        cmd = [args.python_bin, str(script), "--json", str(json_out)]
        if args.tasks is not None:
            cmd.extend(["--tasks", str(args.tasks)])
        if args.hosted_index_dir is not None:
            cmd.extend(["--hosted-index-dir", str(args.hosted_index_dir)])
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300,
            check=False,
        )
        report: Any = None
        if json_out.is_file():
            try:
                report = json.loads(json_out.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                report = None
        gates = report.get("gates") if isinstance(report, Mapping) else None
        payload: dict[str, Any] = {
            "schema": "render.v029_cli.ki_ablation.v1",
            "ok": proc.returncode == 0,
            "status": "checked",
            "exit_code": proc.returncode,
            "gates": gates,
            "json_out": str(args.json) if args.json is not None else None,
        }
        if args.summary_only is False and isinstance(report, Mapping):
            payload["summary"] = report.get("summary")
        if proc.returncode != 0:
            detail = (proc.stderr or proc.stdout or "").strip()
            payload["error"] = detail[:800] if detail else f"exit code {proc.returncode}"
        _emit(payload)
        return 0 if proc.returncode == 0 else proc.returncode

    if args.json is not None:
        return _invoke(Path(args.json))
    with tempfile.TemporaryDirectory(prefix="v029-ki-ablation-") as tmp_dir:
        return _invoke(Path(tmp_dir) / "ablation.json")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m render.cli_v029",
        description="Offline JSON diagnostic CLI for Render Box v0.2.9 modules.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_status = sub.add_parser("status", help="Show v0.2.9 opt-in flag states and pack availability.")
    p_status.add_argument("--defaults-only", action="store_true", help="Ignore process env and show default states.")
    p_status.set_defaults(handler=_cmd_status)

    p_packs = sub.add_parser("pack-ops", help="Inspect core and optional v0.2.9 op packs and check collisions.")
    p_packs.add_argument("--pack", choices=("all", "core", "audio", "engineering"), default="all")
    p_packs.set_defaults(handler=_cmd_pack_ops)

    p_cat = sub.add_parser("catalog-audit", help="Audit commercial licenses and install plans for v0.2.9 catalogs.")
    p_cat.add_argument("--kind", choices=("all", "engineering", "audio"), default="all")
    p_cat.add_argument("--domain", default="all")
    p_cat.add_argument("--arch", choices=("amd64", "arm64"), default="amd64")
    p_cat.set_defaults(handler=_cmd_catalog_audit)

    p_mjx = sub.add_parser("mjx-audit", help="Audit an MJCF XML model for MJX compatibility.")
    p_mjx.add_argument("xml", help="Path to MJCF XML file.")
    p_mjx.add_argument("--max-explicit-pairs", type=int, default=mjx_audit.DEFAULT_MAX_EXPLICIT_PAIRS)
    p_mjx.add_argument("--max-hull-vertices", type=int, default=mjx_audit.DEFAULT_MAX_HULL_VERTICES)
    p_mjx.set_defaults(handler=_cmd_mjx_audit)

    p_skill = sub.add_parser("skill-audit", help="Validate skill deduplication, grid freshness, and privacy checks.")
    p_skill.add_argument("--grid-only", action="store_true", help="Validate saved grid JSON without rescanning trees.")
    p_skill.add_argument("--public-dir", type=Path, default=skill_dedup_audit.DEFAULT_PUBLIC_DIR)
    p_skill.add_argument("--ops-path", type=Path, default=skill_dedup_audit.DEFAULT_OPS_PATH)
    p_skill.add_argument("--grid-path", type=Path, default=skill_dedup_audit.DEFAULT_GRID_PATH)
    p_skill.add_argument("--min-canonical", type=int, default=skill_dedup_audit.MIN_CANONICAL_UNIQUE_SKILLS)
    p_skill.set_defaults(handler=_cmd_skill_audit)

    p_fleet = sub.add_parser("fleet-advise", help="Compute offline advisory fleet right-sizing/pool/idle JSON.")
    p_fleet.add_argument("input", help="Path to input JSON file.")
    p_fleet.set_defaults(handler=_cmd_fleet_advise)

    p_cold = sub.add_parser("coldstart-plan", help="Compute offline cold-start layer placement plan JSON.")
    p_cold.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST_PATH)
    p_cold.add_argument("--weights-dir", type=Path, default=None)
    p_cold.add_argument("--frequencies", type=Path, default=None)
    p_cold.set_defaults(handler=_cmd_coldstart_plan)

    for cmd_name, help_text, modes, default_mode, handler in (
        (
            "score",
            "Run offline symbolic scoring, orchestration, and MIDI FX engine.",
            ("compose", "symphony", "midi_fx"),
            "compose",
            _cmd_score,
        ),
        (
            "resample-fx",
            "Run offline resampling, SFZ building, and creative FX engine.",
            ("resample", "fx_chain"),
            "fx_chain",
            _cmd_resample_fx,
        ),
        (
            "visual-reactive",
            "Run offline reactive curve extractor and headless PNG/SVG visualizer.",
            ("reactive_curves", "visualize"),
            "reactive_curves",
            _cmd_visual_reactive,
        ),
        (
            "story-env",
            "Run offline meme FX, radio drama mixer, and soundscape engine.",
            ("meme_fx", "story_mix", "soundscape"),
            "soundscape",
            _cmd_story_env,
        ),
    ):
        p_eng = sub.add_parser(cmd_name, help=help_text)
        p_eng.add_argument("spec", help="Path to input spec JSON file.")
        p_eng.add_argument("out_dir", help="Output directory for generated artifacts.")
        p_eng.add_argument("--mode", choices=modes, default=default_mode)
        p_eng.add_argument("--python", dest="python_bin", default=sys.executable)
        p_eng.set_defaults(handler=handler)

    p_ki = sub.add_parser("ki-ablation", help="Run offline Knowledge Index agent ablation benchmark when present.")
    p_ki.add_argument("--tasks", type=Path, default=None)
    p_ki.add_argument("--hosted-index-dir", type=Path, default=None)
    p_ki.add_argument("--json", type=Path, default=None)
    p_ki.add_argument("--summary-only", action="store_true", default=False)
    p_ki.add_argument("--python", dest="python_bin", default=sys.executable)
    p_ki.set_defaults(handler=_cmd_ki_ablation)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.handler(args))


if __name__ == "__main__":
    raise SystemExit(main())
