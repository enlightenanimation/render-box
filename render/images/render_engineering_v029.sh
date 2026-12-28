#!/usr/bin/env bash
# Opt-in modular v0.2.9 engineering bake layer (commercial-permissive open licenses only).
# Never invoked automatically by render_cpu.sh; reads v029_engineering_packages.json as its
# single source of truth via v029_engineering_catalog.py.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CATALOG_PY="${SCRIPT_DIR}/v029_engineering_catalog.py"
CATALOG_JSON="${SCRIPT_DIR}/v029_engineering_packages.json"

DOMAIN="all"
ARCH=""
DRY_RUN=0
AUDIT_ONLY=0
PYTHON_BIN="${PYTHON_BIN:-python3}"

usage() {
  cat <<'EOF'
Usage: render_engineering_v029.sh [options]

Opt-in modular bake layer for v0.2.9 robotics, FEM, thermophysics/fluids,
electronics/circuits, and aerospace MDAO/symbolic engineering packages.

Options:
  --domain <name|all>   Domain to plan or install (default: all)
                        Valid: robotics_control, fem_multiphysics,
                               thermophysics_fluids, electronics_circuits,
                               aerospace_mdao_metrology, all
  --arch <amd64|arm64>  Target architecture (default: detected from uname -m)
  --dry-run             Print pinned install plan only; zero network or disk writes
  --audit-only          Verify commercial license and deduplication audit only
  -h, --help            Show this help message and exit
EOF
}

detect_arch() {
  local machine
  machine="$(uname -m)"
  case "$machine" in
    x86_64|amd64) printf 'amd64\n' ;;
    aarch64|arm64) printf 'arm64\n' ;;
    *)
      echo "render_engineering_v029: unsupported host architecture: ${machine}" >&2
      exit 2
      ;;
  esac
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --domain)
      [ "$#" -ge 2 ] || { echo "render_engineering_v029: --domain requires a value" >&2; exit 2; }
      DOMAIN="$2"
      shift 2
      ;;
    --domain=*)
      DOMAIN="${1#--domain=}"
      shift
      ;;
    --arch)
      [ "$#" -ge 2 ] || { echo "render_engineering_v029: --arch requires a value" >&2; exit 2; }
      ARCH="$2"
      shift 2
      ;;
    --arch=*)
      ARCH="${1#--arch=}"
      shift
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --audit-only)
      AUDIT_ONLY=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "render_engineering_v029: unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [ -z "$ARCH" ]; then
  ARCH="$(detect_arch)"
fi

case "$ARCH" in
  amd64|arm64) ;;
  *)
    echo "render_engineering_v029: invalid --arch '${ARCH}' (expected amd64 or arm64)" >&2
    exit 2
    ;;
esac

[ -f "$CATALOG_PY" ] || { echo "render_engineering_v029: missing ${CATALOG_PY}" >&2; exit 1; }
[ -f "$CATALOG_JSON" ] || { echo "render_engineering_v029: missing ${CATALOG_JSON}" >&2; exit 1; }

# Always verify commercial license and deduplication policy before planning or installing.
"$PYTHON_BIN" -I "$CATALOG_PY" --catalog "$CATALOG_JSON" --audit >/dev/null || {
  echo "render_engineering_v029: catalog license/integrity audit failed" >&2
  "$PYTHON_BIN" -I "$CATALOG_PY" --catalog "$CATALOG_JSON" --audit >&2 || true
  exit 1
}

if [ "$AUDIT_ONLY" -eq 1 ]; then
  "$PYTHON_BIN" -I "$CATALOG_PY" --catalog "$CATALOG_JSON" --audit
  exit 0
fi

PLAN_JSON="$("$PYTHON_BIN" -I "$CATALOG_PY" --catalog "$CATALOG_JSON" --plan --domain "$DOMAIN" --arch "$ARCH" --format json)"

if [ "$DRY_RUN" -eq 1 ]; then
  printf '%s\n' "$PLAN_JSON"
  exit 0
fi

# Live opt-in installation (never reached under --dry-run).
command -v uv >/dev/null 2>&1 || { echo "render_engineering_v029: uv is required for live install" >&2; exit 1; }
command -v apt-get >/dev/null 2>&1 || { echo "render_engineering_v029: apt-get is required for live install" >&2; exit 1; }

echo "== v0.2.9 engineering layer install: domain=${DOMAIN} arch=${ARCH}"

# Execute apt installs derived from the catalog plan.
APT_PKGS="$("$PYTHON_BIN" -I -c '
import json, sys
plan = json.load(sys.stdin)
names = list(dict.fromkeys(plan["apt_build_deps"] + [p.split("=", 1)[0] for p in plan["apt_packages"]]))
print(" ".join(names))
' <<<"$PLAN_JSON")"

if [ -n "$APT_PKGS" ]; then
  echo "== installing apt packages: ${APT_PKGS}"
  apt-get update -y
  # shellcheck disable=SC2086
  apt-get install -y --no-install-recommends $APT_PKGS
fi

# Install each isolated venv group from the single JSON plan (never /opt/tools/gfx).
"$PYTHON_BIN" -I -c '
import json, os, subprocess, sys
plan = json.load(sys.stdin)
banned = {"sectionproperties", "cytriangle", "triangle", "pyspice", "slycot", "mosek"}
for venv, items in plan["venv_groups"].items():
    if venv.rstrip("/") == "/opt/tools/gfx":
        raise SystemExit("refusing to modify /opt/tools/gfx from v0.2.9 layer")
    specs = []
    cutoff = max(item["pin_cutoff"] for item in items)
    for item in items:
        name = item["name"]
        if name.lower() in banned:
            raise SystemExit(f"refusing banned package {name}")
        specs.append(item["spec"])
    print(f"== creating venv {venv} ({len(specs)} packages, cutoff={cutoff})")
    subprocess.run(["uv", "venv", venv], check=True)
    env = dict(os.environ)
    env["UV_EXCLUDE_NEWER"] = cutoff
    subprocess.run(["uv", "pip", "install", "--python", f"{venv}/bin/python", *specs], env=env, check=True)
' <<<"$PLAN_JSON"

# Post-install guard: ensure pybullet never leaks into /opt/tools/gfx if present.
if [ -x /opt/tools/gfx/bin/python ]; then
  bad="$(uv pip freeze --python /opt/tools/gfx/bin/python | grep -Ei '^(pybullet|sectionproperties|cytriangle|pyspice)==' || true)"
  if [ -n "$bad" ]; then
    echo "render_engineering_v029: forbidden package detected in /opt/tools/gfx: ${bad}" >&2
    exit 1
  fi
fi

# Execute smoke checks for every installed package in this domain/arch plan.
"$PYTHON_BIN" -I -c '
import json, subprocess, sys
plan = json.load(sys.stdin)
for check in plan["smoke_checks"]:
    name = check["name"]
    if check["kind"] == "cli":
        subprocess.run(check["cmd"], shell=True, check=True)
    else:
        venv = check["venv"]
        subprocess.run([f"{venv}/bin/python", "-I", "-c", check["cmd"]], check=True)
    print(f"smoke ok: {name}")
' <<<"$PLAN_JSON"

echo "== v0.2.9 engineering layer complete: domain=${DOMAIN} arch=${ARCH}"
