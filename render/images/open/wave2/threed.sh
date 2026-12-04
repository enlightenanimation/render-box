# Wave two, 3D group: gltfpack, OpenUSD (usd-core), MVE with mvs-texturing's texrecon, and Kiln. Tools for scripts
# run by sandbox.run, with no engine operation of their own. render_cpu.sh sources this file after the light set
# (it uses light_fetch, light_hold, light_held, $LIGHT and, in the check, light_run and /tmp/lightcheck/sphere.glb).
# Its licence notes in images/licenses/ are copied by render_cpu.sh's licence loop; each check row lands in VERSIONS.wave2.
# Every pin is the one measured on GitHub's amd64 and arm64 runners on 2026-11-27 (measure-wave2 threed_recon and
# blender_addons); licences are in images/licenses/<name>/ and images/open/MANIFEST.json.

wave2_threed_install() {
  echo "== wave two, 3D: gltfpack, usd-core, MVE and texrecon, Kiln"
  local gltfpack_version=1.3.0 kiln_commit=48a65ab0b4bbfb956efb916e955be9d79c63b8a9
  local mve_commit=bf2279f161ba962072ecac85224c15e82bc5f52e tex_commit=f3374298ac959cb5afe47a14e4d35d2ac7fbdbb1
  local usd_wheel usd_bytes usd_sha usd_url src=/tmp/threed
  case "$RENDER_ARCH" in
    amd64) usd_wheel=usd_core-26.11-cp312-none-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl usd_bytes=28776103
           usd_sha=c412fa1d2a5dd0c7bc65484ffe34add8f3fc7b03510867e7e019bcaf06b76177
           usd_url=https://files.pythonhosted.org/packages/68/37/01c0d76d58fc95e24d786e8399cffe352eb147e8d41dea49a923fca9c961 ;;
    arm64) usd_wheel=usd_core-26.11-cp312-none-manylinux_2_27_aarch64.manylinux_2_28_aarch64.whl usd_bytes=27722662
           usd_sha=f546816f4a565731bb9e1e8c168b074cfb3c2f44131e18e8df926baeb52a2d5e
           usd_url=https://files.pythonhosted.org/packages/ba/96/1cb21601562c49172b5ea2cbef7311859e6f0169836e1b6dbbae497bbbab ;;
    *) render_fail "wave2 threed has no usd-core wheel for $RENDER_ARCH" ;;
  esac
  mkdir -p "$src" /tmp/light

  # OpenUSD's Python wheel into the graphics venv, by its PyPI sha256. It declares no dependency, so --no-deps moves
  # nothing and uv pip check must stay clean.
  light_fetch "$usd_url/$usd_wheel" "$src/$usd_wheel" "$usd_bytes" "$usd_sha"
  light_hold /opt/tools/gfx/bin/python /tmp/light/gfx-threed.held
  uv pip install --python /opt/tools/gfx/bin/python --no-deps "$src/$usd_wheel"
  light_held /opt/tools/gfx/bin/python /tmp/light/gfx-threed.held
  render_record_pip /opt/tools/gfx/bin/python usd-core LicenseRef-TOST-1.0

  # Source trees at a 40-hex commit (git checks every object against it): Kiln, MVE, and mvs-texturing with the three
  # libraries its elibs/CMakeLists.txt would otherwise clone unpinned at build time.
  # Three tries each, as web_libs fetches Bone-2D: one network hiccup should not end the build.
  local dir url commit try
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
kiln https://github.com/uilianks/kiln.git $kiln_commit
mve https://github.com/simonfuhrmann/mve.git $mve_commit
tex https://github.com/nmoehrle/mvs-texturing.git $tex_commit
tex/elibs/mve https://github.com/nmoehrle/mve.git 91c0f3fde0781399b2fe872d8e52e4899274a84a
tex/elibs/rayint https://github.com/nmoehrle/rayint.git b62c8905f6dd11a179128517e814e0e00f9bb809
tex/elibs/mapmap https://github.com/dthuerck/mapmap_cpu.git fa526e0963ca3e431a02aa7b9e87b85ba8a8e304
EOF

  # Two Node tools with the image's Node: gltfpack (meshoptimizer's WASM build, both architectures) in its own prefix,
  # and Kiln (assets as code: GLB and preview PNG) with its one dependency from its own package-lock.json.
  npm_config_before="$LIGHT_PIN_TIME" npm install --prefix /opt/tools/gltfpack "gltfpack@${gltfpack_version}" --omit=dev --no-audit --no-fund
  mkdir -p /opt/tools/kiln
  # the CLI, its sources, examples, agent docs and licence files; showcase/ and docs/media (about 50 MB) stay out
  (cd "$src/kiln" && cp -a bin src examples LICENSE NOTICE SKILL.md reference.md package.json package-lock.json /opt/tools/kiln/)
  npm ci --prefix /opt/tools/kiln --omit=dev --no-audit --no-fund
  python3 -I - "$LIGHT/open/wave2/threed-npm-tree.txt" "$RENDER_NODE_ARCH" <<'PY' || render_fail "the 3D npm trees are not images/open/wave2/threed-npm-tree.txt"
import json, os, sys
listing, arch = sys.argv[1:3]
want = {}
for line in open(listing):
    if line.strip() and not line.startswith("#"):
        prefix, pkg, _spdx, integrity, *only = line.split()
        if not only or only[0] == arch:
            want.setdefault(prefix, {})[pkg] = integrity
for prefix, pkgs in want.items():
    root = f"/opt/tools/{prefix}"
    lock = json.load(open(f"{root}/package-lock.json"))["packages"]
    got = {}
    for here, _dirs, files in os.walk(f"{root}/node_modules"):
        parent = os.path.dirname(here)
        if "package.json" in files and (os.path.basename(parent) == "node_modules"
                                        or (os.path.basename(parent).startswith("@") and os.path.basename(os.path.dirname(parent)) == "node_modules")):
            doc = json.load(open(os.path.join(here, "package.json")))
            got[f"{doc['name']}@{doc['version']}"] = lock.get(os.path.relpath(here, root), {}).get("integrity")
    if got != pkgs:
        sys.exit(f"{root}: installed {sorted(got.items())}, listed {sorted(pkgs.items())}")
    print(f"{root}: {len(got)} packages, as listed")
PY
  printf '#!/bin/sh\nexec /opt/tools/node/bin/node /opt/tools/gltfpack/node_modules/gltfpack/cli.js "$@"\n' > /opt/tools/bin/gltfpack
  printf '#!/bin/sh\nexec /opt/tools/node/bin/node /opt/tools/kiln/bin/kiln.js "$@"\n' > /opt/tools/bin/kiln
  chmod 755 /opt/tools/bin/gltfpack /opt/tools/bin/kiln
  render_record_binary gltfpack "$gltfpack_version" MIT "npm:gltfpack@${gltfpack_version}" /opt/tools/gltfpack/node_modules/gltfpack/package.json
  render_record_binary kiln "git ${kiln_commit}" MIT "git+https://github.com/uilianks/kiln@${kiln_commit}" /opt/tools/kiln/package.json
  # resvg-js 2.6.2 is recorded once, by web_libs (the same version from Vex's and Chirp's lockfiles).

  # MVE's programs and texrecon, built from source. The -dev packages are build-only and unpinned: each depends on its
  # runtime library at the version this image already holds, and Updates-pocket pins vanish from the archive. What they
  # add is purged after the build; libtbb12, the one runtime library the image lacked, stays.
  dpkg-query -W -f='${Package}\n' | LC_ALL=C sort > /tmp/light/apt-before-threed.txt
  apt_install libpng-dev libjpeg-dev libtiff-dev libtbb-dev libeigen3-dev
  dpkg-query -W -f='${Package}\n' | LC_ALL=C sort | comm -13 /tmp/light/apt-before-threed.txt - > /tmp/light/apt-threed.txt
  mkdir -p /opt/tools/mve/bin /opt/tools/mve/share/licenses
  xargs -r dpkg-query -W -f='${Package}=${Version}\n' < /tmp/light/apt-threed.txt > /opt/tools/mve/share/build-apt.txt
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
  apt-mark manual libtbb12 > /dev/null
  grep -- '-dev$' /tmp/light/apt-threed.txt | xargs -r apt-get purge -y > /dev/null
  dpkg-query -W -f='${Status}' libtbb12 | grep -q 'install ok installed' || render_fail "the purge of the MVE build packages removed libtbb12"
  local prog missing
  for prog in /opt/tools/mve/bin/*; do
    missing="$(ldd "$prog" | grep 'not found' || true)"   # captured: a grep -q cut short under pipefail reads as a pass
    [ -z "$missing" ] || render_fail "$prog misses a library: $(head -n 3 <<<"$missing")"
    ln -s "$prog" "/opt/tools/bin/${prog##*/}"
  done
  render_record_binary mve "git ${mve_commit}" "BSD-3-Clause AND BSD-2-Clause" "git+https://github.com/simonfuhrmann/mve@${mve_commit}" /opt/tools/mve/bin/sfmrecon
  render_record_binary mvs-texturing "git ${tex_commit}" "BSD-3-Clause AND BSD-2-Clause AND Zlib AND MPL-2.0" "git+https://github.com/nmoehrle/mvs-texturing@${tex_commit}" /opt/tools/mve/bin/texrecon
  render_record_binary libtbb12 "$(dpkg-query -W -f='${Version}' libtbb12)" Apache-2.0 "apt:libtbb12" "$(dpkg -L libtbb12 | grep -m 1 'libtbb\.so\.12')"
  rm -rf "$src"

  # The notes in images/licenses/ go beside each tool in render_cpu.sh's licence loop; these are the upstream files.
  grep -q '^MIT License' /opt/tools/kiln/LICENSE || render_fail "kiln's LICENSE at ${kiln_commit} is not the MIT licence"
  [ -s /opt/tools/gfx/lib/python3.12/site-packages/usd_core-26.11.dist-info/licenses/LICENSE.txt ] \
    || render_fail "usd-core's LICENSE.txt is not at the path MANIFEST.json names"
}

wave2_threed_check() {
  echo "== wave two, 3D: one small task per tool, as uid 1000"
  # The measurement's tasks, smaller where it timed a loop. Each script prints one JSON line; light_run fails the build.
  local dir=/tmp/lightcheck/wave2-threed
  mkdir -p "$dir"

  # gltfpack: meshopt-compress the light set's sphere; the result must declare EXT_meshopt_compression and validate.
  cat > "$dir/gltfpack.sh" <<'EOF'
set -euo pipefail
cd "$(mktemp -d)"
gltfpack -i /tmp/lightcheck/sphere.glb -o packed.glb -cc > gltfpack.log
gltf-transform validate packed.glb > validate.txt
python3 -I - "$(jq -r .version /opt/tools/gltfpack/node_modules/gltfpack/package.json)" <<'PY'
import json, os, struct, sys
data = open("packed.glb", "rb").read()
n, _kind = struct.unpack_from("<II", data, 12)
used = json.loads(data[20:20 + n]).get("extensionsUsed") or []
assert "EXT_meshopt_compression" in used, used
print(json.dumps({"wave2": "threed", "tool": "gltfpack", "version": sys.argv[1], "bytes_in": os.path.getsize("/tmp/lightcheck/sphere.glb"),
                  "bytes_out": os.path.getsize("packed.glb"), "extensions": used}))
PY
EOF

  # OpenUSD: 1000 animated prims authored as .usda and .usdc, packaged as .usdz, and all three read back.
  cat > "$dir/usd.py" <<'PY'
import importlib.metadata as md, json, os, tempfile
from pxr import Gf, Sdf, Usd, UsdGeom, UsdUtils
work, n = tempfile.mkdtemp(), 1000

def author(path):
    stage = Usd.Stage.CreateNew(path)
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.y)
    stage.SetStartTimeCode(1)
    stage.SetEndTimeCode(24)
    UsdGeom.Xform.Define(stage, "/World")
    for i in range(n):
        op = UsdGeom.Xform.Define(stage, f"/World/x{i}").AddTranslateOp()
        for fr in range(1, 25):
            op.Set(Gf.Vec3d(i * 0.1, fr * 0.05, 0.0), Usd.TimeCode(fr))
        UsdGeom.Sphere.Define(stage, f"/World/x{i}/s").GetRadiusAttr().Set(0.5)
    stage.GetRootLayer().Save()

usda, usdc, usdz = (os.path.join(work, f"stage.{e}") for e in ("usda", "usdc", "usdz"))
author(usda)
author(usdc)
assert UsdUtils.CreateNewUsdzPackage(Sdf.AssetPath(usdc), usdz), "CreateNewUsdzPackage returned False"
for path in (usda, usdc, usdz):
    stage = Usd.Stage.Open(path)
    prims = sum(1 for _ in stage.Traverse())
    samples = len(stage.GetPrimAtPath(f"/World/x{n - 1}").GetAttribute("xformOp:translate").GetTimeSamples())
    assert prims == 1 + 2 * n and samples == 24, (path, prims, samples)
version = ".".join(map(str, Usd.GetVersion()[1:]))
assert version == md.version("usd-core"), (version, md.version("usd-core"))
print(json.dumps({"wave2": "threed", "tool": "usd-core", "version": version, "prims": 1 + 2 * n,
                  "bytes": {os.path.splitext(p)[1][1:]: os.path.getsize(p) for p in (usda, usdc, usdz)}}))
PY

  # MVE and texrecon: 12 synthetic views of a textured cube on a textured ground (numpy and OpenCV of the tools venv),
  # then the whole pipeline: SfM with known intrinsics, depth maps, FSSR surface, clean, texture.
  cat > "$dir/mve.py" <<'PY'
import glob, json, os, re, subprocess, tempfile
import cv2
import numpy as np


def render_views(out_dir, n=12, w=640, h=480, f=560.0, step_deg=10.0, seed=7):
    rng = np.random.default_rng(seed)

    def texture(gain):
        t = cv2.resize(rng.integers(0, 256, (48, 48, 3), dtype=np.uint8), (512, 512), interpolation=cv2.INTER_NEAREST)
        for _ in range(40):
            col = tuple(int(x) for x in rng.integers(0, 256, 3))
            cv2.circle(t, (int(rng.integers(0, 512)), int(rng.integers(0, 512))), int(rng.integers(6, 40)), col, -1)
        return np.clip(t.astype(np.float32) * gain, 0, 255).astype(np.uint8)

    ground = (np.array([[-4, -4, -1], [4, -4, -1], [4, 4, -1], [-4, 4, -1]], float), np.array([0, 0, 1.0]), texture(0.8))
    faces = []
    for a in range(3):
        b, c = [k for k in range(3) if k != a]
        for s in (-1.0, 1.0):
            pts = []
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = [0.0, 0.0, 0.0]
                p[a], p[b], p[c] = s, u, v
                pts.append(p)
            normal = np.zeros(3)
            normal[a] = s
            faces.append((np.array(pts), normal, texture(0.7 + 0.1 * len(faces) / 2)))
    src = np.float32([[0, 0], [511, 0], [511, 511], [0, 511]])
    full = np.full((512, 512), 255, np.uint8)
    os.makedirs(out_dir, exist_ok=True)
    for i in range(n):
        th = np.radians(i * step_deg)
        C = np.array([6 * np.cos(th), 6 * np.sin(th), 3.0])
        fwd = -C / np.linalg.norm(C)
        right = np.cross(fwd, [0, 0, 1.0])
        right /= np.linalg.norm(right)
        R = np.stack([right, np.cross(fwd, right), fwd])
        t = -R @ C
        img = np.full((h, w, 3), 128, np.uint8)
        for k, (pts, normal, tex) in enumerate([ground] + faces):
            if k and float(normal @ (C - pts.mean(axis=0))) <= 0:
                continue                                    # back face of the cube
            cam = (R @ pts.T).T + t
            if (cam[:, 2] <= 0.1).any():
                continue
            dst = np.float32(np.stack([f * cam[:, 0] / cam[:, 2] + w / 2, f * cam[:, 1] / cam[:, 2] + h / 2], axis=1))
            H = cv2.getPerspectiveTransform(src, dst)
            mask = cv2.warpPerspective(full, H, (w, h)) > 127
            img[mask] = cv2.warpPerspective(tex, H, (w, h))[mask]
        cv2.imwrite(os.path.join(out_dir, f"view{i:03d}.png"), img)
    return f / max(w, h)


def ply_counts(path):
    head = open(path, "rb").read(4096).split(b"end_header")[0].decode(errors="replace")
    return {k: int(n) for k, n in re.findall(r"element (vertex|face) (\d+)", head)}


work = tempfile.mkdtemp()
fnorm = render_views(os.path.join(work, "images"))
scene = os.path.join(work, "scene")
steps = [
    ["makescene", "-i", "-c", f"{fnorm},0,0,0.5,0.5,1", os.path.join(work, "images"), scene],
    ["sfmrecon", "--intrinsics-from-views", scene],
    ["dmrecon", "-s1", scene],
    ["scene2pset", "-F1", scene, os.path.join(work, "pset.ply")],
    ["fssrecon", os.path.join(work, "pset.ply"), os.path.join(work, "surface.ply")],
    ["meshclean", "-t2", "-c200", "--delete-scale", "--delete-conf", os.path.join(work, "surface.ply"), os.path.join(work, "clean.ply")],
    ["texrecon", scene + "::undistorted", os.path.join(work, "clean.ply"), os.path.join(work, "textured")],
]
for argv in steps:
    p = subprocess.run(argv, capture_output=True, text=True, cwd=work)
    assert p.returncode == 0, (argv[0], p.returncode, (p.stderr or p.stdout)[-400:])
metas = [open(m).read() for m in glob.glob(os.path.join(scene, "views", "*", "meta.ini"))]
registered = sum(1 for m in metas if "focal_length" in m and "focal_length = 0\n" not in m)
clean = ply_counts(os.path.join(work, "clean.ply"))
atlases = glob.glob(os.path.join(work, "textured*.png"))
assert registered >= 10 and clean.get("face") and atlases and os.path.exists(os.path.join(work, "textured.obj")), (registered, clean, atlases)
print(json.dumps({"wave2": "threed", "tool": "mve-texrecon", "views_registered": registered, "views": 12, "clean_mesh": clean, "atlases": len(atlases)}))
PY

  # Kiln: build its basics example (model GLBs, a pack GLB and preview PNGs); every GLB validates, no preview is blank.
  cat > "$dir/kiln.sh" <<'EOF'
set -euo pipefail
cd "$(mktemp -d)"
cp /opt/tools/kiln/examples/basics.kx.js .
kiln build basics.kx.js --out out > build.log
shopt -s nullglob
models=(out/models/*.glb) previews=(out/_preview/*.png)
[ "${#models[@]}" -gt 0 ] && [ "${#previews[@]}" -gt 0 ] || { echo "kiln build wrote ${#models[@]} models, ${#previews[@]} previews" >&2; exit 1; }
for glb in "${models[@]}" out/*.glb; do gltf-transform validate "$glb" > /dev/null; done
/opt/tools/venv/bin/python -I - "${#models[@]}" "${previews[@]}" <<'PY'
import json, sys
from PIL import Image
fewest = min(len(Image.open(p).convert("RGB").getcolors(1 << 24)) for p in sys.argv[2:])
assert fewest >= 2, f"a preview has {fewest} colour"
print(json.dumps({"wave2": "threed", "tool": "kiln", "models": int(sys.argv[1]), "previews": len(sys.argv) - 2, "fewest_colours": fewest}))
PY
EOF

  chmod -R a+rX "$dir"
  light_run w2-gltfpack "bash $dir/gltfpack.sh"
  light_run w2-usd-core "/opt/tools/gfx/bin/python -I $dir/usd.py"
  light_run w2-mve-texrecon "/opt/tools/venv/bin/python -I $dir/mve.py"
  light_run w2-kiln "bash $dir/kiln.sh"
}
