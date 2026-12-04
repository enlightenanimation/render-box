# Wave two, group cli_tools: command-line programs for scripts run by sandbox.run, with no engine operation of their own.
# Sourced by render_cpu.sh when RENDER_WAVE2=1; defines wave2_cli_tools_install and wave2_cli_tools_check only. The
# licence notes in images/licenses/ are copied by render_cpu.sh's licence loop; each check row lands in VERSIONS.wave2.
#
# Every pin is the one measured on GitHub's amd64 and arm64 runners on 2026-11-27 (.github/measure/wave2/cli_tools.py):
# release assets by size and sha256, apt packages at the measured version (exact where it is noble's release pocket,
# which never moves; at least that version where it is noble-updates, which apt replaces as fixes land), and source
# builds by tarball sha256 or by the commit their tag must point to. GPL programs (scsynth, melt) are separate programs,
# started as their own processes, and flagged in the manifest. Licence notes are in images/licenses/<name>/.

wave2_cli_tools_install() {
  echo "== wave two, cli_tools: Godot, Xvfb, Assimp, Shaka Packager, MediaInfo, Csound, scsynth, MLT, ImageMagick"
  # light_fetch and apt_install are the recipe's own (the light set's pinned download, apt with retries).
  declare -F light_fetch apt_install >/dev/null || render_fail "wave2 cli_tools needs render_cpu.sh's light_fetch and apt_install (RENDER_LIGHT_SET=1)"
  local w=/tmp/wave2-cli jobs pkg ver exe entry lib before added keep purge
  local godot_url godot_bytes godot_sha shaka_url shaka_bytes shaka_sha ma_arch name repo commit file bytes sha bad
  local ma_pool=https://mediaarea.net/repo/deb/ubuntu/pool/noble/main
  local mlt_url=https://github.com/mltframework/mlt/releases/download/v7.42.0/mlt-7.42.0.tar.gz
  local im_commit=dcec873ede2912a1b045a50fd54cd138ee5f3fa4
  jobs="$(nproc)"
  rm -rf "$w" && mkdir -p "$w"
  case "$RENDER_ARCH" in
    amd64)
      godot_url=https://github.com/godotengine/godot/releases/download/4.7.2-stable/Godot_v4.7.2-stable_linux.x86_64.zip
      godot_bytes=77860424 godot_sha=cadd3204e728a35d3f13adb7fd0d7902636b79f6b95c40c265eb73b6c35329e4
      shaka_url=https://github.com/shaka-project/shaka-packager/releases/download/v3.9.3/packager-linux-x64
      shaka_bytes=10289600 shaka_sha=7a3cf35ad146fd7810b4ededab363c8a3e6121d1b2c8391f53863126186f9ee6
      # MediaArea's own noble debs (name:bytes:sha256, from its apt index's Packages file)
      ma_arch="libz/libzen/libzen0v5_0.4.41-1_amd64.deb:108260:56591441f8f475337ae3bbc2f8ceb76104ede84964fe9df8d0c1cc96460b37f0
               libm/libmediainfo/libmediainfo0v5_26.10-1_amd64.deb:3139682:457705ed9c0e4384150fce2271ed01c49fb6e4b35a27071f0f0a1c30c497560c
               m/mediainfo/mediainfo_26.10-1_amd64.deb:76966:bbd2228ef9d0288c0050954b2045dd4e5ee6382db8d3be03c2b5c4c518ac987a" ;;
    arm64)
      godot_url=https://github.com/godotengine/godot/releases/download/4.7.2-stable/Godot_v4.7.2-stable_linux.arm64.zip
      godot_bytes=77008699 godot_sha=5dd0d86405cf7e8adf79fb6377b38ba682a2846cb378ffe5364f38c01ad29b9d
      shaka_url=https://github.com/shaka-project/shaka-packager/releases/download/v3.9.3/packager-linux-arm64
      shaka_bytes=9741480 shaka_sha=d3a50cecc139b54435be1bbbfba5c0ea822d9e1e7edc3531f7821fba65ceebb0
      ma_arch="libz/libzen/libzen0v5_0.4.41-1_arm64.deb:104232:4cd5942ada281ab1b1c63fb97ac8fe9655175c13e38c2be3d8f83784d4a450f0
               libm/libmediainfo/libmediainfo0v5_26.10-1_arm64.deb:3017338:d22ad05c5162275bd4afa38ba67c5fc17c3921f9da70637df48b1cad063eba37
               m/mediainfo/mediainfo_26.10-1_arm64.deb:76276:ca683ec0582bbd5bfaeac530c6c7378ac20c558d66ff0b370fc937cffd169773" ;;
    *) render_fail "wave2 cli_tools has no pins for $RENDER_ARCH" ;;
  esac

  # Godot 4.7.2 (the editor binary, which also runs projects and --script headless). The zip holds the one executable.
  # Each version is read into a variable before grep: under pipefail a grep -q that stops early fails the pipe.
  light_fetch "$godot_url" "$w/godot.zip" "$godot_bytes" "$godot_sha"
  rm -rf /opt/tools/godot && mkdir -p /opt/tools/godot
  python3 -I -m zipfile -e "$w/godot.zip" /opt/tools/godot
  exe="/opt/tools/godot/$(basename "${godot_url%.zip}")"
  [ -f "$exe" ] || render_fail "the Godot zip holds no $(basename "$exe")"
  chmod 755 "$exe" && ln -sfn "$exe" /opt/tools/bin/godot
  ver="$(/opt/tools/bin/godot --headless --version 2>&1 | tail -n 1)"
  grep -q '^4\.7\.2\.stable' <<<"$ver" || render_fail "godot reports $ver"
  # Godot's COPYRIGHT.txt (every third-party component compiled in) is fetched at the tag by its size and sha256, not
  # committed: it carries contributors' email addresses, which the public export refuses.
  light_fetch https://raw.githubusercontent.com/godotengine/godot/4.7.2-stable/COPYRIGHT.txt /opt/tools/godot/COPYRIGHT.txt \
    100108 cb1980c88089573bcacd7221d777c689bb8bbd778799f24c27fca0fe5f774d6d
  chmod 644 /opt/tools/godot/COPYRIGHT.txt
  render_record_binary godot 4.7.2-stable MIT "$godot_url" /opt/tools/bin/godot

  # Godot's Movie Maker draws only with a display: Xvfb (xvfb-run) and the two X libraries Godot's X11 backend loads.
  # xvfb is in noble-updates (a floor); the others are noble's release pocket (exact).
  apt_install xvfb xauth=1:1.1.2-1build1 libxcursor1=1:1.2.1-1build1 libxinerama1=2:1.1.4-3build1
  dpkg --compare-versions "$(dpkg-query -W -f='${Version}' xvfb)" ge 2:21.1.12-1ubuntu1.9 || render_fail "xvfb is older than the measured 2:21.1.12-1ubuntu1.9"
  render_record_binary xvfb "$(dpkg-query -W -f='${Version}' xvfb)" "MIT AND X11" apt:xvfb /usr/bin/Xvfb

  # The apt programs, each at its measured release-pocket version.
  for pkg in assimp-utils=5.3.1+ds-2build1 csound=1:6.18.1+dfsg-1ubuntu4 supercollider-server=1:3.13.0+repack-1ubuntu3; do
    apt_install "$pkg"
    [ "$(dpkg-query -W -f='${Version}' "${pkg%%=*}")" = "${pkg#*=}" ] || render_fail "${pkg%%=*} is not ${pkg#*=}"
  done
  # Assimp's main licence is BSD-3-Clause; its copyright file adds BSD-2-Clause, BSL-1.0 and Expat for bundled contrib code.
  render_record_binary assimp 5.3.1+ds-2build1 "BSD-3-Clause AND BSD-2-Clause AND BSL-1.0 AND MIT" apt:assimp-utils /usr/bin/assimp
  render_record_binary csound 1:6.18.1+dfsg-1ubuntu4 LGPL-2.1-or-later apt:csound /usr/bin/csound
  render_record_binary supercollider-scsynth 1:3.13.0+repack-1ubuntu3 GPL-3.0-or-later apt:supercollider-server /usr/bin/scsynth

  # MediaInfo 26.10: MediaArea's debs by sha256 (noble's own is 24.01); apt resolves libmms0 from Ubuntu.
  for entry in $ma_arch; do
    light_fetch "$ma_pool/${entry%%:*}" "$w/$(basename "${entry%%:*}")" "$(cut -d: -f2 <<<"$entry")" "${entry##*:}"
  done
  apt_install "$w"/*.deb
  [ "$(dpkg-query -W -f='${Version}' mediainfo)" = 26.10-1 ] || render_fail "mediainfo is not 26.10-1"
  # MediaInfo and libmediainfo are BSD-2-Clause; libzen0v5 (ZenLib) is the zlib licence.
  render_record_binary mediainfo 26.10-1 "BSD-2-Clause AND Zlib" "$ma_pool/${entry%%:*}" /usr/bin/mediainfo

  # Shaka Packager 3.9.3, the static release binary (no encoder: it packages what FFmpeg encoded).
  light_fetch "$shaka_url" /opt/tools/bin/packager "$shaka_bytes" "$shaka_sha"
  chmod 755 /opt/tools/bin/packager
  ver="$(/opt/tools/bin/packager --version 2>&1)"
  grep -q 'v3\.9\.3' <<<"$ver" || render_fail "packager reports $ver"
  # The binary links its packager/third_party libraries statically, and their licences ask for their notices to travel
  # with it: each one's licence file at the submodule commit tag v3.9.3 pins, by size and sha256. They are fetched, not
  # committed, because some carry their authors' email addresses, which the public export refuses.
  mkdir -p /opt/tools/share/licenses/shaka-packager
  while read -r name repo commit file bytes sha; do
    light_fetch "https://raw.githubusercontent.com/$repo/$commit/$file" "/opt/tools/share/licenses/shaka-packager/$name-$file" "$bytes" "$sha"
  done <<'EOF'
abseil-cpp abseil/abseil-cpp 255c84dadd029fd8ad25c5efb5933e47beaa00c7 LICENSE 11361 c79a7fea0e3cac04cd43f20e7b648e5a0ff8fa5344e644b0ee09ca1162b62747
c-ares c-ares/c-ares d3a507e920e7af18a5efb7f9f1d8044ed4750013 LICENSE.md 1211 460f5e768fda3752ca2169a95df062578a10fb126bfd65f3b9b1a1bed2f84807
curl curl/curl 8c908d2d0a6d32abdedda2c52e90bd56ec76c24d COPYING 1088 82f2f4427d6545ee5aaac4f0b80428da6cc8ba41c2cf5da3a03680ec327b9681
json nlohmann/json 55f93686c01528224f448c19128836e7df245f72 LICENSE.MIT 1076 46a65cffd1ea955132d95a8dd921640714a8d6b537d2e4e482d31145ae95b603
libpng glennrp/libpng 2b978915d82377df13fcbb1fb56660195ded868a LICENSE 5345 16d9daaafbf63a31a5bdc91d4600972548fef5aaa1244202393288dbd079c49a
libwebm webmproject/libwebm f2a982d748b80586ae53b89a2e6ebbc305848b8c LICENSE.TXT 1496 5aec868f669e384a22372a4e8a1a6cd7d44c64cd451f960ca69cc170d1e13acf
libwebm webmproject/libwebm f2a982d748b80586ae53b89a2e6ebbc305848b8c PATENTS.TXT 1436 cc3273e0694ea5896145e0677699b53471b03ea43021ddc50e7923fbb9f5023c
libxml2 GNOME/libxml2 3d840e17858de03a09fba8b202e3a89267d5795a Copyright 1314 5d4873884a890122a4b9b20ad56ac6f7da1d796a5bfcf04a427970ac96217626
mbedtls Mbed-TLS/mbedtls e185d7fd85499c8ce5ca2a54f5cf8fe7dbe3f8df LICENSE 29852 9b405ef4c89342f5eae1dd828882f931747f71001cfba7d114801039b52ad09b
mimalloc microsoft/mimalloc 4e50d6714d471b72b2285e25a3df6c92db944593 LICENSE 1096 19c99805e7a44a34b297a75d1edea9985e300066dfc024d5c99d4236d4573b5d
protobuf protocolbuffers/protobuf b6f9284da830b69be787732ffdaa35049d20a088 LICENSE 1732 6e5e117324afd944dcf67f36cf329843bc1a92229a8cd9bb573d7a83130fea7d
zlib madler/zlib 5c42a230b7b468dff011f444161c0145b5efae59 LICENSE 1002 0f854f426019c475697e17f1b0fa638270f6e700bc756d9bfe50d17268bd3281
EOF
  chmod 644 /opt/tools/share/licenses/shaka-packager/*
  render_record_binary shaka-packager 3.9.3 BSD-3-Clause "$shaka_url" /opt/tools/bin/packager

  # The two source builds share one build-only apt window: every package it adds (the -dev libraries, autotools, and
  # libheif-dev's libx265, an HEVC encoder) is purged afterwards, so the image keeps only runtime libraries it had.
  before="$(dpkg-query -W -f='${db:Status-Abbrev}${Package}\n' | sed -n 's/^ii *//p' | LC_ALL=C sort -u)"
  apt_install libxml2-dev libheif-dev libjpeg-turbo8-dev libpng-dev libtiff-dev liblcms2-dev libltdl-dev

  # MLT 7.42.0 against the image's own LGPL FFmpeg, GPL modules off: libmlt is LGPL-2.1, the melt program GPL-2.0.
  light_fetch "$mlt_url" "$w/mlt.tar.gz" 6819514 8800e343f43aaa885bd5d9d23553030fa220aa3e2f0c94d9fd6a936d41638cdd
  mkdir -p "$w/mlt" && tar -xzf "$w/mlt.tar.gz" -C "$w/mlt" --strip-components=1 --no-same-owner
  rm -rf /opt/tools/mlt
  PKG_CONFIG_PATH=/opt/ffmpeg/lib/pkgconfig cmake -S "$w/mlt" -B "$w/mlt/build" -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX=/opt/tools/mlt -DCMAKE_INSTALL_RPATH="/opt/tools/mlt/lib;/opt/ffmpeg/lib" -DCMAKE_PREFIX_PATH=/opt/ffmpeg \
    -DGPL=OFF -DGPL3=OFF -DBUILD_TESTING=OFF -DBUILD_DOCS=OFF -DCLANG_FORMAT=OFF -DBUILD_TESTS_WITH_QT6=OFF \
    -DMOD_AVFORMAT=ON -DUSE_AVDEVICE=OFF -DMOD_XML=ON -DMOD_PLUS=ON -DMOD_OLDFILM=ON -DMOD_KDENLIVE=ON -DMOD_VORBIS=ON \
    -DMOD_DECKLINK=OFF -DMOD_FREI0R=OFF -DMOD_GDK=OFF -DMOD_GLAXNIMATE_QT6=OFF -DMOD_JACKRACK=OFF -DUSE_LADSPA=OFF \
    -DUSE_LV2=OFF -DUSE_VST2=OFF -DMOD_MOVIT=OFF -DMOD_NDI=OFF -DMOD_NORMALIZE=OFF -DMOD_OPENCV=OFF -DMOD_OPENFX=OFF \
    -DMOD_PLACEBO=OFF -DMOD_PLUSGPL=OFF -DMOD_QT6=OFF -DMOD_RESAMPLE=OFF -DMOD_RTAUDIO=OFF -DMOD_RUBBERBAND=OFF \
    -DMOD_RNNOISE=OFF -DMOD_SDL1=OFF -DMOD_SDL2=OFF -DMOD_SOX=OFF -DMOD_SPATIALAUDIO=OFF -DMOD_VIDSTAB=OFF \
    -DMOD_XINE=OFF > "$w/mlt-cmake.log" || { tail -c 3000 "$w/mlt-cmake.log" >&2; render_fail "MLT 7.42.0 does not configure"; }
  cmake --build "$w/mlt/build" -j"$jobs" > "$w/mlt-build.log" || { tail -c 3000 "$w/mlt-build.log" >&2; render_fail "MLT 7.42.0 does not build"; }
  cmake --install "$w/mlt/build" > /dev/null
  mkdir -p /opt/tools/mlt/share/licenses/mlt
  install -m 644 "$w/mlt/COPYING" "$w/mlt/GPL" /opt/tools/mlt/share/licenses/mlt/
  ln -sfn /opt/tools/mlt/bin/melt /opt/tools/bin/melt
  ver="$(/opt/tools/bin/melt -version 2>&1)"
  grep -q '7\.42\.0' <<<"$ver" || render_fail "melt reports ${ver:0:200}"
  render_record_binary mlt 7.42.0 "LGPL-2.1-or-later AND GPL-2.0-or-later" "$mlt_url" /opt/tools/mlt/bin/melt

  # ImageMagick 7.1.2-36 from its tag (no source checksum is published: the tag must point at the measured commit).
  # No Ghostscript (AGPL), no LibRaw, no X, no JBIG coder (JBIG-KIT is GPL-2.0); delegates are locked off by policy.xml.
  # Ubuntu's libtiff6 still depends on libjbig0, so the TIFF coder loads it indirectly, as the base image's libvips
  # does: flagged in the notices.
  git clone --quiet --depth 1 --branch 7.1.2-36 https://github.com/ImageMagick/ImageMagick.git "$w/im"
  [ "$(git -C "$w/im" rev-parse HEAD)" = "$im_commit" ] || render_fail "ImageMagick tag 7.1.2-36 is not commit $im_commit"
  rm -rf /opt/tools/imagemagick
  ( cd "$w/im" && ./configure --prefix=/opt/tools/imagemagick --disable-static --enable-shared --with-modules --disable-docs \
      --without-gslib --without-x --without-perl --without-magick-plus-plus --without-raw --without-lqr --without-djvu \
      --without-fftw --without-wmf --without-openexr --without-jxl --without-pango --without-rsvg --without-dps --without-jbig \
      --with-heic --with-webp --with-jpeg --with-png --with-tiff --with-lcms --with-freetype --with-fontconfig --with-xml \
      LDFLAGS="-Wl,-rpath,/opt/tools/imagemagick/lib" > "$w/im-configure.log" \
    && make -j"$jobs" > "$w/im-make.log" && make install > /dev/null ) \
    || { tail -c 3000 "$w/im-configure.log" "$w/im-make.log" >&2 2>/dev/null; render_fail "ImageMagick 7.1.2-36 does not build"; }
  cat > "$(ls -d /opt/tools/imagemagick/etc/ImageMagick-7)/policy.xml" <<'XML'
<policymap>
  <policy domain="resource" name="memory" value="1GiB"/>
  <policy domain="resource" name="map" value="2GiB"/>
  <policy domain="resource" name="disk" value="4GiB"/>
  <policy domain="resource" name="time" value="120"/>
  <policy domain="resource" name="width" value="16KP"/>
  <policy domain="resource" name="height" value="16KP"/>
  <policy domain="delegate" rights="none" pattern="*"/>
  <policy domain="coder" rights="none" pattern="{PS,PS2,PS3,EPS,EPI,EPSI,EPSF,PDF,XPS,MVG,MSL,URL,HTTP,HTTPS,FTP,TEXT,SHOW,WIN,PLT}"/>
  <policy domain="path" rights="none" pattern="@*"/>
</policymap>
XML
  mkdir -p /opt/tools/imagemagick/share/licenses/imagemagick
  install -m 644 "$w/im/LICENSE" "$w/im/NOTICE" /opt/tools/imagemagick/share/licenses/imagemagick/
  ln -sfn /opt/tools/imagemagick/bin/magick /opt/tools/bin/magick
  ver="$(/opt/tools/bin/magick -version 2>&1)"
  grep -q '7\.1\.2-36' <<<"$ver" || render_fail "magick reports ${ver:0:200}"
  render_record_binary imagemagick 7.1.2-36 ImageMagick "git+https://github.com/ImageMagick/ImageMagick@$im_commit" /opt/tools/imagemagick/bin/magick

  # Purge what the window added, except the packages that own a library the built files load (libltdl7, say): a
  # runtime library added here stays, a build-only package goes. The encoder gate below covers what stays.
  added="$(dpkg-query -W -f='${db:Status-Abbrev}${Package}\n' | sed -n 's/^ii *//p' | LC_ALL=C sort -u | LC_ALL=C comm -13 <(printf '%s\n' "$before") -)"
  keep="$(find /opt/tools/mlt /opt/tools/imagemagick -type f -exec ldd {} + 2>/dev/null | awk '$2 == "=>" && $3 ~ /^\// {print $3}' \
          | xargs -r readlink -f | sed 'p; s#^/usr##' | xargs -r dpkg -S 2>/dev/null | cut -d: -f1 | LC_ALL=C sort -u)" || true
  purge="$(LC_ALL=C comm -23 <(printf '%s\n' "$added") <(printf '%s\n' "$keep") | tr '\n' ' ')"
  echo "wave2 cli_tools: purging the build-only packages: ${purge:-none}"
  # shellcheck disable=SC2086  # one package name per word
  [ -z "${purge// /}" ] || apt-get purge -y $purge > "$w/purge.log" || { tail -c 2000 "$w/purge.log" >&2; render_fail "could not purge the build-only packages: $purge"; }
  # The open FFmpeg's gate again, after the purge: no package that is or carries an H.264/HEVC encoder. Each gate
  # captures its matches and tests them, so a failing or cut-short pipe can never read as a pass.
  bad="$(dpkg-query -W -f='${db:Status-Abbrev}${Package}\n' | sed -n 's/^ii *//p' \
    | grep -Ei '^(libx264|libx265|x264|x265|libopenh264|openh264|libavcodec|ffmpeg|libheif-plugin-x265|libkvazaar|gstreamer1.0-plugins-ugly)' || true)"
  [ -z "$bad" ] || render_fail "wave2 cli_tools left packages that carry an H.264/HEVC encoder: $bad"
  # The built libraries and modules link only LGPL or permissive libraries (none names a GPL library directly), and
  # after the purge every one of them, melt and magick still finds its libraries.
  while read -r lib; do
    bad="$(readelf -d "$lib" | grep -E 'NEEDED.*\[(libjbig|libfftw3|libreadline|libx26[45]|libfluidsynth)' || true)"
    [ -z "$bad" ] || render_fail "$lib links a GPL library directly: $bad"
    bad="$(ldd "$lib" | grep 'not found' || true)"
    [ -z "$bad" ] || render_fail "$lib misses a library after the purge: $(head -n 3 <<<"$bad")"
  done < <(find /opt/tools/mlt /opt/tools/imagemagick -type f \( -name '*.so' -o -name '*.so.*' \); echo /opt/tools/mlt/bin/melt; echo /opt/tools/imagemagick/bin/magick)
  rm -rf "$w"
}

wave2_cli_tools_check() {
  echo "== wave two, cli_tools: one offline task per tool, as uid 1000 with the worker's HOME"
  declare -F light_run >/dev/null || render_fail "wave2 cli_tools' checks need the light set's light_run (RENDER_LIGHT_SET=1)"
  local dir=/tmp/lightcheck/wave2-cli_tools tool
  rm -rf "$dir" && mkdir -p "$dir"
  # Xvfb, run by uid 1000, needs the shared socket folder to exist with the sticky bit.
  mkdir -p /tmp/.X11-unix && chmod 1777 /tmp/.X11-unix
  cat > "$dir/check.py" <<'PY'
import glob, hashlib, json, math, os, shutil, struct, subprocess, sys, wave
import xml.etree.ElementTree as ET
import numpy as np

TOOL = sys.argv[1]
FF = ["/usr/bin/ffmpeg", "-nostdin", "-loglevel", "error", "-y"]


def run(*cmd, **kw):
    return subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)


def fail(msg):
    sys.exit(f"{TOOL}: {msg}")


def must(p, what):
    if p.returncode:
        fail(f"{what} exited {p.returncode}: {(p.stderr or p.stdout)[-600:]}")
    return p


def done(**report):
    print(json.dumps({"wave2": "cli_tools", "tool": TOOL, **report}), flush=True)


def vp9_opus_mp4(path, secs, size="1280x720"):
    must(run(*FF, "-f", "lavfi", "-i", f"testsrc2=s={size}:r=30:d={secs}", "-f", "lavfi", "-i", f"sine=f=440:d={secs}",
             "-c:v", "libvpx-vp9", "-deadline", "realtime", "-cpu-used", "8", "-g", "30", "-b:v", "2M",
             "-c:a", "libopus", "-b:a", "96k", "-shortest", path), "ffmpeg (VP9/Opus input)")


GD_LOOP = """extends SceneTree
func _init():
    var s := 0.0
    for i in 2000000:
        s += sin(i * 0.001)
    print("SUM ", s)
    quit()
"""

GODOT_PROJECT = """config_version=5

[application]
config/name="check"
run/main_scene="res://main.tscn"

[display]
window/size/viewport_width=1280
window/size/viewport_height=720

[rendering]
renderer/rendering_method="gl_compatibility"
renderer/rendering_method.mobile="gl_compatibility"
"""

GODOT_SCENE = """[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://main.gd" id="1"]

[node name="Main" type="Node3D"]
script = ExtResource("1")
"""

GODOT_SCRIPT = """extends Node3D
var box: MeshInstance3D
var ring: Array = []
func _ready():
    var cam := Camera3D.new()
    add_child(cam)
    cam.position = Vector3(0, 2.0, 6.0)
    cam.look_at(Vector3.ZERO)
    var sun := DirectionalLight3D.new()
    sun.rotation_degrees = Vector3(-45, 30, 0)
    sun.shadow_enabled = true
    add_child(sun)
    box = MeshInstance3D.new()
    box.mesh = BoxMesh.new()
    var mat := StandardMaterial3D.new()
    mat.albedo_color = Color(0.9, 0.4, 0.1)
    box.material_override = mat
    add_child(box)
    for i in 24:
        var s := MeshInstance3D.new()
        var sm := SphereMesh.new()
        sm.radius = 0.2
        sm.height = 0.4
        s.mesh = sm
        var m := StandardMaterial3D.new()
        m.albedo_color = Color.from_hsv(i / 24.0, 0.8, 1.0)
        s.material_override = m
        add_child(s)
        ring.append(s)
var t := 0.0
func _process(delta):
    t += delta
    box.rotate_y(delta * 1.5)
    box.rotate_x(delta * 0.7)
    for i in ring.size():
        var a := t + i * TAU / ring.size()
        ring[i].position = Vector3(cos(a) * 2.5, sin(a * 2.0) * 0.5, sin(a) * 2.5)
"""


def godot():
    # A 2M-step GDScript loop, headless; the sum is the same on both architectures.
    open("bench.gd", "w").write(GD_LOOP)
    ver = run("godot", "--headless", "--version").stdout.strip().splitlines()[-1:]
    p = must(run("godot", "--headless", "--script", "bench.gd"), "godot --script")
    line = [x for x in p.stdout.splitlines() if x.startswith("SUM ")]
    if not line or abs(float(line[0].split()[1]) - 1366.99441539) > 1e-3:
        fail(f"GDScript loop printed {line or p.stdout[-200:]}")
    done(version=ver[0] if ver else "?", sum=line[0].split()[1])


def godot_movie_maker():
    # 60 frames of a lit 3D scene through Movie Maker under Xvfb (Compatibility renderer on Mesa): PNGs and a WAV.
    os.makedirs("proj")
    os.makedirs("frames")
    for name, text in (("project.godot", GODOT_PROJECT), ("main.tscn", GODOT_SCENE), ("main.gd", GODOT_SCRIPT)):
        open(os.path.join("proj", name), "w").write(text)
    run("godot", "--headless", "--path", "proj", "--import", timeout=300)
    n = 60
    p = run("xvfb-run", "-a", "-s", "-screen 0 1280x720x24", "godot", "--path", "proj", "--rendering-driver", "opengl3",
            "--resolution", "1280x720", "--write-movie", os.path.abspath("frames/f.png"), "--fixed-fps", "30", "--quit-after", n,
            timeout=900)  # an absolute path: Godot reads a relative one against the project folder
    pngs, wavs = sorted(glob.glob("frames/f*.png")), glob.glob("frames/f*.wav")
    text = p.stdout + p.stderr
    if p.returncode or len(pngs) < n - 2:
        fail(f"rc {p.returncode}, {len(pngs)} PNGs: {text[-500:]}")
    distinct = len({hashlib.sha256(open(f, "rb").read()).hexdigest() for f in pngs})
    smallest = min(os.path.getsize(f) for f in pngs)
    if distinct < len(pngs) // 2 or smallest < 4000:
        fail(f"frames look blank or static: {distinct} distinct of {len(pngs)}, smallest {smallest} B")
    if not wavs:
        fail("Movie Maker wrote no WAV beside the PNGs")
    with wave.open(wavs[0], "rb") as w:
        wav_s = w.getnframes() / w.getframerate()
    if abs(wav_s - len(pngs) / 30) > 0.2:
        fail(f"WAV {wav_s} s for {len(pngs)} frames at 30 fps")
    gl = [x.strip() for x in text.splitlines() if "OpenGL API" in x][:1]
    done(frames=len(pngs), distinct=distinct, wav_s=wav_s, gl=gl[0] if gl else None)


def assimp():
    # As measured: a torus OBJ to GLB and Collada, the light set's sphere.glb to OBJ, and info on sphere.glb (the
    # measurement read 32512 faces on both architectures; this asserts only that info reads some).
    seg, sphere = 160, "/tmp/lightcheck/sphere.glb"
    with open("torus.obj", "w") as f:
        for i in range(seg):
            u = 2 * math.pi * i / seg
            for j in range(seg):
                v = 2 * math.pi * j / seg
                r = 1.0 + 0.35 * math.cos(v)
                f.write(f"v {r * math.cos(u):.6f} {0.35 * math.sin(v):.6f} {r * math.sin(u):.6f}\n")
        for i in range(seg):
            for j in range(seg):
                a, b = i * seg + j + 1, ((i + 1) % seg) * seg + j + 1
                c, d = ((i + 1) % seg) * seg + (j + 1) % seg + 1, i * seg + (j + 1) % seg + 1
                f.write(f"f {a} {b} {c}\nf {a} {c} {d}\n")
    for src, dst, fmt in (("torus.obj", "torus.glb", "glb2"), (sphere, "sphere.obj", "obj"), ("torus.obj", "torus.dae", "collada")):
        must(run("assimp", "export", src, dst, "-f" + fmt), f"assimp export {src} -> {fmt}")
        if not os.path.getsize(dst):
            fail(f"{dst} is empty")
    info = must(run("assimp", "info", sphere), "assimp info")
    faces = [x.split()[-1] for x in info.stdout.splitlines() if x.strip().startswith("Faces")][:1]
    if not faces or not faces[0].isdigit() or int(faces[0]) <= 0:
        fail(f"assimp info on sphere.glb reports faces {faces}")
    valid = None
    if shutil.which("gltf-transform"):
        must(run("gltf-transform", "validate", "torus.glb"), "gltf-transform validate on assimp's GLB")
        valid = True
    done(faces=int(faces[0]), glb_bytes=os.path.getsize("torus.glb"), gltf_validate=valid)


def shaka_packager():
    # 10 s of VP9/Opus in MP4 to DASH (two representations) and to HLS.
    vp9_opus_mp4("in.mp4", 10)
    must(run("packager", "in=in.mp4,stream=video,output=v.mp4", "in=in.mp4,stream=audio,output=a.mp4",
             "--mpd_output", "m.mpd"), "packager (DASH)")
    reps = [e for e in ET.parse("m.mpd").iter() if e.tag.endswith("Representation")]
    if len(reps) != 2:
        fail(f"the MPD has {len(reps)} representations, expected 2")
    must(run("packager", "in=in.mp4,stream=video,output=hv.mp4,playlist_name=v.m3u8",
             "in=in.mp4,stream=audio,output=ha.mp4,playlist_name=a.m3u8", "--hls_master_playlist_output", "m.m3u8"), "packager (HLS)")
    if "#EXTM3U" not in open("m.m3u8").read():
        fail("m.m3u8 is not an HLS playlist")
    done(version=run("packager", "--version").stdout.strip()[:60], representations=len(reps), hls=True)


def mediainfo():
    # Four containers at two sizes; MediaInfo's JSON must name each file's container and its video width.
    specs = [("webm", ["-c:v", "libvpx-vp9", "-deadline", "realtime", "-cpu-used", "8", "-c:a", "libopus"]),
             ("mp4", ["-c:v", "libvpx-vp9", "-deadline", "realtime", "-cpu-used", "8", "-c:a", "libopus"]),
             ("mkv", ["-c:v", "ffv1", "-c:a", "flac"]), ("ogg", ["-vn", "-c:a", "libvorbis"])]
    seen = []
    for k in range(2):
        w, h = 320 + 64 * k, 240 + 36 * k
        for ext, codec in specs:
            path = f"clip{k}.{ext}"
            must(run(*FF, "-f", "lavfi", "-i", f"testsrc2=s={w}x{h}:r=25:d=2", "-f", "lavfi", "-i", "sine=f=330:d=2",
                     *codec, "-shortest", path), f"ffmpeg {ext}")
            tracks = json.loads(must(run("mediainfo", "--Output=JSON", path), f"mediainfo {path}").stdout)["media"]["track"]
            vid = [t for t in tracks if t.get("@type") == "Video"]
            if ext != "ogg" and (not vid or int(vid[0].get("Width", 0)) != w):
                fail(f"{path}: width {vid[0].get('Width') if vid else 'none'}, made {w}")
            seen.append(tracks[0].get("Format"))
    ver = run("mediainfo", "--Version").stdout.strip().splitlines()[-1:]
    done(version=ver[0] if ver else "?", files=len(seen), formats=sorted(set(map(str, seen))))


CSD = """<CsoundSynthesizer>
<CsOptions>
</CsOptions>
<CsInstruments>
sr = 48000
ksmps = 32
nchnls = 2
0dbfs = 1
instr 1
  kmod oscili 800, 0.5
  a1 vco2 0.2, p4
  a2 moogladder a1, 1200 + kmod, 0.4
  outs a2, a2
endin
</CsInstruments>
<CsScore>
i 1 0 10 220
i 1 0 10 330
i 1 0 10 440
</CsScore>
</CsoundSynthesizer>
"""


def csound():
    # Three vco2 voices through a Moog ladder filter, 10 s at 48 kHz stereo.
    open("pad.csd", "w").write(CSD)
    must(run("csound", "-d", "-W", "-o", "pad.wav", "pad.csd"), "csound")
    with wave.open("pad.wav", "rb") as w:
        secs, ch = w.getnframes() / w.getframerate(), w.getnchannels()
    if abs(secs - 10) > 0.1 or ch != 2:
        fail(f"pad.wav is {secs:.2f} s with {ch} channels, expected 10 s stereo")
    done(seconds=round(secs, 3), channels=ch)


def osc_str(s):
    b = s.encode() + b"\0"
    return b + b"\0" * (-len(b) % 4)


def osc_msg(addr, *args):
    tags, data = ",", b""
    for a in args:
        if isinstance(a, bytes):
            tags += "b"
            data += struct.pack(">i", len(a)) + a + b"\0" * (-len(a) % 4)
        elif isinstance(a, float):
            tags += "f"
            data += struct.pack(">f", a)
        elif isinstance(a, int):
            tags += "i"
            data += struct.pack(">i", a)
        else:
            tags += "s"
            data += osc_str(a)
    return osc_str(addr) + osc_str(tags) + data


def osc_bundle(t, msgs):
    body = b"#bundle\0" + struct.pack(">Q", int(t * 2 ** 32))
    for m in msgs:
        body += struct.pack(">i", len(m)) + m
    return struct.pack(">i", len(body)) + body


def synthdef():
    # SynthDef file v2, written by hand (no sclang): Out.ar(0, SinOsc.ar(freq) * amp ! 2)
    pstr = lambda s: bytes([len(s)]) + s.encode()
    ugens = [("Control", 1, [], [1, 1], 0), ("SinOsc", 2, [(0, 0), (-1, 0)], [2], 0),
             ("BinaryOpUGen", 2, [(1, 0), (0, 1)], [2], 2), ("Out", 2, [(-1, 0), (2, 0), (2, 0)], [], 0)]
    b = b"SCgf" + struct.pack(">iH", 2, 1) + pstr("check_sine")
    b += struct.pack(">i", 1) + struct.pack(">f", 0.0)
    b += struct.pack(">i", 2) + struct.pack(">ff", 440.0, 0.01)
    b += struct.pack(">i", 2) + pstr("freq") + struct.pack(">i", 0) + pstr("amp") + struct.pack(">i", 1)
    b += struct.pack(">i", len(ugens))
    for cls, rate, ins, outs, special in ugens:
        b += pstr(cls) + struct.pack(">biih", rate, len(ins), len(outs), special)
        b += b"".join(struct.pack(">ii", u, o) for u, o in ins) + b"".join(struct.pack(">b", r) for r in outs)
    return b + struct.pack(">h", 0)


def supercollider_scsynth():
    # A 20 s NRT render of 48 sine voices from an OSC score; the loudest voice, 440 Hz, must be the FFT peak.
    secs, start = 20.0, 0.05
    voices = [(440.0, 0.2)] + [(500.0 + 37.0 * k, 0.01) for k in range(47)]
    notes = [osc_msg("/s_new", "check_sine", 1000 + i, 0, 0, "freq", f, "amp", a) for i, (f, a) in enumerate(voices)]
    open("score.osc", "wb").write(osc_bundle(0.0, [osc_msg("/d_recv", synthdef())]) + osc_bundle(start, notes)
                                  + osc_bundle(start + secs, [osc_msg("/c_set", 0, 0)]))
    must(run("scsynth", "-o", "2", "-N", "score.osc", "_", "nrt.wav", "48000", "WAV", "int16"), "scsynth -N")
    with wave.open("nrt.wav", "rb") as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        x = np.frombuffer(w.readframes(n), dtype="<i2").reshape(-1, ch)[:, 0].astype(np.float64)
    win = x[sr * 5: sr * 6]
    if len(win) < sr or not np.any(win):
        fail(f"{n} frames at {sr} Hz, {ch} channels: no sound in 5-6 s")
    peak = float(np.argmax(np.abs(np.fft.rfft(win * np.hanning(len(win))))) * sr / len(win))
    if abs(peak - 440.0) > 2.0:
        fail(f"FFT peak {peak:.1f} Hz, expected 440 Hz")
    done(voices=len(voices), seconds=round(n / sr, 2), peak_hz=round(peak, 1))


def mlt():
    # Two 2 s colour clips with a 1 s luma dissolve, written to an MLT XML timeline, rendered from it to FFV1.
    q = run("melt", "-query", "producers")
    if "avformat" not in q.stdout or "xml" not in q.stdout:
        fail("melt -query producers lacks avformat or xml: " + (q.stdout + q.stderr)[-400:])
    must(run("melt", "-profile", "atsc_720p_25", "colour:red", "out=49", "colour:blue", "out=49", "-mix", "25", "-mixer", "luma",
             "-consumer", "xml:cut.mlt"), "melt -consumer xml")
    must(run("melt", "cut.mlt", "-consumer", "avformat:cut.mkv", "vcodec=ffv1", "an=1", "real_time=0"), "melt render")
    st = json.loads(must(run("/usr/bin/ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                             "stream=nb_read_frames,width,height", "-of", "json", "cut.mkv"), "ffprobe").stdout)["streams"][0]
    frames = int(st["nb_read_frames"])
    if abs(frames - 75) > 2 or (st["width"], st["height"]) != (1280, 720):
        fail(f"{frames} frames {st['width']}x{st['height']}, expected 75 at 1280x720 (50 + 50 - 25 mixed)")
    done(frames=frames, size=f"{st['width']}x{st['height']}")


def imagemagick():
    # Five operations on a 1080p plate (WebP, blur, 4K JPEG, grey TIFF, AVIF), and PostScript refused by the policy.
    v = must(run("magick", "-version"), "magick -version").stdout
    must(run("magick", "-size", "1920x1080", "gradient:#102030-#f0c020", "-swirl", "120", "-noise", "3", "plate.png"), "magick plate")
    ops = [["-resize", "50%", "-quality", "85", "half.webp"], ["-gaussian-blur", "0x3", "-unsharp", "0x1", "blur.png"],
           ["-resize", "3840x2160", "-quality", "90", "uhd.jpg"], ["-colorspace", "Gray", "-normalize", "gray.tif"],
           ["-resize", "50%", "half.avif"]]
    ok, failed = [], []
    for op in ops:
        r = run("magick", "plate.png", *op)
        (ok if r.returncode == 0 and os.path.getsize(op[-1]) else failed).append(op[-1])
    if len(ok) < 4:
        fail(f"operations failed: {failed}")
    open("x.ps", "w").write("%!PS\n/Helvetica findfont 20 scalefont setfont 72 72 moveto (x) show showpage\n")
    ps = run("magick", "x.ps", "ps.png")
    msg = (ps.stderr + ps.stdout).lower()
    if ps.returncode == 0 or not ("not authorized" in msg or "notauthorized" in msg or "security policy" in msg):
        fail(f"the locked policy did not refuse PostScript: rc {ps.returncode} {ps.stderr[-200:]}")
    delegates = [x for x in v.splitlines() if x.startswith("Delegates")][:1]
    done(version=v.splitlines()[0][:60], ok=ok, failed=failed, postscript="refused", delegates=delegates[0] if delegates else None)


{"godot": godot, "godot-movie-maker": godot_movie_maker, "assimp": assimp, "shaka-packager": shaka_packager,
 "mediainfo": mediainfo, "csound": csound, "supercollider-scsynth": supercollider_scsynth, "mlt": mlt,
 "imagemagick": imagemagick}[TOOL]()
PY
  chmod -R a+rwX "$dir"
  for tool in godot godot-movie-maker assimp shaka-packager mediainfo csound supercollider-scsynth mlt imagemagick; do
    mkdir -m 777 "$dir/$tool"
    # The tool venv's Python has numpy (scsynth's FFT check); the rest is the standard library.
    light_run "w2-$tool" "cd $dir/$tool && /opt/tools/venv/bin/python -I $dir/check.py $tool"
  done
}
