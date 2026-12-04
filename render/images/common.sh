#!/usr/bin/env bash
# The steps agent.sh and render_cpu.sh share. Sourced, never run: `. /root/common.sh`, as root in a builder
# sandbox with open egress (bake.py uploads this file beside the recipe). gpu_tools.sh stands alone.
#
# Each recipe records what it installed with render_record_binary, render_record_weight and render_record_pip,
# then ends with render_write_image_json, which writes /opt/render/IMAGE.json. bake.py reads that file back and
# checks it against MANIFEST.json; every render worker returns it inside its result. One report per image.
#
# recipe_sha256 is the sha256 of this file followed by the recipe, so a change to either is a new recipe.
#
# Reproducible: everything a recipe fetches resolves as it stood at one instant, so the same recipe and the same uploads
# (bake.py's inputs_sha256) bake the same tree again. apt reads Ubuntu's own archive (RENDER_APT_MIRROR; a
# failed pass asks the other mirror, render_apt_swap_mirror, so IMAGE.json's apt_mirror is the one last used), uv resolves PyPI with --exclude-newer and npm with --before, CPython is one patch release, and every other download is pinned by
# version and checked by sha256 or size in the recipe. Moving a pin below is a new recipe. apt is the exception: the
# mirror serves the archive as of the bake's day, so IMAGE.json names every installed package and version
# (pins.apt_packages_sha256 over /opt/render/apt-packages.txt) and two bakes can be compared package by package.
# snapshot.ubuntu.com answered 503 to every archive and index on 11-12 and two render-cpu bakes lost 25 and 75 minutes
# to it; RENDER_APT_SNAPSHOT stays the instant gpu_tools.sh's node repository is built from.
RENDER_PIN_TIME=2026-11-10T23:00:00Z
RENDER_APT_SNAPSHOT=20261110T230000Z
RENDER_APT_MIRROR=http://archive.ubuntu.com/ubuntu/
# The second mirror a failed apt pass asks (amd64 only). Azure's was second because it gave large archives at 0.1 MB/s on 11-20;
# on 11-29 archive.ubuntu.com stalled on the same few archives for 53 minutes, so a pass that failed there tries this one.
# Packages are signed, so a mirror is only transport.
RENDER_APT_MIRROR_ALT=http://azure.archive.ubuntu.com/ubuntu/
# arm64 packages are not on archive.ubuntu.com: Ubuntu keeps them on its ports archive, which has no dated pin here (apt takes its
# current index; IMAGE.json names every installed package and version, as for amd64).
RENDER_APT_MIRROR_ARM64=http://ports.ubuntu.com/ubuntu-ports/
RENDER_PYTHON=3.12.12

RENDER_APT_SOURCES="/etc/apt/sources.list.d/*.sources /etc/apt/sources.list"

render_fail() { echo "FAIL: $*" >&2; exit 1; }

# render_apt_swap_mirror: point every apt source at the other mirror and refresh the index; false when there is no other
# (arm64). The two trade places, so a third failed pass asks the first again, and IMAGE.json names the mirror last used.
render_apt_swap_mirror() {
  [ -n "$RENDER_APT_MIRROR_ALT" ] || return 1
  sed -i "s#$RENDER_APT_MIRROR#$RENDER_APT_MIRROR_ALT#g" $RENDER_APT_SOURCES 2>/dev/null || true
  local was="$RENDER_APT_MIRROR"
  RENDER_APT_MIRROR="$RENDER_APT_MIRROR_ALT" RENDER_APT_MIRROR_ALT="$was"
  echo "apt now reads $RENDER_APT_MIRROR" >&2
  timeout -k 10 420 apt-get update -y || echo "apt-get update on $RENDER_APT_MIRROR failed; the next pass retries" >&2
}

# render_begin "$0": root, the architecture, the cache folders under /tmp (the image carries no cache), the recipe's own hash.
render_begin() {
  [ "$(id -u)" = 0 ] || render_fail "must run as root"
  # One architecture name for the whole recipe: RENDER_ARCH (amd64 or arm64). The Dockerfile passes BuildKit's TARGETARCH; an empty
  # value (the classic builder, or a bake) is read from the machine. A flavour lists the architectures it builds in RENDER_ARCHES
  # (carries/*.env); a recipe with no flavour file, agent.sh, builds amd64 only. The hosted flavour is amd64 only: Chrome for
  # Testing has no linux/arm64.
  if [ -z "${RENDER_ARCH:-}" ]; then
    case "$(uname -m)" in
      x86_64) RENDER_ARCH=amd64 ;;
      aarch64) RENDER_ARCH=arm64 ;;
      *) render_fail "unsupported machine $(uname -m): the recipe builds amd64 and arm64" ;;
    esac
  fi
  case "$RENDER_ARCH" in
    amd64) RENDER_UNAME=x86_64 RENDER_NODE_ARCH=x64 ;;
    arm64) RENDER_UNAME=aarch64 RENDER_NODE_ARCH=arm64 RENDER_APT_MIRROR="$RENDER_APT_MIRROR_ARM64" RENDER_APT_MIRROR_ALT= ;;
    *) render_fail "RENDER_ARCH=$RENDER_ARCH: expected amd64 or arm64" ;;
  esac
  case " ${RENDER_ARCHES:-amd64} " in
    *" $RENDER_ARCH "*) ;;
    *) render_fail "this flavour builds for ${RENDER_ARCHES:-amd64} only, not $RENDER_ARCH (RENDER_ARCHES in its carries file)" ;;
  esac
  [ "$(uname -m)" = "$RENDER_UNAME" ] || render_fail "RENDER_ARCH=$RENDER_ARCH on a $(uname -m) machine: build each architecture natively"
  export RENDER_ARCH RENDER_UNAME RENDER_NODE_ARCH
  export DEBIAN_FRONTEND=noninteractive TZ=UTC UV_CACHE_DIR=/tmp/uv-cache npm_config_cache=/tmp/npm-cache
  export UV_EXCLUDE_NEWER="$RENDER_PIN_TIME" npm_config_before="$RENDER_PIN_TIME"
  [ -f /root/common.sh ] || render_fail "/root/common.sh missing: bake.py uploads it"
  # Every Ubuntu source the base image names (archive and security) reads the one mirror above: Ubuntu's own archive. The Azure
  # mirror gave large archives at 0.1 MB/s on 11-20 (three bakes hung) while this one gave 85 to 100 MB/s from the same box.
  sed -i -E "s#https?://([a-z]+\.)?(archive|security|ports)\.ubuntu\.com/ubuntu(-ports)?/?#$RENDER_APT_MIRROR#g" \
    $RENDER_APT_SOURCES 2>/dev/null || true
  grep -qs "$RENDER_APT_MIRROR" $RENDER_APT_SOURCES || render_fail "no apt source reads $RENDER_APT_MIRROR"
  # A mirror can still answer 5xx for a moment: apt retries each fetch, with its own backoff, before the bake fails.
  printf 'Acquire::Retries "8";\nAcquire::Retries::Delay::Maximum "60";\n' > /etc/apt/apt.conf.d/51render-retries
  RENDER_RECIPE_SHA256="$(cat /root/common.sh "$1" | sha256sum | cut -d' ' -f1)"
  mkdir -p /opt/render
  : > /opt/render/binaries.jsonl
  : > /opt/render/weights.jsonl
}

# render_record_binary NAME VERSION SPDX SOURCE FILE: sha256 is the hash of FILE, the executable or the package's own metadata.
render_record_binary() {
  local name="$1" version="$2" spdx="$3" source="$4" file="$5" sha
  [ -n "$name" ] && [ -n "$version" ] && [ -n "$spdx" ] && [ -n "$source" ] || render_fail "binary record is incomplete: $*"
  sha="$(sha256sum "$file" | cut -d' ' -f1)" || render_fail "cannot hash $file for $name"
  jq -cn --arg name "$name" --arg version "$version" --arg sha256 "$sha" --arg spdx "$spdx" --arg source "$source" \
    '{name: $name, version: $version, sha256: $sha256, spdx: $spdx, source: $source}' >> /opt/render/binaries.jsonl
}

# render_record_weight NAME VERSION SPDX SOURCE FILE
render_record_weight() {
  local name="$1" version="$2" spdx="$3" source="$4" file="$5" sha size
  [ -n "$name" ] && [ -n "$version" ] && [ -n "$spdx" ] && [ -n "$source" ] || render_fail "weight record is incomplete: $*"
  sha="$(sha256sum "$file" | cut -d' ' -f1)" || render_fail "cannot hash $file for $name"
  size="$(stat -c %s "$file")"
  jq -cn --arg name "$name" --arg version "$version" --arg sha256 "$sha" --arg spdx "$spdx" --arg source "$source" --argjson size "$size" \
    '{name: $name, version: $version, sha256: $sha256, spdx: $spdx, source: $source, size_bytes: $size}' >> /opt/render/weights.jsonl
}

# render_record_pip VENV_PYTHON PACKAGE SPDX: the installed version and its METADATA file, from the venv itself.
render_record_pip() {
  local python="$1" package="$2" spdx="$3" version metadata
  version="$("$python" -c 'import importlib.metadata as m, sys; print(m.version(sys.argv[1]))' "$package")" || render_fail "$package is not installed in $python"
  metadata="$("$python" -c 'import importlib.metadata as m, sys; print([f for f in m.distribution(sys.argv[1]).files if f.name == "METADATA"][0].locate())' "$package")" \
    || render_fail "$package has no METADATA file"
  render_record_binary "$package" "$version" "$spdx" "pypi:${package}==${version}" "$metadata"
}

# render_ffmpeg_spdx FFMPEG: the SPDX id of the licence the binary's own `-L` text names. A binary that names none, or
# only a version this function does not know, stops the bake: the licence line is a gate, never a guess.
render_ffmpeg_spdx() {
  local text kind=GPL version
  # One line: the LGPL text wraps "GNU Lesser General Public" and "License" onto two lines.
  text="$("$1" -hide_banner -L 2>&1 | tr -s '\n\t ' '   ')" || render_fail "$1 -L failed"
  grep -q 'GNU Lesser General Public License' <<<"$text" && kind=LGPL
  grep -q 'GNU \(Lesser \)\?General Public License' <<<"$text" || render_fail "$1 -L names no GNU licence: ${text:0:160}"
  version="$(grep -Eo 'version [23](\.[0-9])?' <<<"$text" | head -n 1 | cut -d' ' -f2)"
  case "$kind-$version" in
    LGPL-2.1) echo LGPL-2.1-or-later ;;
    LGPL-3) echo LGPL-3.0-or-later ;;
    GPL-2) echo GPL-2.0-or-later ;;
    GPL-3) echo GPL-3.0-or-later ;;
    *) render_fail "$1 -L names licence $kind version '$version', which is not one this build knows" ;;
  esac
}

# render_agent_user: uid 1000, the user every worker and the harness drops to.
render_agent_user() {
  local holder
  if ! id agent >/dev/null 2>&1; then
    holder="$(getent passwd 1000 | cut -d: -f1 || true)"
    if [ -n "$holder" ]; then
      usermod -l agent -d /home/agent -m "$holder"
      groupmod -n agent "$(id -gn agent)"
    else
      useradd -u 1000 -m -d /home/agent -s /bin/bash agent
    fi
  fi
  [ "$(id -u agent)" = 1000 ] || render_fail "agent is not uid 1000"
}

# render_slot_users: slot1 to slot4, uids 2001 to 2004, no login shell: the users a machine's session slots drop to, one
# per slot, so no slot can read another's folder.
render_slot_users() {
  local n
  for n in 1 2 3 4; do
    id "slot$n" >/dev/null 2>&1 || useradd -u "200$n" -U -M -d /nonexistent -s /usr/sbin/nologin "slot$n"
    [ "$(id -u "slot$n")" = "200$n" ] || render_fail "slot$n is not uid 200$n"
  done
}

# render_node VERSION: node into /opt/tools/node, checked against nodejs.org's own SHASUMS256.txt.
render_node() {
  local version="$1" tar="node-v$1-linux-${RENDER_NODE_ARCH}.tar.xz" want
  ( cd /tmp
    curl -fsSLO "https://nodejs.org/dist/v${version}/${tar}"
    want="$(curl -fsSL "https://nodejs.org/dist/v${version}/SHASUMS256.txt" | grep " ${tar}\$" | cut -d' ' -f1)"
    [ -n "$want" ] || render_fail "SHASUMS256.txt has no line for ${tar}"
    echo "${want}  ${tar}" | sha256sum -c -
    mkdir -p /opt/tools/node
    tar -xJf "$tar" -C /opt/tools/node --strip-components=1
    rm -f "$tar" )
  export PATH=/opt/tools/node/bin:$PATH
  [ "$(node --version)" = "v${version}" ] || render_fail "wrong node"
  render_record_binary node "$version" MIT "https://nodejs.org/dist/v${version}/${tar}" /opt/tools/node/bin/node
}

# render_uv VERSION: uv at that version, CPython $RENDER_PYTHON by uv, and a plain venv at /opt/harness/venv.
render_uv() {
  export UV_INSTALL_DIR=/usr/local/bin UV_PYTHON_INSTALL_DIR=/opt/harness/python UV_UNMANAGED_INSTALL=/usr/local/bin
  curl -LsSf "https://astral.sh/uv/$1/install.sh" | sh
  [ "$(uv --version | awk '{print $2}')" = "$1" ] || render_fail "uv is $(uv --version), wanted $1"
  uv python install "$RENDER_PYTHON"
  uv venv --python "$RENDER_PYTHON" /opt/harness/venv
  [ "$(/opt/harness/venv/bin/python -c 'import platform; print(platform.python_version())')" = "$RENDER_PYTHON" ] \
    || render_fail "the venv's python is not $RENDER_PYTHON"
  render_record_binary uv "$1" "MIT OR Apache-2.0" "https://github.com/astral-sh/uv/releases/download/$1/uv-${RENDER_UNAME}-unknown-linux-gnu.tar.gz" /usr/local/bin/uv
  render_record_binary python "$(/opt/harness/venv/bin/python -c 'import platform; print(platform.python_version())')" PSF-2.0 \
    "https://github.com/astral-sh/python-build-standalone" /opt/harness/venv/bin/python
}

# render_peak_rss_mib COMMAND...: the largest resident size, in MiB, of the command or anything it started.
render_peak_rss_mib() {
  local report
  report="$(mktemp)"
  /usr/bin/time -f '%M' -o "$report" "$@" > /dev/null 2>&1 || render_fail "the peak-memory probe failed: $*"
  echo $(( ($(tail -n 1 "$report") + 1023) / 1024 ))
}

# render_cleanup: nothing a build leaves behind goes into the image.
render_cleanup() {
  apt-get clean
  rm -rf /var/lib/apt/lists/* /tmp/* /root/.cache /root/.npm /root/.local/share/uv
}

# render_write_image_json NAME ENVFILE STARTUP_RSS_MIB VERSIONS_JSON ENTRY...
# Writes /opt/render/IMAGE.json. ENVFILE is the `export NAME=value` file the image sources (/opt/tools/env.sh); each ENTRY is
# either NAME, whose value is read from ENVFILE in a clean environment, or NAME=value, taken literally. The `env` object is
# what a worker gives the op's process. STARTUP_RSS_MIB is the largest resident size of the heaviest process the recipe
# started to prove the image: bake.py checks it against the class the image runs on.
render_write_image_json() {
  local name="$1" envfile="$2" rss="$3" versions="$4" entry key value env_json='{}' disk_used_mib
  shift 4
  for entry in "$@"; do
    case "$entry" in
      *=*) key="${entry%%=*}"; value="${entry#*=}"
           env_json="$(jq -c --arg k "$key" --arg v "$value" '. + {($k): $v}' <<<"$env_json")" ;;
      *) : ;;
    esac
  done
  while IFS= read -r -d '' key && IFS= read -r -d '' value; do
    env_json="$(jq -c --arg k "$key" --arg v "$value" '. + {($k): $v}' <<<"$env_json")"
  done < <(env -i PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin bash -c \
             '. "$1"; shift; for n in "$@"; do case "$n" in *=*) ;; *) printf "%s\0%s\0" "$n" "${!n-}" ;; esac; done' _ "$envfile" "$@")
  sync
  dpkg-query -W -f='${Package}=${Version}\n' | LC_ALL=C sort > /opt/render/apt-packages.txt
  chmod 644 /opt/render/apt-packages.txt
  disk_used_mib="$(df -BM --output=used / | tail -n 1 | tr -dc '0-9')"
  jq -n --arg name "$name" --arg recipe "$RENDER_RECIPE_SHA256" --arg built_at "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
    --arg arch "$RENDER_ARCH" --arg os "$(. /etc/os-release; echo "$PRETTY_NAME")" --arg lscpu "$(lscpu | sed -n 's/^Model name: *//p')" \
    --argjson env "$env_json" --argjson versions "$versions" --argjson rss "$rss" --argjson disk "$disk_used_mib" \
    --slurpfile binaries /opt/render/binaries.jsonl --slurpfile weights /opt/render/weights.jsonl \
    --arg pin_time "$RENDER_PIN_TIME" --arg apt_mirror "$RENDER_APT_MIRROR" --arg apt_packages "$(sha256sum /opt/render/apt-packages.txt | cut -d' ' -f1)" --arg inputs "$(cat /root/inputs.sha256 2>/dev/null)" \
    '{name: $name, arch: $arch, recipe_sha256: $recipe, inputs_sha256: $inputs, built_at: $built_at, os: $os, builder_lscpu: $lscpu,
      pins: {resolved_at: $pin_time, apt_mirror: $apt_mirror, apt_packages_sha256: $apt_packages}, env: $env, versions: $versions,
      binaries: $binaries, weights: $weights, disk_used_mib: $disk, startup_peak_rss_mib: $rss}' > /opt/render/IMAGE.json
  rm -f /opt/render/binaries.jsonl /opt/render/weights.jsonl
  chmod 644 /opt/render/IMAGE.json
  cat /opt/render/IMAGE.json
}
