#!/usr/bin/env bash
# Opt-in combined v0.2.9 modular bake layer wrapper (commercial-permissive open licenses only).
# Orchestrates render_engineering_v029.sh and render_audio_music_v029.sh without touching
# render_cpu.sh or any protected core image venv. Zero network calls on --dry-run / --audit-only.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENG_SCRIPT="${SCRIPT_DIR}/render_engineering_v029.sh"
AUD_SCRIPT="${SCRIPT_DIR}/render_audio_music_v029.sh"

ENG_DOMAIN="all"
AUD_DOMAIN="all"
ARCH=""
DRY_RUN=0
AUDIT_ONLY=0
PYTHON_BIN="${PYTHON_BIN:-python3}"

usage() {
  cat <<'EOF'
Usage: render_v029_all_layers.sh [options]

Opt-in combined wrapper for the v0.2.9 engineering and audio/music bake layers.
Both layers install into isolated /opt/tools/{eng,audio}-v029-* venvs and never
modify protected core venvs (/opt/tools/gfx, /opt/tools/ml, /opt/tools/venv,
/opt/tools/sci).

Options:
  --arch <amd64|arm64>          Target architecture (default: detected from uname -m)
  --engineering-domain <name>   Engineering domain or 'all' (default: all)
  --audio-domain <name>         Audio/music domain or 'all' (default: all)
  --dry-run                     Emit combined pinned install plan JSON; zero network/writes
  --audit-only                  Verify both catalog audits offline and emit JSON
  -h, --help                    Show this help message and exit
EOF
}

detect_arch() {
  local machine
  machine="$(uname -m)"
  case "$machine" in
    x86_64|amd64) printf 'amd64\n' ;;
    aarch64|arm64) printf 'arm64\n' ;;
    *)
      echo "render_v029_all_layers: unsupported host architecture: ${machine}" >&2
      exit 2
      ;;
  esac
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --arch)
      [ "$#" -ge 2 ] || { echo "render_v029_all_layers: --arch requires a value" >&2; exit 2; }
      ARCH="$2"
      shift 2
      ;;
    --arch=*)
      ARCH="${1#--arch=}"
      shift
      ;;
    --engineering-domain)
      [ "$#" -ge 2 ] || { echo "render_v029_all_layers: --engineering-domain requires a value" >&2; exit 2; }
      ENG_DOMAIN="$2"
      shift 2
      ;;
    --engineering-domain=*)
      ENG_DOMAIN="${1#--engineering-domain=}"
      shift
      ;;
    --audio-domain)
      [ "$#" -ge 2 ] || { echo "render_v029_all_layers: --audio-domain requires a value" >&2; exit 2; }
      AUD_DOMAIN="$2"
      shift 2
      ;;
    --audio-domain=*)
      AUD_DOMAIN="${1#--audio-domain=}"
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
      echo "render_v029_all_layers: unknown argument: $1" >&2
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
    echo "render_v029_all_layers: invalid --arch '${ARCH}' (expected amd64 or arm64)" >&2
    exit 2
    ;;
esac

[ -f "$ENG_SCRIPT" ] || { echo "render_v029_all_layers: missing ${ENG_SCRIPT}" >&2; exit 1; }
[ -f "$AUD_SCRIPT" ] || { echo "render_v029_all_layers: missing ${AUD_SCRIPT}" >&2; exit 1; }

# Always verify both catalog audits offline first.
ENG_AUDIT_JSON="$(PYTHON_BIN="$PYTHON_BIN" /bin/bash "$ENG_SCRIPT" --arch "$ARCH" --audit-only)"
AUD_AUDIT_JSON="$(PYTHON_BIN="$PYTHON_BIN" /bin/bash "$AUD_SCRIPT" --arch "$ARCH" --audit-only)"

if [ "$AUDIT_ONLY" -eq 1 ]; then
  "$PYTHON_BIN" -I -c '
import json, sys
arch = sys.argv[1]
eng = json.loads(sys.argv[2])
aud = json.loads(sys.argv[3])
ok = bool(eng.get("ok")) and bool(aud.get("ok")) and not eng.get("faults") and not aud.get("faults")
out = {
    "schema": "v029-all-layers-audit.v1",
    "mode": "audit_only",
    "arch": arch,
    "network_calls": False,
    "ok": ok,
    "total_package_count": int(eng.get("package_count", 0)) + int(aud.get("package_count", 0)),
    "layers": {
        "engineering": eng,
        "audio_music": aud,
    },
}
print(json.dumps(out, indent=2))
raise SystemExit(0 if ok else 1)
' "$ARCH" "$ENG_AUDIT_JSON" "$AUD_AUDIT_JSON"
  exit 0
fi

# Build both pinned offline install plans and check venv disjointness before any install.
ENG_PLAN_JSON="$(PYTHON_BIN="$PYTHON_BIN" /bin/bash "$ENG_SCRIPT" --domain "$ENG_DOMAIN" --arch "$ARCH" --dry-run)"
AUD_PLAN_JSON="$(PYTHON_BIN="$PYTHON_BIN" /bin/bash "$AUD_SCRIPT" --domain "$AUD_DOMAIN" --arch "$ARCH" --dry-run)"

COMBINED_PLAN_JSON="$("$PYTHON_BIN" -I -c '
import json, sys
arch = sys.argv[1]
eng_domain = sys.argv[2]
aud_domain = sys.argv[3]
eng = json.loads(sys.argv[4])
aud = json.loads(sys.argv[5])
protected = {"/opt/tools/gfx", "/opt/tools/ml", "/opt/tools/venv", "/opt/tools/sci"}
eng_venvs = {k.rstrip("/") for k in eng.get("venv_groups", {})}
aud_venvs = {k.rstrip("/") for k in aud.get("venv_groups", {})}
conflicts = sorted(eng_venvs & aud_venvs)
protected_hits = sorted((eng_venvs | aud_venvs) & protected)
apt_build_deps = sorted(set(eng.get("apt_build_deps", [])) | set(aud.get("apt_build_deps", [])))
apt_packages = sorted(set(eng.get("apt_packages", [])) | set(aud.get("apt_packages", [])))
skipped = list(eng.get("skipped", [])) + list(aud.get("skipped", []))
ok = not conflicts and not protected_hits
out = {
    "schema": "v029-all-layers-plan.v1",
    "mode": "dry_run",
    "arch": arch,
    "network_calls": False,
    "ok": ok,
    "engineering_domain": eng_domain,
    "audio_domain": aud_domain,
    "apt_build_deps": apt_build_deps,
    "apt_packages": apt_packages,
    "venv_count": len(eng_venvs) + len(aud_venvs),
    "venv_conflicts": conflicts,
    "protected_venv_hits": protected_hits,
    "total_disk_mb": int(eng.get("total_disk_mb", 0)) + int(aud.get("total_disk_mb", 0)),
    "peak_ram_mb": max(int(eng.get("peak_ram_mb", 0)), int(aud.get("peak_ram_mb", 0))),
    "smoke_check_count": len(eng.get("smoke_checks", [])) + len(aud.get("smoke_checks", [])),
    "skipped": skipped,
    "layers": {
        "engineering": eng,
        "audio_music": aud,
    },
}
print(json.dumps(out, indent=2))
if not ok:
    raise SystemExit(1)
' "$ARCH" "$ENG_DOMAIN" "$AUD_DOMAIN" "$ENG_PLAN_JSON" "$AUD_PLAN_JSON")"

if [ "$DRY_RUN" -eq 1 ]; then
  printf '%s\n' "$COMBINED_PLAN_JSON"
  exit 0
fi

# Live opt-in sequential installation (never reached under --dry-run or --audit-only).
echo "== v0.2.9 combined layers install: arch=${ARCH} eng=${ENG_DOMAIN} audio=${AUD_DOMAIN}"
PYTHON_BIN="$PYTHON_BIN" /bin/bash "$ENG_SCRIPT" --domain "$ENG_DOMAIN" --arch "$ARCH"
PYTHON_BIN="$PYTHON_BIN" /bin/bash "$AUD_SCRIPT" --domain "$AUD_DOMAIN" --arch "$ARCH"
echo "== v0.2.9 combined layers complete: arch=${ARCH} eng=${ENG_DOMAIN} audio=${AUD_DOMAIN}"
