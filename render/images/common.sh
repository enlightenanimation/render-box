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
# (bake.py's inputs_sha256) bake the same tree again. uv resolves PyPI with --exclude-newer and npm with --before at
# RENDER_PIN_TIME, CPython is one patch release, and every other download is pinned by version and checked by sha256 or
# size in the recipe. apt reads Ubuntu's dated archive at RENDER_APT_INSTANT (snapshot.ubuntu.com, back on 20 Dec 2026:
# a VM image and a sandbox image pair only when their packages are the same, and only one instant makes them so), and
# the recipe moves the base image's own packages to it (render_cpu.sh's apt row), so two bases older than the instant
# hold the same versions. Moving a pin below is a new recipe, and moving the apt instant is a tools change.
# When the snapshot fails mid-bake, a pass reads Ubuntu's live archive (render_apt_swap_mirror) and the bake goes on, but
# the packages are then as of the bake's day: IMAGE.json's pins.apt_snapshot is null, bake.py says so in its result and
# names no apt_sha256, and that image pairs with no other. IMAGE.json still names every installed package and version
# (pins.apt_packages_sha256 over /opt/render/apt-packages.txt), and the packages the recipe asked for with everything
# they depend on (pins.apt_closure_sha256 over /opt/render/apt-closure.txt): the part two bases share, the one a pair
# compares. snapshot.ubuntu.com answered 503 to every archive on 11-12 and two render-cpu bakes lost 25 and 75 minutes to
# it, which is why the live archive stays the second mirror; it answered 200 in 2 s on 20 Dec. RENDER_APT_SNAPSHOT is
# the instant gpu_tools.sh's node repository is built from.
RENDER_PIN_TIME=2026-11-10T23:00:00Z
RENDER_APT_SNAPSHOT=20261110T230000Z
# After both base images' own builds (the VM's Ubuntu 24.04.202612110 of 11 Dec, the newest Azure serves, and ubuntu:24.04),
# so that moving their packages to it never needs a downgrade.
RENDER_APT_INSTANT=20261220T000000Z
RENDER_APT_MIRROR=https://snapshot.ubuntu.com/ubuntu/$RENDER_APT_INSTANT/
# The second mirror a failed apt pass asks (amd64 only): Ubuntu's live archive. Reading it leaves the instant
# (render_apt_swap_mirror marks the bake), so it is a way to finish a bake, never a way to a pair.
RENDER_APT_MIRROR_ALT=http://archive.ubuntu.com/ubuntu/
# arm64 packages are not on archive.ubuntu.com: Ubuntu keeps them on its ports archive, read live here (pins.apt_snapshot
# null; the open image's arm64 build pairs with nothing).
RENDER_APT_MIRROR_ARM64=http://ports.ubuntu.com/ubuntu-ports/
# Where the recipe notes, while it runs, that apt left the instant, and every package it asked apt for.
RENDER_APT_LEFT=/etc/apt/render-left-instant
RENDER_APT_ASKED=/etc/apt/render-asked
RENDER_PYTHON=3.12.12

RENDER_APT_SOURCES="/etc/apt/sources.list.d/*.sources /etc/apt/sources.list"

render_fail() { echo "FAIL: $*" >&2; exit 1; }

# render_apt_swap_mirror: point every apt source at the other mirror and refresh the index; false when there is no other
# (arm64). The two trade places, so a third failed pass asks the first again, and IMAGE.json names the mirror last used.
# Once a pass has read the live archive the bake is off the instant for good (RENDER_APT_LEFT), whichever it reads next.
render_apt_swap_mirror() {
  [ -n "$RENDER_APT_MIRROR_ALT" ] || return 1
  echo "$RENDER_APT_MIRROR_ALT" >> "$RENDER_APT_LEFT"   # any pass off the instant: this image pairs with nothing
  sed -i "s#$RENDER_APT_MIRROR#$RENDER_APT_MIRROR_ALT#g" $RENDER_APT_SOURCES 2>/dev/null || true
  local was="$RENDER_APT_MIRROR"
  RENDER_APT_MIRROR="$RENDER_APT_MIRROR_ALT" RENDER_APT_MIRROR_ALT="$was"
  echo "apt now reads $RENDER_APT_MIRROR" >&2
  timeout -k 10 420 apt-get update -y || echo "apt-get update on $RENDER_APT_MIRROR failed; the next pass retries" >&2
}

# How many of the recipe's checks run side by side: one for every 8 cores and every 8 GiB, each on cores of its
# own (taskset), so a small builder runs them one at a time.
render_check_jobs() {
  local by_cores=$(( $(nproc) / 8 )) by_memory=$(( $(awk '/^MemTotal/ {print $2}' /proc/meminfo) / 8000000 )) jobs
  jobs=$(( by_cores < by_memory ? by_cores : by_memory ))
  echo $(( jobs > 1 ? jobs : 1 ))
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
  # A VM's base runs needrestart after every apt call, which would restart the services whose libraries moved (the
  # machine's own mailbox among them), and ucf asks about a conffile its cloud set-up changed: neither may act in a bake.
  export NEEDRESTART_SUSPEND=1 NEEDRESTART_MODE=l UCF_FORCE_CONFFOLD=1
  export DEBIAN_FRONTEND=noninteractive TZ=UTC UV_CACHE_DIR=/tmp/uv-cache npm_config_cache=/tmp/npm-cache
  export UV_EXCLUDE_NEWER="$RENDER_PIN_TIME" npm_config_before="$RENDER_PIN_TIME"
  [ -f /root/common.sh ] || render_fail "/root/common.sh missing: bake.py uploads it"
  # Every Ubuntu source the base image names (archive and security) reads the one mirror above: Ubuntu's dated archive at
  # the instant (amd64), whose noble-security pocket is the security archive's. ubuntu:24.04 holds no CA bundle until the
  # recipe installs ca-certificates, and the snapshot answers https only: until then apt reads it unverified, as it reads
  # http://archive.ubuntu.com, which costs nothing, since apt checks every index against Ubuntu's signing key and every
  # package against its index. render_cleanup removes the setting.
  [ -s /etc/ssl/certs/ca-certificates.crt ] \
    || printf 'Acquire::https::snapshot.ubuntu.com::Verify-Peer "false";\nAcquire::https::snapshot.ubuntu.com::Verify-Host "false";\n' \
         > /etc/apt/apt.conf.d/52render-snapshot-transport
  sed -i -E "s#https?://([a-z]+\.)?(archive|security|ports)\.ubuntu\.com/ubuntu(-ports)?/?#$RENDER_APT_MIRROR#g" \
    $RENDER_APT_SOURCES 2>/dev/null || true
  grep -qs "$RENDER_APT_MIRROR" $RENDER_APT_SOURCES || render_fail "no apt source reads $RENDER_APT_MIRROR"
  # A mirror can still answer 5xx for a moment: apt retries each fetch, with its own backoff, before the bake fails.
  printf 'Acquire::Retries "8";\nAcquire::Retries::Delay::Maximum "60";\n' > /etc/apt/apt.conf.d/51render-retries
  # Phased updates go to a share of machines chosen by machine id, which a VM has and a container may not: two builders
  # reading one instant would then hold different versions. Every builder takes every phased update.
  printf 'APT::Get::Always-Include-Phased-Updates "true";\n' > /etc/apt/apt.conf.d/53render-phased
  # A VM boots with apt's daily timers, which have never run there and so start at once (Persistent): they would hold
  # dpkg's lock, or upgrade beside the recipe. They stop for the bake (the seal masks them for good), apt waits for a lock
  # rather than failing (a failed upgrade would leave the instant), and a conffile the base's set-up edited keeps its edit,
  # never a prompt. A container has none of these and is unchanged.
  if [ -d /run/systemd/system ]; then
    systemctl stop apt-daily.timer apt-daily-upgrade.timer apt-daily.service apt-daily-upgrade.service \
      unattended-upgrades.service 2>/dev/null || true
  fi
  printf 'DPkg::Lock::Timeout "900";\nDpkg::Options { "--force-confdef"; "--force-confold"; };\n' > /etc/apt/apt.conf.d/54render-dpkg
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
  rm -f /etc/apt/apt.conf.d/52render-snapshot-transport
  rm -rf /var/lib/apt/lists/* /tmp/* /root/.cache /root/.npm /root/.local/share/uv
}

# render_write_image_json NAME ENVFILE STARTUP_RSS_MIB VERSIONS_JSON ENTRY...
# Writes /opt/render/IMAGE.json. ENVFILE is the `export NAME=value` file the image sources (/opt/tools/env.sh); each ENTRY is
# either NAME, whose value is read from ENVFILE in a clean environment, or NAME=value, taken literally. The `env` object is
# what a worker gives the op's process. STARTUP_RSS_MIB is the largest resident size of the heaviest process the recipe
# started to prove the image: bake.py checks it against the class the image runs on.
render_write_image_json() {
  local name="$1" envfile="$2" rss="$3" versions="$4" entry key value env_json='{}' disk_used_mib apt_snapshot apt_closure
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
  # The packages the recipe asked for (RENDER_APT_ASKED) and every installed package they depend on, as dpkg's own records
  # name them: the part of the list two bases share. A package one base holds and the other does not (the VM's kernel,
  # cloud-init) is outside it; one the closure names that a base holds at another version is inside it.
  : > /opt/render/apt-closure.txt
  if [ -s "$RENDER_APT_ASKED" ]; then
    apt-cache depends --recurse --no-recommends --no-suggests --no-conflicts --no-breaks --no-replaces --no-enhances \
        $(LC_ALL=C sort -u "$RENDER_APT_ASKED") 2>/dev/null | grep -v '^[ <]' | LC_ALL=C sort -u > /tmp/apt-closure-names || true
    dpkg-query -W -f='${db:Status-Abbrev} ${Package}=${Version}\n' $(cat /tmp/apt-closure-names) 2>/dev/null \
      | awk '$1 == "ii" {print $2}' | LC_ALL=C sort -u > /opt/render/apt-closure.txt || true
    [ -s /opt/render/apt-closure.txt ] || render_fail "the asked packages' closure is empty"
  fi
  chmod 644 /opt/render/apt-closure.txt
  apt_snapshot="$RENDER_APT_INSTANT"
  case "$RENDER_APT_MIRROR$RENDER_APT_MIRROR_ALT" in *snapshot.ubuntu.com*) ;; *) apt_snapshot= ;; esac   # arm64: the live ports archive
  [ ! -s "$RENDER_APT_LEFT" ] || apt_snapshot=
  apt_closure=; [ ! -s /opt/render/apt-closure.txt ] || apt_closure="$(sha256sum /opt/render/apt-closure.txt | cut -d' ' -f1)"
  rm -f "$RENDER_APT_LEFT" "$RENDER_APT_ASKED" /tmp/apt-closure-names
  disk_used_mib="$(df -BM --output=used / | tail -n 1 | tr -dc '0-9')"
  jq -n --arg name "$name" --arg recipe "$RENDER_RECIPE_SHA256" --arg built_at "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
    --arg arch "$RENDER_ARCH" --arg os "$(. /etc/os-release; echo "$PRETTY_NAME")" --arg lscpu "$(lscpu | sed -n 's/^Model name: *//p')" \
    --argjson env "$env_json" --argjson versions "$versions" --argjson rss "$rss" --argjson disk "$disk_used_mib" \
    --slurpfile binaries /opt/render/binaries.jsonl --slurpfile weights /opt/render/weights.jsonl \
    --arg pin_time "$RENDER_PIN_TIME" --arg apt_mirror "$RENDER_APT_MIRROR" --arg apt_packages "$(sha256sum /opt/render/apt-packages.txt | cut -d' ' -f1)" \
    --arg apt_snapshot "$apt_snapshot" --arg apt_closure "$apt_closure" --arg inputs "$(cat /root/inputs.sha256 2>/dev/null)" \
    '{name: $name, arch: $arch, recipe_sha256: $recipe, inputs_sha256: $inputs, built_at: $built_at, os: $os, builder_lscpu: $lscpu,
      pins: {resolved_at: $pin_time, apt_snapshot: ($apt_snapshot | select(. != "") // null), apt_mirror: $apt_mirror,
            apt_packages_sha256: $apt_packages, apt_closure_sha256: ($apt_closure | select(. != "") // null)}, env: $env, versions: $versions,
      binaries: $binaries, weights: $weights, disk_used_mib: $disk, startup_peak_rss_mib: $rss}' > /opt/render/IMAGE.json
  rm -f /opt/render/binaries.jsonl /opt/render/weights.jsonl
  chmod 644 /opt/render/IMAGE.json
  cat /opt/render/IMAGE.json
}

# ---- three rows built once, then reused: staged rows -----------------------------------------------------------------
# The open image's three compile-heavy rows (FFmpeg from source, whisper.cpp, and MVE with mvs-texturing's texrecon) and
# AliceVision's large release (1.5 GB fetched, trimmed to 1.3 GB) and Surge XT's Python binding are made by the
# functions below. render_cpu.sh and
# wave two's threed.sh call each one in its row. images/Dockerfile.stage
# calls the same function on the same Ubuntu to build that row alone into a stage: a tar of the files it installs, and
# <row>.key, .os, .built and .apt beside it. images/Dockerfile copies stages into /root/stages by its RENDER_STAGE_<ROW>
# build args; the render-box door keeps them in its registry by key. A row unpacks its stage only when the stage's key is
# render_stage_key's here (the hash of the row's function as written in this file, the pins and build packages it
# names, the stage build's tools, the apt instant and the architecture) and it was built on this Ubuntu release;
# otherwise it builds the row. Every check of the row runs on what it unpacked, as on a fresh build.
# The hosted bake carries no stage, so it builds each row as before.
RENDER_COMMON="${BASH_SOURCE[0]}"
RENDER_STAGES="ffmpeg whisper mve alicevision surge"
# What a stage build installs before its row: the fetchers and compilers every row uses (render_cpu.sh's apt row
# installs the same, in CORE and BUILD).
RENDER_STAGE_TOOLS="ca-certificates curl xz-utils git cmake g++ make pkg-config"
# The open FFmpeg's build packages: the libraries the LGPL source build links (the open flavour's apt row installs these).
RENDER_STAGE_APT_ffmpeg="nasm zlib1g-dev libbz2-dev liblzma-dev libvpx-dev libsvtav1enc-dev libdav1d-dev libopus-dev libvorbis-dev libmp3lame-dev libwebp-dev libzimg-dev libsoxr-dev libsnappy-dev libass-dev libfreetype-dev libfontconfig-dev libfribidi-dev libharfbuzz-dev"
RENDER_STAGE_INPUTS_ffmpeg="FFMPEG_VERSION FFMPEG_SHA256 OPENH264_VERSION OPENH264_SHA256 RENDER_STAGE_APT_ffmpeg"
RENDER_STAGE_OUT_ffmpeg="/opt/ffmpeg"
WHISPER_TAG=v1.9.5
RENDER_STAGE_APT_whisper=""
RENDER_STAGE_INPUTS_whisper="WHISPER_TAG"
RENDER_STAGE_OUT_whisper="/opt/tools/bin/whisper-cli /opt/tools/bin/whisper-server /tmp/whisper-speech.wav"
MVE_COMMIT=bf2279f161ba962072ecac85224c15e82bc5f52e
MVS_TEXTURING_COMMIT=f3374298ac959cb5afe47a14e4d35d2ac7fbdbb1
RENDER_STAGE_APT_mve="libpng-dev libjpeg-dev libtiff-dev libtbb-dev libeigen3-dev"
RENDER_STAGE_INPUTS_mve="MVE_COMMIT MVS_TEXTURING_COMMIT RENDER_STAGE_APT_mve"
RENDER_STAGE_OUT_mve="/opt/tools/mve"
ALICEVISION_VERSION=3.3.0
ALICEVISION_URL="https://github.com/alicevision/AliceVision/releases/download/v${ALICEVISION_VERSION}/AliceVision-${ALICEVISION_VERSION}-Linux.tar.gz"
ALICEVISION_BYTES=1505191867
ALICEVISION_SHA256=f43f498312859af627f2f7f65a6d33c2a3411b37989b8b680c04c8c690dcb640
# The system libraries the release's programs load beside its own (BLAS, LAPACK, gfortran's runtime and OpenMP's).
RENDER_STAGE_APT_alicevision="libblas3 liblapack3 libgfortran5 libgomp1"
RENDER_STAGE_INPUTS_alicevision="ALICEVISION_VERSION ALICEVISION_URL ALICEVISION_BYTES ALICEVISION_SHA256 RENDER_STAGE_APT_alicevision"
RENDER_STAGE_OUT_alicevision="/opt/tools/alicevision"
# Surge XT's Python binding (surgepy, GPL-3.0) at the release_xt_1.3.4 tag's commit, its submodules at the commits that
# commit names. Built against Ubuntu's own CPython 3.12 headers (python3-dev, build only): the module is cp312, which the
# image's CPython 3.12 loads, and links no libpython.
SURGE_TAG=release_xt_1.3.4
SURGE_COMMIT=f7b97c682ade0b87da85ca5968b63d5c7c98e68d
RENDER_STAGE_APT_surge="python3-dev pkg-config libx11-dev libxext-dev libxrandr-dev libxinerama-dev libxcursor-dev libfreetype-dev libfontconfig-dev libasound2-dev"
RENDER_STAGE_INPUTS_surge="SURGE_TAG SURGE_COMMIT RENDER_STAGE_APT_surge"
RENDER_STAGE_OUT_surge="/opt/tools/surge"

# render_stage_key ROW: sixteen hex digits that name the row's stage. Written so the door can compute it from the
# exported files with no image: sourcing this file and the flavour, with RENDER_ARCH set.
render_stage_key() {
  local text inputs="RENDER_STAGE_INPUTS_$1" v
  text="$(sed -n "/^render_stage_$1() {\$/,/^}\$/p" "$RENDER_COMMON")"
  [ -n "$text" ] || render_fail "common.sh has no render_stage_$1"
  { printf '%s\n' "$text"
    for v in ${!inputs}; do printf '%s=%s\n' "$v" "${!v:-}"; done
    printf '%s\n' "$RENDER_STAGE_TOOLS" "$RENDER_PIN_TIME" "$RENDER_ARCH"
  } | sha256sum | cut -c1-16
}

render_stage_os() { ( . /etc/os-release && echo "$ID $VERSION_ID" ); }

# render_stage_take ROW: true once the row's stage, at its own key and from this Ubuntu release, is unpacked in place.
# Existing folders keep their owner and mode (--no-overwrite-dir): the stage brings files, never /tmp's or /opt's mode.
render_stage_take() {
  local meta="/root/stages/$1" key had os
  [ -f "$meta.tar" ] || return 1
  key="$(render_stage_key "$1")" had="$(cat "$meta.key" 2>/dev/null || true)" os="$(cat "$meta.os" 2>/dev/null || true)"
  if [ "$had" != "$key" ] || [ "$os" != "$(render_stage_os)" ]; then
    echo "stage $1 is ${had:-unkeyed} on ${os:-?}, not $key on $(render_stage_os): the row builds" >&2
    return 1
  fi
  tar -xpf "$meta.tar" --no-overwrite-dir -C / || render_fail "could not unpack the $1 stage"
  echo "stage $1 $key: taken, built $(cat "$meta.built" 2>/dev/null || echo '?')"
}

# render_stage_runtime ROW: the runtime packages the stage's build packages brought (none are -dev), for apt to install.
render_stage_runtime() { cat "/root/stages/$1.apt"; }

# render_stage_build ROW: images/Dockerfile.stage's step, as root on a bare Ubuntu: the stage tools and the row's build
# packages, the row's function, then /stage/ROW.tar (exactly the row's paths) beside ROW.key, .os, .built and .apt.
render_stage_build() {
  local row="$1" apt="RENDER_STAGE_APT_$1" out="RENDER_STAGE_OUT_$1" p paths=()
  render_begin "$RENDER_COMMON"
  apt-get update -y
  apt-get install -y --no-install-recommends $RENDER_STAGE_TOOLS
  dpkg-query -W -f='${Package}\n' | LC_ALL=C sort > /tmp/stage-before.txt
  [ -z "${!apt}" ] || apt-get install -y --no-install-recommends ${!apt}
  mkdir -p /opt/tools/bin /stage
  "render_stage_$row"
  for p in ${!out}; do [ -e "$p" ] || render_fail "render_stage_$row left no $p"; paths+=("${p#/}"); done
  tar -cpf "/stage/$row.tar" -C / "${paths[@]}"
  { dpkg-query -W -f='${Package}\n' | LC_ALL=C sort | comm -13 /tmp/stage-before.txt - | grep -v -- '-dev$' || true; } \
    > "/stage/$row.apt"
  render_stage_key "$row" > "/stage/$row.key"
  render_stage_os > "/stage/$row.os"
  date -u +%Y-%m-%dT%H:%M:%SZ > "/stage/$row.built"
}

# AliceVision's own x86_64 Linux release into /opt/tools/alicevision, trimmed to what video.camera_solve runs
# (worker/camera_solve.py): its five programs, the libraries they load from the release (ldd's closure, CUDA's runtime
# among them: Ceres and PopSift link it, though the solve runs on CPU), the camera sensor database, the colour config
# and its LUTs (the programs read them through ALICEVISION_ROOT), and the licence texts. Measured 12-09 on a
# t2d-standard-16: 7 s to fetch, 18 s to unpack; the trimmed tree is 1.3 GB of the release's 2.2 GB.
render_stage_alicevision() {
  local src=/tmp/alicevision-src av lib prog dest=/opt/tools/alicevision
  [ "$RENDER_ARCH" = amd64 ] || render_fail "AliceVision ${ALICEVISION_VERSION} has no ${RENDER_ARCH} release"
  curl -fsSL --retry 5 --retry-all-errors -o /tmp/alicevision.tar.gz "$ALICEVISION_URL"
  [ "$(stat -c %s /tmp/alicevision.tar.gz)" = "$ALICEVISION_BYTES" ] || render_fail "AliceVision ${ALICEVISION_VERSION} is not $ALICEVISION_BYTES bytes"
  echo "$ALICEVISION_SHA256  /tmp/alicevision.tar.gz" | sha256sum -c --strict --quiet - || render_fail "AliceVision ${ALICEVISION_VERSION} is not the pinned release"
  rm -rf "$src" "$dest" && mkdir -p "$src" "$dest/bin" "$dest/lib" "$dest/share/aliceVision" "$dest/share/licenses"
  tar -xzf /tmp/alicevision.tar.gz -C "$src" && rm -f /tmp/alicevision.tar.gz
  av="$src/aliceVision"
  for prog in cameraInit featureExtraction imageMatching featureMatching globalSfM; do
    install -m 755 "$av/bin/aliceVision_$prog" "$dest/bin/"
  done
  for prog in "$dest"/bin/*; do LD_LIBRARY_PATH="$av/lib" ldd "$prog"; done | awk -v lib="$av/lib/" 'index($3, lib) == 1 {print $3}' \
    | sort -u > /tmp/alicevision-libs.txt
  [ -s /tmp/alicevision-libs.txt ] || render_fail "ldd found none of AliceVision's own libraries"
  while read -r lib; do cp -L "$lib" "$dest/lib/"; done < /tmp/alicevision-libs.txt
  if LD_LIBRARY_PATH="$dest/lib" ldd "$dest"/bin/* | grep 'not found' >/dev/null; then
    render_fail "the trimmed AliceVision misses a library: $(LD_LIBRARY_PATH="$dest/lib" ldd "$dest"/bin/* | grep 'not found' | sort -u | head -3)"
  fi
  cp -r "$av/share/aliceVision/cameraSensors.db" "$av/share/aliceVision/config.ocio" "$av/share/aliceVision/luts" "$dest/share/aliceVision/"
  cp "$av/share/aliceVision/COPYING.md" "$av/share/aliceVision/LICENSE-MPL2.md" "$av/share/aliceVision/LICENSE-MIT-libmv.md" "$dest/share/licenses/"
  cp -r "$av/share/licenses/." "$dest/share/licenses/"
  rm -rf "$src"
}

# FFmpeg from ffmpeg.org source into /opt/ffmpeg (render_cpu.sh's open row says what it carries and leaves out).
render_stage_ffmpeg() {
  curl -fsSL --retry 5 --retry-all-errors -o /tmp/ffmpeg.tar.xz "https://ffmpeg.org/releases/ffmpeg-${FFMPEG_VERSION}.tar.xz"
  echo "$FFMPEG_SHA256  /tmp/ffmpeg.tar.xz" | sha256sum -c --strict --quiet - || render_fail "ffmpeg-${FFMPEG_VERSION} is not the pinned tarball"
  tar -xJf /tmp/ffmpeg.tar.xz -C /tmp
  local FF_FLAGS
  # The configure flags both builds share: the default build below and the opt-in OpenH264 build after it.
  FF_FLAGS=(--disable-debug --disable-doc --disable-ffplay --disable-autodetect --enable-pthreads --enable-zlib --enable-bzlib
      --enable-lzma --enable-iconv --enable-libfreetype --enable-libfontconfig --enable-libfribidi --enable-libharfbuzz
      --enable-libass --enable-libvpx --enable-libsvtav1 --enable-libdav1d --enable-libopus --enable-libvorbis
      --enable-libmp3lame --enable-libwebp --enable-libzimg --enable-libsoxr --enable-libsnappy)
  ( cd "/tmp/ffmpeg-${FFMPEG_VERSION}" && ./configure --prefix=/opt/ffmpeg --enable-shared --disable-static "${FF_FLAGS[@]}" \
      '--disable-encoder=h264*,hevc*,libx264*,libx265*,libkvazaar,libopenh264,eac3,mpeg4,msmpeg4*,h263*' \
      --extra-ldflags="-Wl,--disable-new-dtags -Wl,-rpath,/opt/ffmpeg/lib" \
    && make -j"$(nproc)" && make install )
  mkdir -p /opt/ffmpeg/share/licenses/ffmpeg
  cp "/tmp/ffmpeg-${FFMPEG_VERSION}"/{LICENSE.md,COPYING.LGPLv2.1,COPYING.LGPLv3} /opt/ffmpeg/share/licenses/ffmpeg/
  # The opt-in OpenH264 build (codecs.sh enable-openh264). Only Cisco's headers and a link-time library are used, and
  # neither is copied into the image. It is a second, static-libav FFmpeg of the same configuration plus
  # --enable-libopenh264, installed as ffmpeg-openh264 beside ffmpeg. It names libopenh264.so.8 by rpath in the data
  # volume, so it starts only after the person has put Cisco's own binary there; ffmpeg-select picks it then.
  [ -n "${OPENH264_SHA256:-}" ] || render_fail "carries.env pins no OPENH264_SHA256 for the openh264-${OPENH264_VERSION} tarball"
  curl -fsSL --retry 5 --retry-all-errors -o /tmp/openh264.tar.gz \
    "https://github.com/cisco/openh264/archive/refs/tags/v${OPENH264_VERSION}.tar.gz"
  echo "$OPENH264_SHA256  /tmp/openh264.tar.gz" | sha256sum -c --strict --quiet - || render_fail "openh264-${OPENH264_VERSION} is not the pinned tarball"
  tar -xzf /tmp/openh264.tar.gz -C /tmp
  make -C "/tmp/openh264-${OPENH264_VERSION}" -j"$(nproc)" OS=linux ARCH="$(uname -m | sed 's/aarch64/arm64/')" PREFIX=/tmp/oh264 install-shared >/dev/null
  tar -xJf /tmp/ffmpeg.tar.xz -C /tmp --transform "s#^ffmpeg-${FFMPEG_VERSION}#ffmpeg-oh264#"
  ( cd /tmp/ffmpeg-oh264 && PKG_CONFIG_PATH=/tmp/oh264/lib/pkgconfig ./configure --prefix=/tmp/ff-oh264 --disable-shared --enable-static \
      "${FF_FLAGS[@]}" --enable-libopenh264 '--disable-encoder=hevc*,libx264*,libx265*,libkvazaar,h264_*,eac3,mpeg4,msmpeg4*,h263*' \
      --extra-cflags="-I/tmp/oh264/include" \
      --extra-ldflags="-L/tmp/oh264/lib -Wl,--disable-new-dtags -Wl,-rpath,/data/.engine/codecs:/opt/ffmpeg/lib" \
    && make -j"$(nproc)" ffmpeg )
  install -m 755 /tmp/ffmpeg-oh264/ffmpeg /opt/ffmpeg/bin/ffmpeg-openh264
  mkdir -p /opt/ffmpeg/share/licenses/openh264-headers
  cp "/tmp/openh264-${OPENH264_VERSION}/LICENSE" /opt/ffmpeg/share/licenses/openh264-headers/
  rm -rf /tmp/ffmpeg.tar.xz "/tmp/ffmpeg-${FFMPEG_VERSION}" /tmp/ffmpeg-oh264 /tmp/ff-oh264 /tmp/openh264.tar.gz "/tmp/openh264-${OPENH264_VERSION}" /tmp/oh264
}

# whisper.cpp's whisper-cli and whisper-server into /opt/tools/bin, and the tag's speech sample at /tmp/whisper-speech.wav.
render_stage_whisper() {
  # Built here and pinned: on Linux with no binary HyperFrames tries `git clone`, which a closed worker refuses.
  # GGML_NATIVE off, so the binary still runs if the worker lands on another CPU model: on amd64 with the vector sets named,
  # on arm64 with the compiler's NEON default (the AVX options do not exist there).
  # A resume re-runs a row a stopped bake cut mid-clone, so the clone starts from an empty path (10 Dec 2026).
  rm -rf /tmp/whisper.cpp
  git clone --depth 1 --branch "$WHISPER_TAG" https://github.com/ggml-org/whisper.cpp.git /tmp/whisper.cpp
  # whisper-server is built in the same tree, so both link the same static libwhisper and ggml: audio.transcribe's warm
  # state holds one server with the model loaded, and its answers must be whisper-cli's (tool_run.verb_transcribe).
  local GGML_VECTORS
  if [ "$RENDER_ARCH" = amd64 ]; then GGML_VECTORS=(-DGGML_AVX=ON -DGGML_AVX2=ON -DGGML_FMA=ON -DGGML_F16C=ON); else GGML_VECTORS=(); fi
  cmake -S /tmp/whisper.cpp -B /tmp/whisper.cpp/build -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF \
        -DWHISPER_BUILD_TESTS=OFF -DWHISPER_BUILD_EXAMPLES=ON -DWHISPER_BUILD_SERVER=ON \
        -DGGML_NATIVE=OFF "${GGML_VECTORS[@]}"
  cmake --build /tmp/whisper.cpp/build -j"$(nproc)" --target whisper-cli whisper-server
  install -m 755 /tmp/whisper.cpp/build/bin/whisper-cli /opt/tools/bin/whisper-cli
  install -m 755 /tmp/whisper.cpp/build/bin/whisper-server /opt/tools/bin/whisper-server
  # The tag's own speech sample (samples/jfk.wav, 11 s of a 1961 public address, a US government work) is the served
  # check's speech fixture below: segments of words, split tokens and probabilities, which a tone never gives.
  [ -s /tmp/whisper.cpp/samples/jfk.wav ] || render_fail "whisper.cpp $WHISPER_TAG has no samples/jfk.wav for the served check"
  install -m 644 /tmp/whisper.cpp/samples/jfk.wav /tmp/whisper-speech.wav
  rm -rf /tmp/whisper.cpp
}

# MVE's programs and mvs-texturing's texrecon into /opt/tools/mve, with their licence texts and the build packages used.
render_stage_mve() {
  local src=/tmp/mve-src dir url commit try
  # Source trees at a 40-hex commit (git checks every object against it): MVE, and mvs-texturing with the three
  # libraries its elibs/CMakeLists.txt would otherwise clone unpinned at build time. Three tries each.
  while read -r dir url commit; do
    git init -q "$src/$dir"
    for try in 1 2 3; do
      git -C "$src/$dir" fetch -q --depth 1 "$url" "$commit" && break
      [ "$try" = 3 ] && render_fail "could not fetch $url at $commit"
      sleep 20
    done
    git -C "$src/$dir" -c advice.detachedHead=false checkout -q FETCH_HEAD
    [ "$(git -C "$src/$dir" rev-parse HEAD)" = "$commit" ] || render_fail "$url is not at $commit"
  done <<EOF
mve https://github.com/simonfuhrmann/mve.git $MVE_COMMIT
tex https://github.com/nmoehrle/mvs-texturing.git $MVS_TEXTURING_COMMIT
tex/elibs/mve https://github.com/nmoehrle/mve.git 91c0f3fde0781399b2fe872d8e52e4899274a84a
tex/elibs/rayint https://github.com/nmoehrle/rayint.git b62c8905f6dd11a179128517e814e0e00f9bb809
tex/elibs/mapmap https://github.com/dthuerck/mapmap_cpu.git fa526e0963ca3e431a02aa7b9e87b85ba8a8e304
EOF
  mkdir -p /opt/tools/mve/bin /opt/tools/mve/share/licenses
  # shellcheck disable=SC2086
  dpkg-query -W -f='${Package}=${Version}\n' $RENDER_STAGE_APT_mve libtbb12 > /opt/tools/mve/share/build-apt.txt
  # Eigen's headers are compiled into texrecon (MPL-2.0): keep the package's copyright file before the purge.
  cp /usr/share/doc/libeigen3-dev/copyright /opt/tools/mve/share/licenses/eigen-copyright.txt
  cp /usr/share/doc/libtbb12/copyright /opt/tools/mve/share/licenses/libtbb12-copyright.txt
  ( cd "$src"
    # Eigen from noble's 3.4 headers instead of the MD5-only 3.3.2 download, and no ExternalProject clone at build.
    ln -s /usr/include/eigen3 tex/elibs/eigen
    printf 'add_custom_target(ext_mve)\nadd_custom_target(ext_rayint)\nadd_custom_target(ext_eigen)\nadd_custom_target(ext_mapmap)\n' > tex/elibs/CMakeLists.txt
    # sfmrecon asks for SIFT and SURF; SURF carries a patent notice in libs/sfm, so SIFT only.
    grep -q 'feature_types = sfm::FeatureSet::FEATURE_ALL' mve/apps/sfmrecon/sfmrecon.cc || render_fail "sfmrecon.cc has no FEATURE_ALL line to patch"
    sed -i 's/feature_types = sfm::FeatureSet::FEATURE_ALL/feature_types = sfm::FeatureSet::FEATURE_SIFT/' mve/apps/sfmrecon/sfmrecon.cc
    # A portable build on both architectures: no -march=native, -msse* or -mfpmath=sse (the intrinsics are #if-guarded).
    export CXXINTRINSICS=""
    sed -i 's/ -march=native//; s/ -mfpmath=sse//' tex/CMakeLists.txt
    ! grep -n -E -- '-march=native|-mfpmath=sse' tex/CMakeLists.txt || render_fail "x86 flags left in mvs-texturing's CMakeLists.txt"
    for l in math util mve sfm dmrecon fssr; do make -C "mve/libs/$l" -j"$(nproc)"; done
    for a in makescene sfmrecon dmrecon scene2pset fssrecon meshclean; do make -C "mve/apps/$a" -j"$(nproc)"; done
    make -C tex/elibs/mve/libs/mve -j"$(nproc)"
    make -C tex/elibs/mve/libs/util -j"$(nproc)"
    cmake -S tex -B tex/build -DCMAKE_BUILD_TYPE=Release -DCMAKE_POLICY_VERSION_MINIMUM=3.5
    cmake --build tex/build -j"$(nproc)" --target texrecon
    for a in makescene sfmrecon dmrecon scene2pset fssrecon meshclean; do install -m 755 "mve/apps/$a/$a" /opt/tools/mve/bin/; done
    install -m 755 tex/build/apps/texrecon/texrecon /opt/tools/mve/bin/
    # Licence texts from the pinned trees themselves; nmoehrle/mve is a fork under MVE's own licence.
    cmp -s mve/LICENSE.txt tex/elibs/mve/LICENSE.txt || render_fail "nmoehrle/mve's LICENSE.txt is not MVE's"
    for pair in mve/LICENSE.txt:mve.txt tex/LICENSE.txt:mvs-texturing.txt tex/elibs/rayint/LICENSE.txt:rayint.txt \
                tex/elibs/mapmap/LICENSE.txt:mapmap_cpu.txt tex/elibs/mapmap/ext/dset/LICENSE.txt:dset-zlib.txt; do
      install -m 644 "${pair%%:*}" "/opt/tools/mve/share/licenses/${pair#*:}"
    done
    # easyexif's BSD-2-Clause notice is the header comment of libs/mve/image_exif.cc, which both MVE trees build.
    sed -n '1,/\*\//p' mve/libs/mve/image_exif.cc > /opt/tools/mve/share/licenses/easyexif.txt
    grep -q 'Redistributions in binary form' /opt/tools/mve/share/licenses/easyexif.txt || render_fail "image_exif.cc has no easyexif licence header" )
  rm -rf "$src"
}

# Surge XT's surgepy module into /opt/tools/surge, with every licence text of the tree it was built from in
# /opt/tools/surge/licenses. The surge-synthesizer JUCE fork it compiles (juce_core, juce_audio_basics, juce_dsp,
# juce_audio_formats) is JUCE 7.0.12: ISC for the core modules, GPL-3.0 for the rest, never AGPL. Only the surgepy
# target is built: no plugin, standalone, test runner or GUI.
render_stage_surge() {
  local src=/tmp/surge-src try started=$SECONDS so
  for try in 1 2 3; do
    rm -rf "$src"
    git clone -q --depth 1 --branch "$SURGE_TAG" https://github.com/surge-synthesizer/surge.git "$src" \
      && git -C "$src" submodule update -q --init --recursive --depth 1 --jobs 8 && break
    [ "$try" = 3 ] && render_fail "could not clone Surge XT $SURGE_TAG with its submodules"
    sleep 20
  done
  [ "$(git -C "$src" rev-parse HEAD)" = "$SURGE_COMMIT" ] || render_fail "Surge XT $SURGE_TAG is not at $SURGE_COMMIT"
  # A submodule not at the commit the superproject names would print a leading + or -.
  ! git -C "$src" submodule status --recursive | grep -E '^[-+U]' || render_fail "a Surge XT submodule is not at its pinned commit"
  echo "surge: cloned in $(( SECONDS - started )) s"
  # SKBUILD is Surge's own pip-package route (src/surge-python/setup.py): the module is surgepy/_surgepy, linked
  # without libpython, so the image's CPython loads it; without it the module links /usr's libpython3.12.
  cmake -S "$src" -B "$src/build" -DCMAKE_BUILD_TYPE=Release -DSURGE_BUILD_PYTHON_BINDINGS=ON -DSKBUILD=ON \
        -DSURGE_SKIP_WERROR=ON -DPYTHON_EXECUTABLE=/usr/bin/python3 -DPython_EXECUTABLE=/usr/bin/python3 \
    > /tmp/surge-cmake.log 2>&1 || render_fail "Surge XT's cmake failed: $(grep -A3 "CMake Error" /tmp/surge-cmake.log | head -c 2500)$(tail -c 600 /tmp/surge-cmake.log)"
  cmake --build "$src/build" -j"$(nproc)" --target surgepy > /tmp/surge-build.log 2>&1 \
    || render_fail "surgepy did not build: $(grep -B2 -A3 "error:" /tmp/surge-build.log | head -c 2500)$(tail -c 600 /tmp/surge-build.log)"
  so="$(find "$src/build" -type f -name '_surgepy*.so' | sed -n 1p)"
  [ -n "$so" ] || render_fail "the Surge XT build made no _surgepy module"
  mkdir -p /opt/tools/surge/licenses /opt/tools/surge/surgepy
  install -m 644 "$so" "$src/src/surge-python/surgepy/__init__.py" /opt/tools/surge/surgepy/
  ( cd "$src" && find . -path ./build -prune -o -type f \( -iname 'LICENSE*' -o -iname 'COPYING*' \) -print | while read -r f; do
      install -m 644 "$f" "/opt/tools/surge/licenses/$(echo "${f#./}" | tr / _)"; done )
  [ -s /opt/tools/surge/licenses/LICENSE ] || render_fail "Surge XT's own LICENSE is not in the tree"
  echo "surge: surgepy built in $(( SECONDS - started )) s on $(nproc) cores"
  rm -rf "$src" /tmp/surge-cmake.log /tmp/surge-build.log
}
