# Wave three, v0.2.6 open toolpack (RENDER_WAVE2=1 / GCE CPU & OSS image):
# Permissively licensed (MIT / Apache-2.0) headless creative tools pinned by exact URL, bytes, and SHA-256:
#   - bonedry v0.2.0 (MIT): pure-Rust static headless rigging, kinematics & procedural animation CLI (/opt/tools/bin/bonedry)
#   - hypbr 83a0cb859a (MIT): 500-material seamless PBR atlas + procedural PBR synthesizer (/opt/tools/hypbr)
#   - partfit ca414f7208 (Apache-2.0): concept-guided multi-part 3D assembly & contact fitting (/opt/tools/partfit)
#   - walzer (walzerjs@0.2.0, MIT): headless JS/WASM programmatic audio/score synthesis (/opt/tools/walzer)
#   - ply2d@0.1.1 (MIT): zero-WebGL 2.5D pixel-art sprite-stacking browser lib (/opt/tools/vendor/ply2d)
#   - lumenshaders 3c54400025 (MIT): WebGL2 generative shader studio lib (/opt/tools/vendor/lumenshaders)
#   - handcraft af2c578e64 (MIT): 64 reusable 60fps hand animation GLB & retarget kit (/opt/tools/assets/handcraft)
#   - reverse-animate-anything 5aeda9f079 (MIT): universal 3D animation retargeting CLI (/opt/tools/reverse-animate-anything)

wave3_fetch() {
  local url="$1" dest="$2" want_bytes="$3" want_sha="$4"
  curl -fsSL --retry 3 --retry-delay 2 -o "$dest" "$url"
  local got_bytes got_sha
  got_bytes="$(stat -c %s "$dest")"
  got_sha="$(sha256sum "$dest" | awk '{print $1}')"
  [ "$got_bytes" = "$want_bytes" ] || { echo "wave3: $dest size $got_bytes != $want_bytes" >&2; exit 1; }
  [ "$got_sha" = "$want_sha" ] || { echo "wave3: $dest sha256 $got_sha != $want_sha" >&2; exit 1; }
}

wave3_v026_install() {
  echo "== wave3 v0.2.6: bonedry, hypbr, partfit, walzer, ply2d, lumenshaders, handcraft, reverse-animate-anything"
  local w=/tmp/wave3-v026
  rm -rf "$w" && mkdir -p "$w" /opt/tools/bin /opt/tools/vendor /opt/tools/assets

  # 1. bonedry (MIT, prebuilt static Rust binary for amd64 & arm64)
  local bd_url bd_bytes bd_sha
  case "${RENDER_ARCH:-amd64}" in
    amd64) bd_url="https://github.com/wrong-nebula/bonedry/releases/download/v0.2.0/bonedry-linux-x86_64.tar.gz" bd_bytes="1235257" bd_sha="bfde84eb3750ac05fd2ba50cca4dab8423e83b8ca3776bfcbca9ad2a5cafb1d1" ;;
    arm64) bd_url="https://github.com/wrong-nebula/bonedry/releases/download/v0.2.0/bonedry-linux-arm64.tar.gz" bd_bytes="1109880" bd_sha="717d7232d3433c2c97c7c461a1991b88b5af86584327fcb0359e628333e774ec" ;;
    *) echo "wave3: unsupported arch ${RENDER_ARCH:-}" >&2; exit 1 ;;
  esac
  wave3_fetch "$bd_url" "$w/bonedry.tar.gz" "$bd_bytes" "$bd_sha"
  mkdir -p "$w/bonedry" && tar -xzf "$w/bonedry.tar.gz" -C "$w/bonedry"
  local bd_bin
  bd_bin="$(find "$w/bonedry" -type f -name bonedry | head -n 1)"
  [ -n "$bd_bin" ] || { echo "wave3: bonedry binary not found in archive" >&2; exit 1; }
  install -m 0755 "$bd_bin" /opt/tools/bin/bonedry

  # 2. hypbr (MIT, isolated Python 3.12 venv)
  wave3_fetch "https://github.com/wrong-nebula/hypbr/archive/83a0cb859ad03324185632019402ba01ba31f242.tar.gz" "$w/hypbr.tar.gz" "81056528" "3e2b21958c0d52221f1d714dc8ad6ba8edff8b482234c43a932081f09b6d12db"
  mkdir -p "$w/hypbr" && tar -xzf "$w/hypbr.tar.gz" -C "$w/hypbr" --strip-components=1
  uv venv --python /usr/local/bin/python3 /opt/tools/hypbr
  uv pip install --python /opt/tools/hypbr/bin/python --no-cache "$w/hypbr"
  cp -a "$w/hypbr/LICENSE" /opt/tools/hypbr/LICENSE 2>/dev/null || true

  # 3. partfit (Apache-2.0, isolated Python 3.12 venv)
  wave3_fetch "https://github.com/weilueluo/partfit/archive/ca414f72081ddab1896b6ee3d477614252a30b66.tar.gz" "$w/partfit.tar.gz" "752960" "3ce286b421b1aba3e220fdd3f1c0cd988c691df5497bb4a267c57eabb7db3062"
  mkdir -p "$w/partfit" && tar -xzf "$w/partfit.tar.gz" -C "$w/partfit" --strip-components=1
  uv venv --python /usr/local/bin/python3 /opt/tools/partfit
  uv pip install --python /opt/tools/partfit/bin/python --no-cache "$w/partfit"
  cp -a "$w/partfit/LICENSE" /opt/tools/partfit/LICENSE 2>/dev/null || true

  # 4. walzer (walzerjs@0.2.0, MIT, npm tarball)
  wave3_fetch "https://registry.npmjs.org/walzerjs/-/walzerjs-0.2.0.tgz" "$w/walzerjs.tgz" "687708" "60f8f581128cbede2b4eac7c35416cb2a43b24519c5dab3b1e09122d4759e5bd"
  rm -rf /opt/tools/walzer && mkdir -p /opt/tools/walzer
  tar -xzf "$w/walzerjs.tgz" -C /opt/tools/walzer --strip-components=1

  # 5. ply2d@0.1.1 (MIT, npm tarball -> /opt/tools/vendor/ply2d)
  wave3_fetch "https://registry.npmjs.org/ply2d/-/ply2d-0.1.1.tgz" "$w/ply2d.tgz" "96308" "437af7abade12d157696e39e2658e5f095a87fb67fa3770e78922ac3800123b5"
  rm -rf /opt/tools/vendor/ply2d && mkdir -p /opt/tools/vendor/ply2d
  tar -xzf "$w/ply2d.tgz" -C /opt/tools/vendor/ply2d --strip-components=1

  # 6. lumenshaders (MIT, browser WebGL2 shader studio -> /opt/tools/vendor/lumenshaders)
  wave3_fetch "https://github.com/leonxlnx/lumenshaders/archive/3c544000253721f4da8be28c70e85ddb7911cb3f.tar.gz" "$w/lumenshaders.tar.gz" "8237001" "7696fe708e00d6060e3d9d0e6b7b8a1beff1f50d5e09047e65f950497340ada9"
  rm -rf /opt/tools/vendor/lumenshaders && mkdir -p /opt/tools/vendor/lumenshaders
  tar -xzf "$w/lumenshaders.tar.gz" -C /opt/tools/vendor/lumenshaders --strip-components=1

  # 7. handcraft (MIT, 64 60fps hand animations GLB + Blender/retarget assets -> /opt/tools/assets/handcraft)
  wave3_fetch "https://github.com/kevintngo/handcraft/archive/af2c578e6489afe88bf5dcc092a5da5cac11be68.tar.gz" "$w/handcraft.tar.gz" "94338657" "d73bdd16623ff4e352fbf209774fc0d353fb5157b413a69ea8afb3f2b0e54bf4"
  rm -rf /opt/tools/assets/handcraft && mkdir -p /opt/tools/assets/handcraft
  tar -xzf "$w/handcraft.tar.gz" -C /opt/tools/assets/handcraft --strip-components=1

  # 8. reverse-animate-anything (MIT, Node CLI engine -> /opt/tools/reverse-animate-anything)
  wave3_fetch "https://github.com/gamefxai/reverse-animate-anything/archive/5aeda9f079b69ca29a35e393e7db809dea974b2b.tar.gz" "$w/raa.tar.gz" "172925" "15b6395011b32a45476558305ade834f69a8dc68c3c6490b556c7e23c413e64e"
  rm -rf /opt/tools/reverse-animate-anything && mkdir -p /opt/tools/reverse-animate-anything
  tar -xzf "$w/raa.tar.gz" -C /opt/tools/reverse-animate-anything --strip-components=1
  if [ -f /opt/tools/reverse-animate-anything/package-lock.json ]; then
    (cd /opt/tools/reverse-animate-anything && npm ci --omit=dev --no-audit --no-fund)
  fi

  rm -rf "$w"
}

wave3_v026_check() {
  echo "== wave3 v0.2.6 check (as uid 1000)"
  su agent -s /bin/bash -c '/opt/tools/bin/bonedry --version'
  su agent -s /bin/bash -c '/opt/tools/hypbr/bin/python -c "import hypbr; print(1)"'
  su agent -s /bin/bash -c '/opt/tools/partfit/bin/python -c "import partfit; print(1)"'
  su agent -s /bin/bash -c 'test -f /opt/tools/walzer/package.json && test -f /opt/tools/vendor/ply2d/package.json && test -d /opt/tools/vendor/lumenshaders/js'
  su agent -s /bin/bash -c 'python3 -c "b=open(\"/opt/tools/assets/handcraft/library/hands.glb\",\"rb\").read(4); assert b==b\"glTF\", b; print(1)"'
  su agent -s /bin/bash -c 'test -f /opt/tools/reverse-animate-anything/package.json && /opt/tools/node/bin/node -e "const p=require(\"/opt/tools/reverse-animate-anything/package.json\"); console.log(p.version)"'
}
