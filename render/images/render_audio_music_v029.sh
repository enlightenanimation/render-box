#!/usr/bin/env bash
# Opt-in modular v0.2.9 audio/music bake layer (commercial-safe open licenses only).
# Never invoked automatically by render_cpu.sh; reads v029_audio_music_packages.json as its
# single source of truth via v029_audio_music_catalog.py.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CATALOG_PY="${SCRIPT_DIR}/v029_audio_music_catalog.py"
CATALOG_JSON="${SCRIPT_DIR}/v029_audio_music_packages.json"

DOMAIN="all"
ARCH=""
DRY_RUN=0
AUDIT_ONLY=0
PYTHON_BIN="${PYTHON_BIN:-python3}"

usage() {
  cat <<'EOF'
Usage: render_audio_music_v029.sh [options]

Opt-in modular bake layer for v0.2.9 electronic music production, DJ mixing &
analysis, sound mixing/mastering, scoring/symphony/MIDI, resampling & FX,
audio-reactive VJ/lighting, DJ interop/meme audio, and spatial acoustics &
environmental audio packages (commercial-safe open licenses only).

Options:
  --domain <name|all>   Domain to plan or install (default: all)
                        Valid: electronic_music_production,
                               dj_mixing_and_analysis,
                               sound_mixing_and_mastering,
                               scoring_symphony_and_midi,
                               resampling_and_fx,
                               vj_reactive_and_lighting,
                               dj_interop_and_meme_audio,
                               spatial_acoustics_and_environment, all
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
      echo "render_audio_music_v029: unsupported host architecture: ${machine}" >&2
      exit 2
      ;;
  esac
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --domain)
      [ "$#" -ge 2 ] || { echo "render_audio_music_v029: --domain requires a value" >&2; exit 2; }
      DOMAIN="$2"
      shift 2
      ;;
    --domain=*)
      DOMAIN="${1#--domain=}"
      shift
      ;;
    --arch)
      [ "$#" -ge 2 ] || { echo "render_audio_music_v029: --arch requires a value" >&2; exit 2; }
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
      echo "render_audio_music_v029: unknown argument: $1" >&2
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
    echo "render_audio_music_v029: invalid --arch '${ARCH}' (expected amd64 or arm64)" >&2
    exit 2
    ;;
esac

[ -f "$CATALOG_PY" ] || { echo "render_audio_music_v029: missing ${CATALOG_PY}" >&2; exit 1; }
[ -f "$CATALOG_JSON" ] || { echo "render_audio_music_v029: missing ${CATALOG_JSON}" >&2; exit 1; }

# Always verify commercial license and deduplication policy before planning or installing.
"$PYTHON_BIN" -I "$CATALOG_PY" --catalog "$CATALOG_JSON" --audit >/dev/null || {
  echo "render_audio_music_v029: catalog license/integrity audit failed" >&2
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
command -v uv >/dev/null 2>&1 || { echo "render_audio_music_v029: uv is required for live install" >&2; exit 1; }
command -v apt-get >/dev/null 2>&1 || { echo "render_audio_music_v029: apt-get is required for live install" >&2; exit 1; }

echo "== v0.2.9 audio/music layer install: domain=${DOMAIN} arch=${ARCH}"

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

# Install each isolated venv group from the single JSON plan (never touch core or engineering venvs).
"$PYTHON_BIN" -I -c '
import json, os, subprocess, sys
sys.path.insert(0, sys.argv[1])
from v029_audio_music_catalog import BANNED_PACKAGES, PROTECTED_VENVS, _norm_pkg
plan = json.load(sys.stdin)
banned = {_norm_pkg(name) for name in BANNED_PACKAGES}
venv_pins = plan.get("venv_pins") or {}
for venv, items in plan["venv_groups"].items():
    if venv.rstrip("/") in PROTECTED_VENVS or venv.startswith("/opt/tools/eng-"):
        raise SystemExit(f"refusing to modify protected/engineering venv {venv} from v0.2.9 audio layer")
    specs = []
    cutoff = max(item["pin_cutoff"] for item in items)
    for item in items:
        name = item["name"]
        if _norm_pkg(name) in banned:
            raise SystemExit(f"refusing banned package {name}")
        specs.append(item["spec"])
    pins = list(venv_pins.get(venv) or [])
    print(f"== creating venv {venv} ({len(specs)} packages, {len(pins)} pins, cutoff={cutoff})")
    subprocess.run(["uv", "venv", venv], check=True)
    env = dict(os.environ)
    env["UV_EXCLUDE_NEWER"] = cutoff
    subprocess.run(["uv", "pip", "install", "--python", f"{venv}/bin/python", *specs, *pins], env=env, check=True)
' "$SCRIPT_DIR" <<<"$PLAN_JSON"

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

echo "== v0.2.9 audio/music layer complete: domain=${DOMAIN} arch=${ARCH}"
