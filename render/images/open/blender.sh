#!/usr/bin/env bash
# blender.sh: Blender on first use, in the open image (ported from the open package's docker/blender.sh). The image
# carries no Blender, because Blender Foundation's official linux-x64 build links patented video encoders into its
# executable. This script downloads that official tarball, unmodified, from blender.org or one of its official mirrors
# onto the person's own machine, checks it against the sha256 Blender publishes, and unpacks it into the data volume,
# never into the image.
#
#   blender.sh status           prints one JSON line
#   blender.sh enable-blender   download (about 407 MB), check the sha256, unpack (about 1.3 GB) into the data volume
#   blender.sh ensure           the same, but quietly does nothing when the pinned Blender is already installed
#   blender.sh disable-blender  remove it
#
# /opt/render/blender is a link to /data/.engine/blender (render_cpu.sh makes it), so the worker's
# /opt/render/blender/blender is this tree. Run it once ahead of the first Blender op:
#   docker exec <container> /opt/render/blender.sh enable-blender
# It survives restarts and image upgrades because it lives in the data volume.
#
# linux/arm64: blender.org publishes no Linux arm64 build, so on an aarch64 machine enable-blender installs Ubuntu's own
# `blender` package instead (apt, as root, the image's Ubuntu 24.04 gives 4.0.2) and links it into the data volume. That is the
# distribution's build, not Blender 5.3: status says "source": "distro" and its version, and an op whose script needs a
# newer Blender API can fail on it. The distribution's Blender links the distribution's FFmpeg, which carries x264; like the
# download above, it is installed on the person's own machine at first use and is never in the image. RENDER_BLENDER_TARBALL
# is ignored there.
#
# Offline: RENDER_BLENDER_TARBALL=/path/to/blender-5.3.0-linux-x64.tar.xz installs from that file instead of a mirror.
# It is checked against the same sha256, and nothing is downloaded.
set -Eeuo pipefail

VERSION=5.3.0
TARBALL="blender-${VERSION}-linux-x64.tar.xz"
# Blender's own blender-5.3.0.sha256 (identical on download.blender.org's mirrors).
SHA256=dacb8264197a3f7fda6001285a5a506fc97ee943881261c2c3bd63c882f22e05
# download.blender.org sits behind a bot check that can refuse a script; the official mirrors serve the same bytes.
MIRRORS="https://download.blender.org/release https://mirrors.ocf.berkeley.edu/blender/release
         https://ftp.nluug.nl/pub/graphics/blender/release https://mirror.clarkson.edu/blender/release"
DIR="${RENDER_BLENDER_DIR:-/data/.engine/blender}"
MARK="$DIR/.render-blender"
LOCAL="${RENDER_BLENDER_TARBALL:-}"
TMP_DIR=""

say() { echo "blender.sh: $*" >&2; }

ARCH="$(uname -m)"
DISTRO_VERSION_FILE="$DIR/.render-blender-distro"

installed() {
  [ -x "$DIR/blender" ] || return 1
  if [ "$ARCH" = aarch64 ]; then [ -s "$DISTRO_VERSION_FILE" ]; else [ "$(cat "$MARK" 2>/dev/null)" = "$VERSION $SHA256" ]; fi
}

status() {
  local on=false; installed && on=true
  if [ "$ARCH" = aarch64 ]; then
    printf '{"blender": %s, "source": "distro", "version": "%s", "dir": "%s"}\n' "$on" "$(cat "$DISTRO_VERSION_FILE" 2>/dev/null)" "$DIR"
  else
    printf '{"blender": %s, "source": "blender.org", "version": "%s", "sha256": "%s", "dir": "%s", "tarball": "%s", "offline_tarball": "%s"}\n' \
      "$on" "$VERSION" "$SHA256" "$DIR" "$TARBALL" "$LOCAL"
  fi
}

# aarch64: Ubuntu's blender package, linked into the data volume (the worker runs $DIR/blender).
enable_distro() {
  [ "$(id -u)" = 0 ] || { say "installing the distribution's Blender needs root: run it with docker exec as the container's default user"; exit 1; }
  [ -z "$LOCAL" ] || say "RENDER_BLENDER_TARBALL is ignored on arm64: blender.org publishes no Linux arm64 build"
  local parent; parent="$(dirname "$DIR")"
  mkdir -p "$parent"
  exec 9>"$parent/.blender.lock"
  flock 9
  if installed; then say "Blender $(cat "$DISTRO_VERSION_FILE") (distribution build) is already installed"; return 0; fi
  say "blender.org has no Linux arm64 build: installing Ubuntu's blender package (the distribution's version, not $VERSION;"
  say "GPL-3.0-or-later, and it brings Ubuntu's FFmpeg libraries, a GPL build with x264 and x265)"
  apt-get update -y
  DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends blender
  [ -x /usr/bin/blender ] || { say "the blender package left no /usr/bin/blender"; exit 1; }
  mkdir -p "$DIR"
  ln -sfn /usr/bin/blender "$DIR/blender"
  dpkg-query -W -f='${Version}' blender > "$DISTRO_VERSION_FILE"
  say "Blender $(cat "$DISTRO_VERSION_FILE") (Ubuntu's build, GPL-3.0-or-later) is installed; the host block shows this version"
}

verify() { echo "$SHA256  $1" | sha256sum -c --strict --quiet - >/dev/null 2>&1; }

enable() {
  if [ "$ARCH" = aarch64 ]; then enable_distro; return; fi
  local parent; parent="$(dirname "$DIR")"
  mkdir -p "$parent"
  # One install at a time.
  exec 9>"$parent/.blender.lock"
  flock 9
  if installed; then say "Blender $VERSION is already installed in $DIR"; return 0; fi
  TMP_DIR="$(mktemp -d "$parent/.blender-download.XXXXXX")"
  trap 'rm -rf "$TMP_DIR"' EXIT
  local tmp="$TMP_DIR"
  local got=""
  if [ -n "$LOCAL" ]; then
    [ -f "$LOCAL" ] || { say "RENDER_BLENDER_TARBALL=$LOCAL is not a file"; exit 1; }
    verify "$LOCAL" || { say "$LOCAL is not Blender's $TARBALL: its sha256 is not $SHA256"; exit 1; }
    got="$LOCAL"; say "installing from $LOCAL (sha256 checked)"
  else
    say "downloading Blender $VERSION (about 407 MB) from Blender Foundation's mirrors"
    for base in $MIRRORS; do
      local url="$base/Blender${VERSION%.*}/$TARBALL"
      if curl -fsSL --retry 3 --retry-all-errors --connect-timeout 20 -o "$tmp/$TARBALL" "$url" && verify "$tmp/$TARBALL"; then
        got="$tmp/$TARBALL"; say "downloaded $url (sha256 checked)"; break
      fi
      say "$url failed or did not match the pinned sha256; trying the next mirror"
      rm -f "$tmp/$TARBALL"
    done
    [ -n "$got" ] || { say "no mirror served Blender's $TARBALL with sha256 $SHA256 (is this machine offline?)"; exit 1; }
  fi
  mkdir "$tmp/tree"
  tar -xJf "$got" -C "$tmp/tree" --strip-components=1 --no-same-owner
  rm -f "$tmp/$TARBALL"
  [ -x "$tmp/tree/blender" ] || { say "the tarball holds no blender executable"; exit 1; }
  local missing; missing="$(ldd "$tmp/tree/blender" | awk '/not found/ {print $1}' | tr '\n' ' ')"
  [ -z "$missing" ] || { say "Blender needs libraries this image lacks: $missing"; exit 1; }
  "$tmp/tree/blender" -b --factory-startup -noaudio --version > "$tmp/version.txt" 2>&1 || true
  grep -q "^Blender $VERSION" "$tmp/version.txt" || { say "Blender does not start: $(head -n 3 "$tmp/version.txt" | tr '\n' ' ')"; exit 1; }
  chmod -R a+rX,go-w "$tmp/tree"
  echo "$VERSION $SHA256" > "$tmp/tree/.render-blender"
  rm -rf "$DIR"
  mv "$tmp/tree" "$DIR"
  chmod 755 "$DIR"
  say "Blender $VERSION from Blender Foundation is installed in $DIR (GPL-3.0-or-later; its licences are in $DIR/license)"
}

case "${1:-status}" in
  status) status ;;
  enable-blender) enable; status ;;
  ensure) installed || enable; status ;;
  disable-blender) rm -rf "$DIR"; status ;;
  *) echo "usage: blender.sh status|enable-blender|ensure|disable-blender" >&2; exit 2 ;;
esac
