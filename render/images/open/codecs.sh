#!/usr/bin/env bash
# codecs.sh: the opt-in H.264 hook of the open image. The image carries no H.264 or HEVC encoder and no Cisco byte. A
# person who wants H.264 output turns it on themselves (`docker exec <container> enable-openh264`); this script then
# downloads Cisco's own OpenH264 binary from Cisco's host, checks it, and installs it into the data volume, never into
# the image. Cisco's licence covers the H.264 patent royalties for Cisco's own binary only, when the person downloads it
# separately and can switch it off: that is this script and `disable-openh264`.
#
#   codecs.sh status             prints one JSON line
#   codecs.sh enable-openh264    download Cisco's libopenh264 2.6.0, check it against Cisco's checksum, install it
#   codecs.sh disable-openh264   remove it
#
# Options: --yes skips the one question asked when stdin is a terminal (a command run non-interactively, as
# `docker exec` without -t does, is the consent). RENDER_OPENH264_FILE=/path/to/<file>.bz2 installs from that file
# instead of downloading it, checked against the same checksum. RENDER_DATA moves the data volume (default /data).
#
# How FFmpeg then uses it: /usr/bin/ffmpeg and /opt/render/bin/ffmpeg are /opt/ffmpeg/bin/ffmpeg-select, which on every
# run checks the library against Cisco's checksum and, when it matches, runs /opt/ffmpeg/bin/ffmpeg-openh264 (the same
# build plus FFmpeg's libopenh264 wrapper, `-c:v libopenh264`); otherwise it runs the default build. The engine's
# workers check the same file on every call. Nothing restarts.
#
# The checksum is Cisco's own (<file>.signed.md5.txt on ciscobinary.openh264.org): MD5 is all Cisco publishes. It
# guards against a corrupt or swapped download, not against Cisco itself; Cisco also signs the binary.
set -Eeuo pipefail

VERSION=2.6.0
SONAME=libopenh264.so.8
BASE=https://ciscobinary.openh264.org
LICENSE_URL=https://www.openh264.org/BINARY_LICENSE.txt
NOTICE="OpenH264 Video Codec provided by Cisco Systems, Inc."
case "$(uname -m)" in
  x86_64)  FILE="libopenh264-${VERSION}-linux64.8.so.bz2";     MD5=1859c0aaf825429cbf36f1f496c5e08c ;;
  aarch64) FILE="libopenh264-${VERSION}-linux-arm64.8.so.bz2"; MD5=9394e36085a540e34fc6e5d16929f151 ;;
  *) echo "codecs.sh: Cisco publishes OpenH264 $VERSION for x86_64 and aarch64 only, not $(uname -m)" >&2; exit 1 ;;
esac
DIR="${RENDER_DATA:-/data}/.engine/codecs"
LIB="$DIR/$SONAME"
LOCAL="${RENDER_OPENH264_FILE:-}"
TMP_DIR=""

say() { echo "codecs.sh: $*" >&2; }

# Present with Cisco's checksum: the one rule every reader of this file applies.
installed() { [ -f "$LIB" ] && echo "$MD5  $LIB" | md5sum -c --status - 2>/dev/null; }

status() {
  local on=false; installed && on=true
  printf '{"openh264": %s, "library": "%s", "version": "%s"}\n' "$on" "$LIB" "$VERSION"
}

consent() {
  [ "$ASSUME_YES" = 1 ] && return 0
  [ -t 0 ] || return 0
  echo "This downloads Cisco's OpenH264 binary from $BASE into $DIR." >&2
  echo "Cisco's licence for it: $LICENSE_URL (commercial users may need their own H.264 patent licence)." >&2
  read -r -p "Continue? [y/N] " answer
  case "$answer" in y|Y|yes|YES) ;; *) say "cancelled; nothing was installed"; exit 1 ;; esac
}

enable() {
  mkdir -p "$DIR"
  # One install at a time.
  exec 9>"$DIR/.codecs.lock"
  flock 9
  if installed; then say "OpenH264 $VERSION is already installed in $DIR"; return 0; fi
  consent
  TMP_DIR="$(mktemp -d "$DIR/.download.XXXXXX")"
  trap 'rm -rf "$TMP_DIR"' EXIT
  if [ -n "$LOCAL" ]; then
    [ -f "$LOCAL" ] || { say "RENDER_OPENH264_FILE=$LOCAL is not a file"; exit 1; }
    say "installing from $LOCAL"
    bunzip2 -c "$LOCAL" > "$TMP_DIR/$SONAME"
  else
    say "downloading $BASE/$FILE"
    curl -fsSL --retry 3 --retry-all-errors -o "$TMP_DIR/lib.bz2" "$BASE/$FILE"
    bunzip2 -c "$TMP_DIR/lib.bz2" > "$TMP_DIR/$SONAME"
  fi
  echo "$MD5  $TMP_DIR/$SONAME" | md5sum -c --strict --quiet - >/dev/null 2>&1 \
    || { say "that is not Cisco's $FILE: its checksum is not Cisco's $MD5; nothing was installed"; exit 1; }
  install -m 644 "$TMP_DIR/$SONAME" "$TMP_DIR/new"
  mv -f "$TMP_DIR/new" "$LIB"
  if ! /opt/ffmpeg/bin/ffmpeg-select -hide_banner -encoders 2>/dev/null | grep -q ' libopenh264 '; then
    rm -f "$LIB"
    say "FFmpeg does not load the library (needs RENDER_DATA=/data); it was removed again"
    exit 1
  fi
  say "installed $LIB (checksum matches Cisco's). ffmpeg now encodes with -c:v libopenh264."
  say "$NOTICE Licence: $LICENSE_URL"
}

ASSUME_YES=0
args=()
for a in "$@"; do
  case "$a" in --yes|-y) ASSUME_YES=1 ;; *) args+=("$a") ;; esac
done
set -- ${args[@]+"${args[@]}"}

case "${1:-status}" in
  status) status ;;
  enable-openh264) enable; status ;;
  disable-openh264)
    if [ -f "$LIB" ]; then rm -f "$LIB"; say "removed $LIB; H.264 is off again"; else say "OpenH264 was not installed"; fi
    status ;;
  *) echo "usage: codecs.sh [--yes] status|enable-openh264|disable-openh264" >&2; exit 2 ;;
esac
