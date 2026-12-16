#!/usr/bin/env bash
# Debian 13's chromium-headless-shell, copied out of a debian:trixie-slim stage into /opt/tools/chromium for the
# Ubuntu 24.04 open image (images/Dockerfile; ported from the open package's docker/build/chromium.sh).
#
# Chrome for Testing (what `hyperframes browser ensure` fetches) has Cisco-format OpenH264 encoder code compiled in.
# Debian's build links OpenH264 as a shared library instead (libopenh264.so.8, two imported symbols), so this image
# ships a stub in its place (images/open/noopenh264.c) and never Debian's own libopenh264.
#
#   /opt/tools/chromium/chrome-headless-shell   the wrapper the image runs (images/open/chrome-headless-shell)
#   /opt/tools/chromium/app/                    /usr/lib/chromium: the binary, its .pak files, ICU data, locales and
#                                               SwiftShader (the Vulkan validation layer and mock ICD left out)
#   /opt/tools/chromium/lib/                    every library those files load except glibc's own, and the stub
#   /opt/tools/chromium/share/licenses/         each copied package's Debian copyright file, LIBRARIES.txt
set -Eeuo pipefail
export DEBIAN_FRONTEND=noninteractive
fail() { echo "FAIL: $*" >&2; exit 1; }

D=/opt/tools/chromium
APP=$D/app
BIN=$APP/chromium-headless-shell
# The newest GLIBC symbol version the Ubuntu 24.04 image's glibc (2.39) provides.
GLIBC_MAX=2.39

apt-get update -y
apt-get install -y --no-install-recommends chromium-headless-shell gcc libc6-dev binutils
dpkg-query -W -f='${Package} ${Version}\n' chromium-headless-shell chromium-common

echo "== the app"
mkdir -p "$D/lib" "$D/share/licenses"
cp -a /usr/lib/chromium "$APP"
rm -f "$APP"/libVkLayer_khronos_validation.so* "$APP"/libVkICD_mock_icd.so*
install -m 755 /build/chrome-headless-shell "$D/chrome-headless-shell"

echo "== the stub libopenh264.so.8"
gcc -shared -fPIC -O2 -Wall -Werror -Wl,-soname,libopenh264.so.8 -o "$D/lib/libopenh264.so.8" /build/noopenh264.c
strip --strip-unneeded "$D/lib/libopenh264.so.8"
# Every OpenH264 symbol Chrome imports must be one the stub defines, or Chrome would not start.
# objdump -T's flag column has a varying number of words, so match the section name, not a field number.
objdump -T "$BIN" | grep -F '*UND*' | awk '$NF ~ /^Wels/ {print $NF}' | sort -u > /tmp/wels-imports.txt
objdump -T "$D/lib/libopenh264.so.8" | grep -F ' .text' | awk '{print $NF}' | sort -u > /tmp/wels-stub.txt
echo "Chrome imports from OpenH264: $(tr '\n' ' ' < /tmp/wels-imports.txt)"
[ -s /tmp/wels-imports.txt ] || fail "Chrome imports nothing from OpenH264: has the package changed how it links?"
MISSING="$(comm -23 /tmp/wels-imports.txt /tmp/wels-stub.txt | tr '\n' ' ')"
[ -z "$MISSING" ] || fail "the stub lacks $MISSING"
# Into a file, then grep: under pipefail, `readelf ... | grep -q` fails when grep stops reading early (SIGPIPE).
readelf -d "$BIN" > /tmp/dyn.txt
grep -q 'NEEDED.*\[libopenh264.so.8\]' /tmp/dyn.txt || fail "Chrome does not name libopenh264.so.8"

echo "== the libraries"
# What every ELF file in the app loads, and NSS's own modules (libsoftokn3, libfreeblpriv3, libnssckbi, ...), which
# libnss3 dlopen()s from its own directory at run time, except glibc's own libraries, which the Ubuntu image
# supplies. Never Debian's libopenh264.
ELFS=()
while IFS= read -r f; do
  if [ "$(head -c 4 "$f" | od -An -tx1 | tr -d ' \n')" = 7f454c46 ]; then ELFS+=("$f"); fi
done < <(find "$APP" -type f)
NSS_MODULES=()
while IFS= read -r f; do
  if [ -f "$f" ]; then NSS_MODULES+=("$f"); ELFS+=("$f"); fi
done < <(dpkg -L libnss3 | grep -E '/lib[a-z0-9]+\.so$')
for lib in $(ldd "${ELFS[@]}" 2>/dev/null | awk '/=> \// {print $3}' | sort -u); do
  case "$(basename "$lib")" in
    libc.so.*|libm.so.*|libpthread.so.*|libdl.so.*|librt.so.*|libresolv.so.*|libutil.so.*|ld-linux*|libmvec.so.*) ;;
    libopenh264.so.*) ;;
    *) cp -L "$lib" "$D/lib/" ;;
  esac
done
for f in "${NSS_MODULES[@]}"; do cp -L "$f" "$D/lib/"; done
ls "$D/lib"
if ls "$D/lib" | grep -Eiq 'x264|x265|kvazaar'; then fail "an H.264/HEVC encoder library was copied"; fi
[ "$(ls "$D"/lib/libopenh264* | tr '\n' ' ')" = "$D/lib/libopenh264.so.8 " ] || fail "an OpenH264 library other than the stub was copied"

echo "== Chrome starts on the copied libraries, with the stub"
LD_LIBRARY_PATH="$D/lib" ldd "$BIN" > /tmp/ldd.txt 2>&1 || { cat /tmp/ldd.txt; fail "ldd failed"; }
grep -q "libopenh264.so.8 => $D/lib/libopenh264.so.8" /tmp/ldd.txt || { cat /tmp/ldd.txt; fail "Chrome does not resolve the stub"; }
"$D/chrome-headless-shell" --version

echo "== no copied file needs a glibc newer than Ubuntu 24.04's ($GLIBC_MAX)"
for f in "${ELFS[@]}" "$D"/lib/*.so*; do
  [ -f "$f" ] || continue
  need="$(objdump -T "$f" 2>/dev/null | grep -F '*UND*' | grep -o 'GLIBC_2\.[0-9]*' | sort -Vu | tail -n 1 || true)"
  if [ -n "$need" ] && [ "$(printf '%s\n%s\n' "${need#GLIBC_}" "$GLIBC_MAX" | sort -V | tail -n 1)" != "$GLIBC_MAX" ]; then
    fail "$f needs $need"
  fi
done

echo "== no encoder code in the tree"
if grep -rlas -e 'WelsEnc' -e 'H.264/MPEG-4 AVC codec - Copy' -e 'H.265/HEVC codec - Copy' "$D"; then
  fail "the files above carry H.264/HEVC encoder code"
fi

echo "== the licence notices: each copied package's Debian copyright file"
copyright() {  # copyright PACKAGE: its copyright file under share/licenses
  [ -f "/usr/share/doc/$1/copyright" ] || fail "no copyright file for $1"
  mkdir -p "$D/share/licenses/$1"
  cp "/usr/share/doc/$1/copyright" "$D/share/licenses/$1/copyright"
}
for pkg in chromium-headless-shell chromium-common; do
  copyright "$pkg"
  echo "app $pkg $(dpkg-query -W -f='${Version}' "$pkg")" >> "$D/share/licenses/LIBRARIES.txt"
done
for lib in "$D"/lib/*.so*; do
  name="$(basename "$lib")"
  [ "$name" = libopenh264.so.8 ] && continue
  src="$(ldd "${ELFS[@]}" 2>/dev/null | awk -v n="$name" '$1 == n && $3 ~ /^\// {print $3; exit}')"
  [ -n "$src" ] || src="/usr/lib/$(gcc -dumpmachine)/$name"
  pkg="$(dpkg -S "$(readlink -f "$src")" 2>/dev/null | head -n 1 | cut -d: -f1 || true)"
  [ -n "$pkg" ] || pkg="$(dpkg -S "/$name" 2>/dev/null | head -n 1 | cut -d: -f1 || true)"
  [ -n "$pkg" ] || fail "no package owns $name"
  copyright "$pkg"
  echo "$name $pkg $(dpkg-query -W -f='${Version}' "$pkg")" >> "$D/share/licenses/LIBRARIES.txt"
done
mkdir -p "$D/share/licenses/noopenh264"
printf '%s\n' "libopenh264.so.8 here is the render engine's own stub (images/open/noopenh264.c), not OpenH264." \
  > "$D/share/licenses/noopenh264/README"
echo "architecture $(dpkg --print-architecture)" >> "$D/share/licenses/LIBRARIES.txt"
sort -u -o "$D/share/licenses/LIBRARIES.txt" "$D/share/licenses/LIBRARIES.txt"
cat "$D/share/licenses/LIBRARIES.txt"
du -sh "$APP" "$D/lib"
