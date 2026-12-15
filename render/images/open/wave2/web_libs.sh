# Wave two, group web_libs (RENDER_WAVE2=1, the open flavour): browser libraries for motion, 2D rigs, 3D, physics and
# sound, served to pages from /opt/tools/vendor, and three Node tools. Tools for scripts run by sandbox.run; no engine
# operation of its own. Every pin is what the wave-two measurement installed and checked on linux/amd64 and linux/arm64
# (2026-11-27). render_cpu.sh sources this file, calls wave2_web_libs_install after the light set and
# wave2_web_libs_check with the light set's checks; both use the light set's helpers (light_fetch, light_run, LIGHT,
# LIGHT_PIN_TIME), so the group needs RENDER_LIGHT_SET=1.
#
# The pattern: npm installs each library at its exact version into its own build folder, at the light set's instant;
# the installed tree must be the one images/open/wave2/web_libs-trees.txt lists; only the files
# images/open/wave2/web_libs-vendor.txt lists are copied to /opt/tools/vendor/<folder>/, each by its bytes and sha256,
# beside the licence texts of the tree it came from; then the build folders go. The Node tools keep their npm folder
# under /opt/tools, checked against the same tree list.

wave2_web_libs_install() {
  echo "== wave two, web_libs: browser libraries in /opt/tools/vendor and three Node tools (open)"
  declare -F light_fetch > /dev/null || render_fail "web_libs needs the light set's helpers (RENDER_LIGHT_SET=1)"
  local W=/tmp/wave2-web B=/tmp/wave2-web/build V=/opt/tools/vendor
  local trees="$LIGHT/open/wave2/web_libs-trees.txt" files="$LIGHT/open/wave2/web_libs-vendor.txt"
  local BONE2D_COMMIT=9e7ddb2f6e4fa4afae8427491c98197fea2e6312 try row key dest bytes sha src name version spdx source file commit
  rm -rf "$W"
  mkdir -p "$B" "$W/fixture"

  # tree ROOT LIST FOLDER ARCH: the npm packages under ROOT/node_modules are the list's FOLDER lines, name, version and
  # declared licence. licences ROOT OUT: the licence files of every runtime package there (types-only ones aside).
  # externals META: an esbuild metafile's bundle imports nothing from outside but "three".
  cat > "$W/wl.py" <<'PY'
import json, os, re, sys

def packages(root):
    found = {}
    for here, _dirs, names in os.walk(os.path.join(root, "node_modules")):
        parent = os.path.dirname(here)
        if "package.json" in names and (os.path.basename(parent) == "node_modules"
                                        or (os.path.basename(parent).startswith("@") and os.path.basename(os.path.dirname(parent)) == "node_modules")):
            doc = json.load(open(os.path.join(here, "package.json")))
            if doc.get("name") and doc.get("version"):
                lic = doc.get("license")
                found[f"{doc['name']}@{doc['version']}"] = (here, str(lic.get("type") if isinstance(lic, dict) else lic))
    return found

mode = sys.argv[1]
if mode == "tree":
    root, listing, folder, arch = sys.argv[2:6]
    want = {}
    for line in open(listing):
        if line.strip() and not line.startswith("#"):
            where, pkg, lic = line.split(None, 2)
            lic = lic.strip()
            if where == folder:
                want[pkg.replace("{arch}", arch)] = lic
    got = {k: v[1] for k, v in packages(root).items()}
    if not want or got != want:
        sys.exit(f"{folder}: installed but not listed {sorted(set(got.items()) - set(want.items()))}; "
                 f"listed but not installed {sorted(set(want.items()) - set(got.items()))}")
    print(f"{folder}: {len(got)} npm packages, as listed")
elif mode == "licences":
    root, out = sys.argv[2:4]
    with open(out, "w") as o:
        o.write("Licence texts of the npm packages these files were copied or built from, as each package ships them.\n")
        for key, (here, lic) in sorted(packages(root).items()):
            if key.startswith(("@types/", "@webgpu/types@", "csstype@")):
                continue
            o.write(f"\n==== {key} ({lic})\n")
            texts = sorted(f for f in os.listdir(here) if re.match(r"(?i)(licen[cs]e|copying|notice)", f) and os.path.isfile(os.path.join(here, f)))
            for t in texts:
                o.write(f"---- {t}\n" + open(os.path.join(here, t), errors="replace").read().rstrip() + "\n")
            if not texts:
                o.write("(no licence file in the package; its package.json declares the licence above)\n")
elif mode == "externals":
    meta = json.load(open(sys.argv[2]))
    other = sorted({i["path"] for o in meta["outputs"].values() for i in o.get("imports", []) if i.get("external") and i["path"] != "three"})
    if other:
        sys.exit(f"{sys.argv[2]}: the bundle imports {other}, which /opt/tools/vendor does not carry")
PY
  _wl_npm() {  # DIR PACKAGE...: npm at the light set's instant, so every package resolves as the measurement's did
    local dir="$1"; shift
    npm_config_before="$LIGHT_PIN_TIME" npm install --prefix "$dir" --omit=dev --no-audit --no-fund "$@" < /dev/null \
      || render_fail "npm could not install $* into $dir"
  }
  _wl_tree() { python3 -I "$W/wl.py" tree "$1" "$trees" "$2" "$RENDER_NODE_ARCH" || render_fail "the npm tree in $1 is not web_libs-trees.txt's"; }

  # The build folders, one per vendor folder (as measured, so no two libraries share a resolution), and the bundler.
  local -a builds=(
    "rapier @dimforge/rapier3d-compat@0.21.0 @dimforge/rapier2d-compat@0.21.0"
    "jolt-physics jolt-physics@1.1.2"
    "mujoco @mujoco/mujoco@4.0.1"
    "anime animejs@4.5.0"
    "onnxruntime-web onnxruntime-web@1.31.1"
    "3dmol 3dmol@3.0.0"
    "pixi pixi.js@8.23.0"
    "kaplay kaplay@3001.0.19"
    "phaser phaser@4.2.1"
    "playcanvas playcanvas@2.24.3"
    "three-0.187.0 three@0.187.0"
    "three-mesh-bvh three-mesh-bvh@0.10.0 three@0.187.0"
    "r3f @react-three/fiber@9.8.2 react@19.3.1 react-dom@19.3.1 three@0.187.0"
    "postprocessing @react-three/postprocessing@3.2.2 postprocessing@6.39.6 n8ao@2.1.0 maath@0.10.8 @react-three/fiber@9.8.2 react@19.3.1 react-dom@19.3.1 three@0.187.0"
    "theatre @theatre/core@0.7.2 @theatre/dataverse@0.7.2"
    "tone tone@15.1.22"
    "esbuild esbuild@0.28.2")
  for row in "${builds[@]}"; do
    set -- $row
    key="$1"; shift
    rm -rf "$B/$key"   # an empty prefix: npm run again over its own lockfile resolves another tree
    _wl_npm "$B/$key" "$@"
    _wl_tree "$B/$key" "build/$key"
    python3 -I "$W/wl.py" licences "$B/$key" "$B/$key/THIRD-PARTY-LICENSES.txt" || render_fail "no licence texts for build/$key"
  done
  # @theatre/studio, Theatre.js's editor, is AGPL-3.0-only: the tree list leaves it out, and this says why.
  [ ! -e "$B/theatre/node_modules/@theatre/studio" ] || render_fail "@theatre/studio (AGPL-3.0-only) was installed"

  # React and Theatre.js ship CommonJS only: the measured esbuild call makes one ES module of each, three left to the
  # page's import map (one copy of three, /opt/tools/vendor/three-0.187.0).
  printf '%s\n' 'import * as React from "react";' 'export { React };' 'export * from "@react-three/fiber";' > "$B/r3f/entry.mjs"
  printf '%s\n' 'import * as React from "react";' 'export { React };' 'export * from "@react-three/fiber";' \
    'export { EffectComposer, Bloom, Vignette } from "@react-three/postprocessing";' > "$B/postprocessing/entry.mjs"
  printf '%s\n' 'import * as core from "@theatre/core";' 'export default core;' > "$B/theatre/entry.mjs"
  for row in r3f:r3f.bundle.mjs postprocessing:r3f-postprocessing.bundle.mjs theatre:theatre-core.bundle.mjs; do
    key="${row%%:*}" file="${row#*:}"
    mkdir -p "$B/$key/out"
    # Only the bare "three" import stays outside the bundle (the page's import map points it at the one vendored copy).
    # esbuild's --external:three would also leave three's add-on files outside, and the image vendors only the core
    # module, so a small plugin marks exactly "three" and lets add-on files be bundled in.
    ESBUILD="$B/esbuild/node_modules/esbuild" ENTRY="$B/$key/entry.mjs" OUT="$B/$key/out/$file" node -e '
const esbuild = require(process.env.ESBUILD);
const coreOnly = { name: "three-core-only", setup(b) { b.onResolve({ filter: /^three$/ }, () => ({ path: "three", external: true })); } };
esbuild.build({ entryPoints: [process.env.ENTRY], bundle: true, format: "esm", platform: "browser", target: "es2022",
  minify: true, legalComments: "eof", define: { "process.env.NODE_ENV": "\"production\"", global: "globalThis" },
  plugins: [coreOnly], metafile: true, outfile: process.env.OUT, logLevel: "info" })
  .then((result) => require("fs").writeFileSync(process.env.OUT + ".meta.json", JSON.stringify(result.metafile)))
  .catch(() => process.exit(1));' < /dev/null || render_fail "esbuild could not bundle build/$key"
    python3 -I "$W/wl.py" externals "$B/$key/out/$file.meta.json" || render_fail "$file would not load from /opt/tools/vendor"
  done

  # Bone-2D's web player. No package and no release: git fetches the pinned commit (it checks every object against that
  # id) and npm ci installs the repository's lockfile (integrity hashes pin the whole toolchain). The toolchain, with
  # @esotericsoftware/spine-core among its dev dependencies, never leaves the build folder, and the build stops if Spine
  # code reaches a bundle. The Kit fixture is the repository's own demo rig, built for the check only.
  git init -q "$B/bone2d"
  for try in 1 2 3; do
    git -C "$B/bone2d" fetch -q --depth 1 https://github.com/iamgatz/Bone-2D.git "$BONE2D_COMMIT" && break
    [ "$try" = 3 ] && render_fail "could not fetch Bone-2D at $BONE2D_COMMIT"
    sleep 20
  done
  git -C "$B/bone2d" -c advice.detachedHead=false checkout -q FETCH_HEAD
  [ "$(git -C "$B/bone2d" rev-parse HEAD)" = "$BONE2D_COMMIT" ] || render_fail "Bone-2D is not at $BONE2D_COMMIT"
  (cd "$B/bone2d" && PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm ci --ignore-scripts --no-audit --no-fund < /dev/null) \
    || render_fail "npm ci of Bone-2D's lockfile failed"
  cat > "$B/bone2d/kit-fixture.ts" <<'TS'
import { DEMO_IMAGES, buildDemoRig } from '@/store/demo/kit';
import { drawDemoImages } from '@/store/demo/art';
import { uid } from '@/core/ids';
export async function kitCharacter() {
  const refs: Record<string, any> = {};
  for (const i of DEMO_IMAGES) refs[i.name] = { id: uid(), name: i.name, width: i.width, height: i.height };
  const doc = buildDemoRig(refs).skeleton;
  const images: Record<string, string> = {};
  for (const { name, blob } of await drawDemoImages()) {
    images[name] = await new Promise<string>((ok, no) => {
      const r = new FileReader();
      r.onload = () => ok(String(r.result));
      r.onerror = () => no(r.error);
      r.readAsDataURL(blob);
    });
  }
  return { bone2d: 1 as const, name: doc.name || 'Kit', skeleton: doc, images, smooth: true };
}
TS
  # The repository's own lib build of src/runtime/index.ts (vite.config.ts's bundle()), and the fixture the same way;
  # bundles.json names the npm packages each bundle took in.
  cat > "$B/bone2d/build-player.mjs" <<'JS'
import { build } from 'vite';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
const root = process.cwd(), out = process.argv[2];
mkdirSync(out, { recursive: true });
const report = {};
async function one(entry, file) {
  const result = await build({
    configFile: false, logLevel: 'silent', root,
    resolve: { alias: { '@': resolve(root, 'src') } },
    build: { write: false, minify: true, target: 'es2022', lib: { entry: resolve(root, entry), formats: ['es'], name: 'Bone2DPlayer', fileName: 'player' } },
  });
  const outputs = (Array.isArray(result) ? result : [result]).flatMap((r) => r.output);
  const chunk = outputs.find((o) => o.type === 'chunk');
  if (!chunk) throw new Error(`the bundle of ${entry} came out empty`);
  writeFileSync(join(out, file), chunk.code);
  const packages = {};
  for (const id of Object.keys(chunk.modules || {})) {
    const m = /node_modules\/((?:@[^/]+\/)?[^/]+)\//.exec(id);
    if (m && !packages[m[1]]) {
      const pj = JSON.parse(readFileSync(join(root, 'node_modules', m[1], 'package.json'), 'utf8'));
      packages[m[1]] = `${pj.version} ${pj.license}`;
    }
  }
  report[file] = { bytes: Buffer.byteLength(chunk.code), modules: Object.keys(chunk.modules || {}).length, packages };
}
await one('src/runtime/index.ts', 'bone2d.js');
await one('kit-fixture.ts', 'kit-fixture.js');
writeFileSync(join(out, 'bundles.json'), JSON.stringify(report, null, 1));
console.log(JSON.stringify(report));
JS
  (cd "$B/bone2d" && node build-player.mjs out < /dev/null) || render_fail "Bone-2D's player did not build"
  # As measured, the player is the repository's MIT sources alone: no npm package inside it.
  jq -e '.["bone2d.js"].packages == {}' "$B/bone2d/out/bundles.json" > /dev/null \
    || render_fail "Bone-2D's player bundled npm packages: $(jq -c '.["bone2d.js"].packages' "$B/bone2d/out/bundles.json")"
  ! grep -lqiE 'esotericsoftware|Spine Runtimes License' "$B/bone2d/out/bone2d.js" "$B/bone2d/out/kit-fixture.js" \
    || render_fail "Spine runtime code reached a Bone-2D bundle"
  install -m 644 "$B/bone2d/out/kit-fixture.js" "$W/fixture/kit-fixture.js"

  # Only the listed files leave the build folders, each copied one with the bytes and sha256 the list gives; then each
  # vendor folder must hold exactly its listed files.
  while read -r dest bytes sha src; do
    install -D -m 644 "$B/${dest%%/*}/$src" "$V/$dest" || render_fail "build/${dest%%/*} has no $src"
    [ "$sha" = built ] && continue
    [ "$(stat -c %s "$V/$dest")" = "$bytes" ] || render_fail "$V/$dest is $(stat -c %s "$V/$dest") bytes, listed $bytes"
    echo "$sha  $V/$dest" | sha256sum -c --strict --quiet - || render_fail "$V/$dest is not the listed file (sha256 $sha)"
  done < <(grep -Ev '^(#|$)' "$files")
  for key in $(grep -Ev '^(#|$)' "$files" | cut -d/ -f1 | sort -u); do
    diff <(grep -Ev '^(#|$)' "$files" | cut -d' ' -f1 | grep "^$key/" | sort) <(cd "$V" && find "$key" -type f | sort) \
      || render_fail "$V/$key does not hold exactly the files web_libs-vendor.txt lists"
  done
  rm -rf "$B"

  # name|version|SPDX (every runtime package of the folder's tree)|source|file the record hashes
  local -a records=(
    "rapier3d-compat|0.21.0|Apache-2.0|npm:@dimforge/rapier3d-compat@0.21.0|$V/rapier/rapier3d.mjs"
    "rapier2d-compat|0.21.0|Apache-2.0|npm:@dimforge/rapier2d-compat@0.21.0|$V/rapier/rapier2d.mjs"
    "jolt-physics|1.1.2|MIT|npm:jolt-physics@1.1.2|$V/jolt-physics/jolt-physics.js"
    "mujoco|4.0.1|Apache-2.0|npm:@mujoco/mujoco@4.0.1|$V/mujoco/mujoco.wasm"
    "animejs|4.5.0|MIT|npm:animejs@4.5.0|$V/anime/anime.esm.min.js"
    "onnxruntime-web|1.31.1|MIT AND Apache-2.0 AND BSD-3-Clause AND ISC|npm:onnxruntime-web@1.31.1|$V/onnxruntime-web/ort-wasm-simd-threaded.wasm"
    "3dmol|3.0.0|BSD-3-Clause AND MIT AND Zlib|npm:3dmol@3.0.0|$V/3dmol/3Dmol-min.js"
    "pixi.js|8.23.0|MIT AND ISC AND BSD-3-Clause|npm:pixi.js@8.23.0|$V/pixi/pixi.min.mjs"
    "kaplay|3001.0.19|MIT|npm:kaplay@3001.0.19|$V/kaplay/kaplay.mjs"
    "phaser|4.2.1|MIT|npm:phaser@4.2.1|$V/phaser/phaser.esm.min.js"
    "playcanvas|2.24.3|MIT|npm:playcanvas@2.24.3|$V/playcanvas/playcanvas.min.mjs"
    "three-0.187.0|0.187.0|MIT|npm:three@0.187.0|$V/three-0.187.0/three.module.js"
    "three-mesh-bvh|0.10.0|MIT|npm:three-mesh-bvh@0.10.0|$V/three-mesh-bvh/index.module.js"
    "react-three-fiber|9.8.2|MIT AND BSD-3-Clause|npm:@react-three/fiber@9.8.2 + react@19.3.1 (esbuild 0.28.2 bundle)|$V/r3f/r3f.bundle.mjs"
    "react-postprocessing|3.2.2|MIT AND Zlib AND ISC AND BSD-3-Clause AND Apache-2.0|npm:@react-three/postprocessing@3.2.2 + @react-three/fiber@9.8.2 + postprocessing@6.39.6 (esbuild 0.28.2 bundle)|$V/postprocessing/r3f-postprocessing.bundle.mjs"
    "postprocessing|6.39.6|Zlib|npm:postprocessing@6.39.6|$V/postprocessing/postprocessing.js"
    "theatre-core|0.7.2|Apache-2.0 AND MIT|npm:@theatre/core@0.7.2 + @theatre/dataverse@0.7.2 (esbuild 0.28.2 bundle)|$V/theatre/theatre-core.bundle.mjs"
    "tone|15.1.22|MIT AND 0BSD|npm:tone@15.1.22|$V/tone/Tone.js"
    "bone-2d|1.7.0 @ $BONE2D_COMMIT|MIT|git+https://github.com/iamgatz/Bone-2D@$BONE2D_COMMIT (vite build of src/runtime)|$V/bone2d/bone2d.js")
  for row in "${records[@]}"; do
    IFS='|' read -r name version spdx source file <<< "$row"
    render_record_binary "$name" "$version" "$spdx" "$source" "$file"
  done

  # The Node tools keep their npm folder. SVGO comes from npm; Vex and Chirp from GitHub at a pinned commit (no release,
  # not on npm), fetched by git as Bone-2D is, and npm adds their one dependency, @resvg/resvg-js, from their lockfile.
  # skia-canvas measured fine but is left out: its native module statically holds Skia and the libraries Skia builds
  # in, and the package ships neither a list of them nor their notices.
  rm -rf /opt/tools/svgo
  _wl_npm /opt/tools/svgo svgo@4.1.0
  _wl_tree /opt/tools/svgo /opt/tools/svgo
  printf '#!/bin/sh\nexec /opt/tools/svgo/node_modules/.bin/svgo "$@"\n' > /opt/tools/bin/svgo
  chmod 755 /opt/tools/bin/svgo
  render_record_binary svgo 4.1.0 "MIT AND BSD-2-Clause AND ISC AND CC0-1.0 AND BlueOak-1.0.0 AND BSD-3-Clause" npm:svgo@4.1.0 \
    /opt/tools/svgo/node_modules/svgo/package.json
  for row in vex:4f9d9c7ad01c8d617cb58786e1ee2de55b544178 chirp:cf19067075c345f2c400edb4ba30c10c3ba01791; do
    name="${row%%:*}" commit="${row#*:}"
    rm -rf "/opt/tools/$name"
    git init -q "/opt/tools/$name"
    for try in 1 2 3; do
      git -C "/opt/tools/$name" fetch -q --depth 1 "https://github.com/uilianks/$name.git" "$commit" && break
      [ "$try" = 3 ] && render_fail "could not fetch $name at $commit"
      sleep 20
    done
    git -C "/opt/tools/$name" -c advice.detachedHead=false checkout -q FETCH_HEAD
    [ "$(git -C "/opt/tools/$name" rev-parse HEAD)" = "$commit" ] || render_fail "$name is not at $commit"
    # Their docs/ (example media) and test/ folders are not needed to run them, as measured; nor is the git folder.
    rm -rf "/opt/tools/$name/.git" "/opt/tools/$name/docs" "/opt/tools/$name/test"
    [ "$(jq -r .version "/opt/tools/$name/package.json")" = 0.1.0 ] && [ -f "/opt/tools/$name/bin/$name.js" ] \
      || render_fail "$name at $commit is not version 0.1.0 with bin/$name.js"
    grep -q '^MIT License' "/opt/tools/$name/LICENSE" || render_fail "$name's LICENSE at $commit is not the MIT licence"
    _wl_npm "/opt/tools/$name" @resvg/resvg-js@2.6.2
    _wl_tree "/opt/tools/$name" "/opt/tools/$name"
    # Node 22.18 and later run their TypeScript sources by type stripping; the image's Node is 22.23.2.
    printf '#!/bin/sh\nexec /opt/tools/node/bin/node /opt/tools/%s/bin/%s.js "$@"\n' "$name" "$name" > "/opt/tools/bin/$name"
    chmod 755 "/opt/tools/bin/$name"
    render_record_binary "$name" "0.1.0 @ $commit" "MIT AND MPL-2.0" "git+https://github.com/uilianks/$name@$commit" \
      "/opt/tools/$name/package.json"
  done
  render_record_binary resvg-js 2.6.2 MPL-2.0 "npm:@resvg/resvg-js@2.6.2 + @resvg/resvg-js-linux-${RENDER_NODE_ARCH}-gnu@2.6.2" \
    "/opt/tools/vex/node_modules/@resvg/resvg-js-linux-${RENDER_NODE_ARCH}-gnu/resvgjs.linux-${RENDER_NODE_ARCH}-gnu.node"
  # The group's notices (web-libs, resvg-js) go to /opt/tools/share/licenses/ in render_cpu.sh's licence loop.
  unset -f _wl_npm _wl_tree   # the file defines only its two wave2_web_libs_* functions
}

wave2_web_libs_check() {
  echo "== wave two, web_libs: one offline check per tool, as uid 1000"
  declare -F light_run > /dev/null || render_fail "web_libs' checks need the light set's light_run (RENDER_LIGHT_SET=1)"
  local C=/tmp/lightcheck/wave2-web_libs tool
  mkdir -p "$C"
  cp /tmp/wave2-web/fixture/kit-fixture.js "$C/kit-fixture.js"
  # page.py TOOL: serves C/TOOL.html, /check/ (this folder) and /vendor/ (/opt/tools/vendor) on 127.0.0.1 and opens it in
  # the image's Chrome with every other address sent to a proxy that does not exist, so a page loads only local files.
  # The page posts its result; the last line printed is the report, and a failed page exits non-zero.
  cat > "$C/page.py" <<'PY'
import http.server, json, mimetypes, os, shutil, signal, subprocess, sys, tempfile, threading, urllib.parse
tool, root = sys.argv[1], os.path.dirname(os.path.abspath(__file__))
for ext, kind in ((".mjs", "text/javascript"), (".js", "text/javascript"), (".wasm", "application/wasm")):
    mimetypes.add_type(kind, ext)
imports = {"three": "/vendor/three-0.187.0/three.module.js", "pixi.js": "/vendor/pixi/pixi.min.mjs"}
report = """<script>
const post = (d) => fetch("/__result", { method: "POST", body: JSON.stringify(d) });
addEventListener("error", (e) => post({ ok: false, error: String((e.error && e.error.stack) || e.message) }));
addEventListener("unhandledrejection", (e) => post({ ok: false, error: String((e.reason && e.reason.stack) || e.reason) }));
window.done = (d) => post({ ok: true, ...d });
</script>"""
html = ('<!doctype html><html><head><meta charset="utf-8"><script type="importmap">' + json.dumps({"imports": imports})
        + "</script>" + report + '</head><body style="margin:0;background:#000">'
        + open(os.path.join(root, tool + ".html")).read() + "</body></html>").encode()
result, got, missing = {}, threading.Event(), []
class Page(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass
    def reply(self, code, body, kind):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        path = urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)
        if path == "/":
            return self.reply(200, html, "text/html; charset=utf-8")
        for prefix, base in (("/vendor/", "/opt/tools/vendor"), ("/check/", root)):
            target = os.path.realpath(os.path.join(base, path[len(prefix):]))
            if path.startswith(prefix) and target.startswith(os.path.realpath(base) + os.sep) and os.path.isfile(target):
                with open(target, "rb") as f:
                    return self.reply(200, f.read(), mimetypes.guess_type(target)[0] or "application/octet-stream")
        missing.append(path)
        self.reply(404, b"not found", "text/plain")
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if not got.is_set():
            result.update(json.loads(body or b"{}"))
            got.set()
        self.reply(200, b"{}", "application/json")
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Page)
threading.Thread(target=server.serve_forever, daemon=True).start()
profile = tempfile.mkdtemp(prefix="chrome-")
log = open(os.path.join(profile, "chrome.log"), "wb")
proc = subprocess.Popen([os.environ["CHROME"], "--headless", "--no-sandbox", "--proxy-server=http://127.0.0.1:9", "--use-angle=swiftshader",
                         "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--no-first-run", "--mute-audio",
                         "--autoplay-policy=no-user-gesture-required", f"--user-data-dir={profile}", "--window-size=1280,720",
                         f"http://127.0.0.1:{server.server_address[1]}/"], stdout=log, stderr=subprocess.STDOUT,
                        stdin=subprocess.DEVNULL, start_new_session=True)
answered = got.wait(120)
try:
    os.killpg(proc.pid, signal.SIGKILL)
except ProcessLookupError:
    pass
proc.wait()
server.shutdown()
chrome_log = open(log.name, errors="replace").read()[-300:]
log.close()
shutil.rmtree(profile, ignore_errors=True)   # nothing of the check stays in the worker's TMPDIR
if not answered:
    sys.exit(f"{tool}: no result from the page in 120 s; not found: {missing[:5]}; Chrome: {chrome_log}")
if not result.get("ok"):
    sys.exit(f"{tool}: {str(result.get('error'))[:800]}; not found: {missing[:5]}")
print(json.dumps({"wave2": "web_libs", "tool": tool, **{k: v for k, v in result.items() if k != "ok"}}))
PY
  # The measurement's helpers: read a frame's pixels, and tell a blank or unchanged frame from a drawn one.
  cat > "$C/h.js" <<'JS'
export const glOf = (c) => c.getContext("webgl2") || c.getContext("webgl");
export function readGL(gl) {
  const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight, px = new Uint8Array(w * h * 4);
  gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px);
  return px;
}
export function look(px) {
  let h = 2166136261 >>> 0, off = 0;
  const r0 = px[0], g0 = px[1], b0 = px[2];
  for (let i = 0; i < px.length; i += 4) {
    h = Math.imul(h ^ px[i] ^ (px[i + 1] << 8) ^ (px[i + 2] << 16), 16777619) >>> 0;
    if (px[i] !== r0 || px[i + 1] !== g0 || px[i + 2] !== b0) off++;
  }
  return { hash: h.toString(16), varied: off / Math.max(px.length / 4, 1) };
}
export function differ(a, b, what) {
  if (!(a.varied > 0.0005)) throw new Error(what + ": the frame is blank (one colour)");
  if (a.hash === b.hash) throw new Error(what + ": two frames that should differ are identical");
  return `${what}: frames differ (${(a.varied * 100).toFixed(1)}% of pixels off the corner colour)`;
}
export function canvas(w, h) {
  const c = document.createElement("canvas");
  c.width = w; c.height = h; c.style.display = "block";
  document.body.appendChild(c);
  return c;
}
export const ticks = (n) => new Promise((r) => { let i = 0; const f = () => (++i >= n ? r() : requestAnimationFrame(f)); requestAnimationFrame(f); });
export async function until(test, what, ms = 20000) {
  const t0 = performance.now();
  while (!test()) {
    if (performance.now() - t0 > ms) throw new Error(`${what}: not ready after ${ms} ms`);
    await new Promise((r) => requestAnimationFrame(r));
  }
}
JS
  # Each page is the measurement's own check for its library, without the timing loop.
  cat > "$C/rapier-js.html" <<'HTML'
<script type="module">
import * as R3 from "/vendor/rapier/rapier3d.mjs";
import * as R2 from "/vendor/rapier/rapier2d.mjs";
await R3.init();
await R2.init();
function drop() {                                   // one ball onto a plane, 120 fixed steps
  const w = new R3.World({ x: 0, y: -9.81, z: 0 });
  w.createCollider(R3.ColliderDesc.cuboid(10, 0.1, 10));
  const b = w.createRigidBody(R3.RigidBodyDesc.dynamic().setTranslation(0, 3, 0));
  w.createCollider(R3.ColliderDesc.ball(0.5), b);
  for (let i = 0; i < 120; i++) w.step();
  const y = b.translation().y;
  w.free();
  return y;
}
const y1 = drop(), y2 = drop();
if (!(y1 > 0 && y1 < 1)) throw new Error(`the ball ended at y=${y1}, not between 0 and 1`);
if (y1 !== y2) throw new Error(`two runs differ: ${y1} vs ${y2}`);
const w = new R2.World({ x: 0, y: -9.81 });
w.createCollider(R2.ColliderDesc.cuboid(10, 0.1));
const b = w.createRigidBody(R2.RigidBodyDesc.dynamic().setTranslation(0, 3));
w.createCollider(R2.ColliderDesc.ball(0.5), b);
for (let i = 0; i < 120; i++) w.step();
const y2d = b.translation().y;
if (!(y2d > 0 && y2d < 1)) throw new Error(`the 2D ball ended at y=${y2d}, not between 0 and 1`);
done({ version: R3.version(), rest_y: y1, rest_y_2d: y2d });
</script>
HTML
  cat > "$C/jolt-physics-wasm.html" <<'HTML'
<script type="module">
import initJolt from "/vendor/jolt-physics/jolt-physics.js";
const Jolt = await initJolt();
const STATIC = 0, MOVING = 1;
function drop() {                                   // a box falls on a static floor, 120 steps
  const settings = new Jolt.JoltSettings();
  const pairs = new Jolt.ObjectLayerPairFilterTable(2);
  pairs.EnableCollision(STATIC, MOVING);
  pairs.EnableCollision(MOVING, MOVING);
  const bp = new Jolt.BroadPhaseLayerInterfaceTable(2, 2);
  bp.MapObjectToBroadPhaseLayer(STATIC, new Jolt.BroadPhaseLayer(0));
  bp.MapObjectToBroadPhaseLayer(MOVING, new Jolt.BroadPhaseLayer(1));
  settings.mObjectLayerPairFilter = pairs;
  settings.mBroadPhaseLayerInterface = bp;
  settings.mObjectVsBroadPhaseLayerFilter = new Jolt.ObjectVsBroadPhaseLayerFilterTable(bp, 2, pairs, 2);
  const jolt = new Jolt.JoltInterface(settings);
  Jolt.destroy(settings);
  const bodies = jolt.GetPhysicsSystem().GetBodyInterface();
  const add = (shape, y, motion, layer) => {
    const cs = new Jolt.BodyCreationSettings(shape, new Jolt.RVec3(0, y, 0), new Jolt.Quat(0, 0, 0, 1), motion, layer);
    const body = bodies.CreateBody(cs);
    Jolt.destroy(cs);
    bodies.AddBody(body.GetID(), Jolt.EActivation_Activate);
    return body;
  };
  add(new Jolt.BoxShape(new Jolt.Vec3(50, 0.5, 50), 0.05, null), -0.5, Jolt.EMotionType_Static, STATIC);
  const box = add(new Jolt.BoxShape(new Jolt.Vec3(0.5, 0.5, 0.5), 0.05, null), 3, Jolt.EMotionType_Dynamic, MOVING);
  for (let i = 0; i < 120; i++) jolt.Step(1 / 60, 1);
  const y = box.GetPosition().GetY();
  Jolt.destroy(jolt);
  return y;
}
const y1 = drop(), y2 = drop();
if (!(y1 > 0 && y1 < 1)) throw new Error(`the box ended at y=${y1}, not resting on the floor`);
if (y1 !== y2) throw new Error(`two runs differ: ${y1} vs ${y2}`);
done({ rest_y: y1 });
</script>
HTML
  cat > "$C/animejs.html" <<'HTML'
<script type="module">
import { createTimeline } from "/vendor/anime/anime.esm.min.js";
const one = document.createElement("div");
one.style.cssText = "position:absolute;left:0;top:0;width:40px;height:40px;background:#fc3";
document.body.appendChild(one);
createTimeline({ autoplay: false }).add(one, { x: 100, duration: 1000, ease: "linear" }).seek(500);
const m = /translateX\(([-\d.]+)px\)/.exec(one.style.transform);
if (!m || Math.abs(Number(m[1]) - 50) > 0.5) throw new Error(`seek(500) left transform '${one.style.transform}', not translateX(50px)`);
done({ seek_500: one.style.transform });
</script>
HTML
  cat > "$C/onnxruntime-web.html" <<'HTML'
<script type="module">
// A one-node ONNX graph (c = a + b, three floats), written here as its protobuf bytes, so the check ships no file.
import * as ort from "/vendor/onnxruntime-web/ort.wasm.bundle.min.mjs";
ort.env.wasm.wasmPaths = "/vendor/onnxruntime-web/";
ort.env.wasm.numThreads = 1;   // no cross-origin isolation in a page: one thread
const str = (f, s) => [f << 3 | 2, s.length, ...new TextEncoder().encode(s)];
const msg = (f, b) => [f << 3 | 2, b.length, ...b];
const vi = (n) => [...str(1, n), ...msg(2, msg(1, [8, 1, ...msg(2, msg(1, [8, 3]))]))];   // float[3]
const node = [...str(1, "a"), ...str(1, "b"), ...str(2, "c"), ...str(4, "Add")];
const graph = [...msg(1, node), ...str(2, "g"), ...msg(11, vi("a")), ...msg(11, vi("b")), ...msg(12, vi("c"))];
const model = new Uint8Array([8, 8, ...msg(7, graph), ...msg(8, [16, 13])]);
const session = await ort.InferenceSession.create(model, { executionProviders: ["wasm"] });
const a = new ort.Tensor("float32", Float32Array.from([1, 2, 3]), [3]);
const b = new ort.Tensor("float32", Float32Array.from([10, 20, 30]), [3]);
const c = Array.from((await session.run({ a, b })).c.data);
if (c.join() !== "11,22,33") throw new Error(`Add gave ${c}, not 11,22,33`);
done({ add: c });
</script>
HTML
  cat > "$C/3dmol.html" <<'HTML'
<div id="v" style="width:320px;height:240px;position:relative"></div>
<script src="/vendor/3dmol/3Dmol-min.js"></script>
<script>
// Two frames of water as XYZ text: 3Dmol reads them as one model with frames, and the second frame moves the oxygen.
const xyz = "3\nf0\nO 0 0 0\nH 0.96 0 0\nH -0.24 0.93 0\n3\nf1\nO 0 0 0.1\nH 0.96 0 0.1\nH -0.24 0.93 0.1\n";
const viewer = $3Dmol.createViewer(document.getElementById("v"), { backgroundColor: "black" });
const model = viewer.addModelsAsFrames(xyz, "xyz");
viewer.setStyle({}, { stick: {}, sphere: { scale: 0.3 } });
viewer.zoomTo(); viewer.render();
const atoms = model.selectedAtoms({});
if (atoms.length !== 3 || viewer.getNumFrames() !== 2) throw new Error(`atoms ${atoms.length}, frames ${viewer.getNumFrames()}`);
done({ atoms: atoms.length, frames: viewer.getNumFrames() });
</script>
HTML
  cat > "$C/pixi-js.html" <<'HTML'
<script type="module">
import { Application, Graphics, Text } from "pixi.js";
import { differ, look, readGL } from "/check/h.js";
const W = 960, H = 540;
const app = new Application();
await app.init({ width: W, height: H, preference: "webgl", autoStart: false, antialias: false, background: "#102030" });
document.body.appendChild(app.canvas);
const shapes = [];
for (let i = 0; i < 200; i++) {
  const g = new Graphics().rect(-8, -8, 16, 16).fill({ color: (i * 2654435761) & 0xffffff });
  g.x = (i * 37) % W; g.y = (i * 91) % H;
  app.stage.addChild(g); shapes.push(g);
}
const label = new Text({ text: "frame 0", style: { fill: "#ffffff", fontSize: 64 } });
label.x = 40; label.y = 40;
app.stage.addChild(label);
const draw = (f) => {
  for (let i = 0; i < shapes.length; i++) { shapes[i].rotation = f * 0.02 + i; shapes[i].x = (shapes[i].x + 1) % W; }
  label.text = "frame " + f;
  app.render();
};
const gl = app.renderer.gl;
draw(0);
const f0 = look(readGL(gl));
draw(10);
done({ check: differ(f0, look(readGL(gl)), "Graphics + Text, render 0 vs 10") });
</script>
HTML
  cat > "$C/kaplay.html" <<'HTML'
<script type="module">
import kaplay from "/vendor/kaplay/kaplay.mjs";
import { canvas, differ, glOf, look, readGL, ticks } from "/check/h.js";
const W = 960, H = 540;
const c = canvas(W, H);
const k = kaplay({ canvas: c, width: W, height: H, global: false, focus: false, crisp: true, pixelDensity: 1, background: [16, 24, 32] });
const objs = [];
for (let i = 0; i < 200; i++)
  objs.push(k.add([k.rect(20, 20), k.pos((i % 20) * 48 + 24, Math.floor(i / 20) * 42 + 30), k.color((i * 37) % 255, (i * 91) % 255, 200), k.rotate(0), k.anchor("center")]));
await ticks(5);
const gl = glOf(c);                                  // kaplay asks for preserveDrawingBuffer: the last frame stays readable
const f0 = look(readGL(gl));
for (const o of objs) o.angle = 45;
await ticks(3);
done({ check: differ(f0, look(readGL(gl)), "angle 0 vs 45") });
</script>
HTML
  cat > "$C/phaser.html" <<'HTML'
<script type="module">
import * as Phaser from "/vendor/phaser/phaser.esm.min.js";
import { differ, glOf, look, readGL, until } from "/check/h.js";
let scene = null, t = 0;
const game = new Phaser.Game({ type: Phaser.WEBGL, width: 960, height: 540, backgroundColor: "#101820", banner: false,
                               audio: { noAudio: true }, render: { antialias: false }, scene: { create() { scene = this; } } });
await new Promise((ok, no) => { game.events.once("ready", ok); setTimeout(() => no(new Error("Phaser did not boot in 30 s")), 30000); });
game.loop.stop();                                   // the page steps the game from a fixed clock
const step = () => { t += 1000 / 30; game.step(t, 1000 / 30); };
await until(() => { step(); return scene; }, "the Phaser scene created");
const g = scene.add.graphics();
g.fillStyle(0xffffff, 1); g.fillRect(0, 0, 24, 24);
g.generateTexture("sq", 24, 24); g.destroy();
const sprites = [];
for (let i = 0; i < 200; i++) sprites.push(scene.add.image((i % 20) * 48 + 24, Math.floor(i / 20) * 42 + 30, "sq").setTint(((i * 2654435761) >>> 8) & 0xffffff));
scene.tweens.add({ targets: sprites, angle: 360, scale: 1.6, duration: 2000, yoyo: true, repeat: -1 });
const gl = glOf(game.canvas);
step();
const f0 = look(readGL(gl));
for (let i = 0; i < 15; i++) step();                // t = 0 vs t = 0.5 s
done({ version: Phaser.VERSION, check: differ(f0, look(readGL(gl)), "tweened sprites at 0 s vs 0.5 s") });
</script>
HTML
  cat > "$C/playcanvas.html" <<'HTML'
<script type="module">
import * as pc from "/vendor/playcanvas/playcanvas.min.mjs";
import { canvas, differ, glOf, look, readGL } from "/check/h.js";
const W = 960, H = 540;
const c = canvas(W, H);
const app = new pc.Application(c, { graphicsDeviceOptions: { antialias: false, alpha: false, preferWebGl2: true } });
app.setCanvasFillMode(pc.FILLMODE_NONE);
app.setCanvasResolution(pc.RESOLUTION_FIXED, W, H);
const cam = new pc.Entity("cam");
cam.addComponent("camera", { clearColor: new pc.Color(0.1, 0.12, 0.16) });
cam.setPosition(0, 6, 22); cam.lookAt(0, 0, 0);
app.root.addChild(cam);
const sun = new pc.Entity("sun");
sun.addComponent("light", { type: "directional", castShadows: false, intensity: 1.2 });
sun.setEulerAngles(45, 30, 0);
app.root.addChild(sun);
const mats = [];
for (let k = 0; k < 8; k++) { const m = new pc.StandardMaterial(); m.diffuse = new pc.Color(0.3 + k * 0.08, 0.8 - k * 0.07, 0.5); m.update(); mats.push(m); }
const items = [];
for (let i = 0; i < 100; i++) {
  const e = new pc.Entity("e" + i);
  e.addComponent("render", { type: i % 2 ? "box" : "sphere" });
  e.render.material = mats[i % 8];
  e.setPosition((i % 20) - 9.5, Math.floor(i / 20) * 0.6 - 2, -(i % 7));
  e.setLocalScale(0.6, 0.6, 0.6);
  app.root.addChild(e); items.push(e);
}
app.start();
app.autoRender = false;                             // the page draws each frame itself, at a fixed step
const dev = app.graphicsDevice, gl = dev.gl || glOf(c);
function draw(f) {
  for (let i = 0; i < items.length; i++) items[i].setEulerAngles(f * 2 + i, f * 3, 0);
  app.update(1 / 30);
  if (typeof app.frameStart === "function") app.frameStart(); else if (dev.frameStart) dev.frameStart();
  app.render();
  if (typeof app.frameEnd === "function") app.frameEnd(); else if (dev.frameEnd) dev.frameEnd();
}
draw(0);
const f0 = look(readGL(gl));
draw(20);
done({ version: pc.version, check: differ(f0, look(readGL(gl)), "frame 0 vs 20") });
</script>
HTML
  cat > "$C/three-mesh-bvh.html" <<'HTML'
<script type="module">
import * as THREE from "three";
import { computeBoundsTree, acceleratedRaycast } from "/vendor/three-mesh-bvh/index.module.js";
THREE.BufferGeometry.prototype.computeBoundsTree = computeBoundsTree;
THREE.Mesh.prototype.raycast = acceleratedRaycast;
const plane = new THREE.Mesh(new THREE.PlaneGeometry(10, 10, 224, 224), new THREE.MeshBasicMaterial());   // 100,352 triangles
plane.geometry.computeBoundsTree();
plane.updateMatrixWorld();
const ray = new THREE.Raycaster(new THREE.Vector3(1.25, -2.5, 5), new THREE.Vector3(0, 0, -1));
ray.firstHitOnly = true;
const hit = ray.intersectObject(plane)[0];          // one hit at a known point
if (!hit || Math.abs(hit.point.x - 1.25) > 1e-5 || Math.abs(hit.point.y + 2.5) > 1e-5 || Math.abs(hit.point.z) > 1e-5)
  throw new Error(`the ray hit ${hit ? hit.point.toArray() : "nothing"}, not (1.25, -2.5, 0)`);
done({ three: THREE.REVISION, hit: hit.point.toArray() });
</script>
HTML
  cat > "$C/react-three-fiber.html" <<'HTML'
<script type="module">
import * as THREE from "three";
import { React, createRoot, extend, advance, useFrame } from "/vendor/r3f/r3f.bundle.mjs";
import { canvas, differ, glOf, look, readGL, until } from "/check/h.js";
const W = 960, H = 540, h = React.createElement;
extend(THREE);
let F = 0, meshes = 0;
function Box({ x, y, i }) {
  const ref = React.useRef();
  useFrame(() => { if (ref.current) { ref.current.rotation.x = F * 0.03 + i; ref.current.rotation.y = F * 0.05; } });
  return h("mesh", { ref: (m) => { ref.current = m; if (m) meshes++; }, position: [x, y, 0] },
           h("boxGeometry", { args: [0.8, 0.8, 0.8] }), h("meshStandardMaterial", { color: `hsl(${(i * 23) % 360}, 70%, 55%)` }));
}
function Scene() {
  const boxes = [];
  for (let i = 0; i < 50; i++) boxes.push(h(Box, { key: i, i, x: (i % 10) - 4.5, y: Math.floor(i / 10) - 2 }));
  return h(React.Fragment, null, h("ambientLight", { intensity: 0.4 }), h("directionalLight", { position: [5, 5, 5], intensity: 2 }), ...boxes);
}
const c = canvas(W, H);
const root = createRoot(c);
await root.configure({ frameloop: "never", dpr: 1, size: { width: W, height: H, top: 0, left: 0 },
                       gl: { antialias: false, preserveDrawingBuffer: true }, camera: { position: [0, 0, 12], fov: 50 } });
root.render(h(Scene));
await until(() => meshes >= 50, "50 R3F meshes mounted");
const gl = glOf(c);
advance(performance.now());
const f0 = look(readGL(gl));
F = 20; advance(performance.now());
done({ three: THREE.REVISION, check: differ(f0, look(readGL(gl)), "advance(t) at two frame numbers") });
</script>
HTML
  cat > "$C/react-postprocessing.html" <<'HTML'
<script type="module">
import * as THREE from "three";
import * as PP from "/vendor/postprocessing/postprocessing.js";
import { React, createRoot, extend, advance, useFrame, EffectComposer, Bloom, Vignette } from "/vendor/postprocessing/r3f-postprocessing.bundle.mjs";
import { canvas, differ, glOf, look, readGL, ticks, until } from "/check/h.js";
if (typeof PP.EffectComposer !== "function" || typeof PP.BloomEffect !== "function") throw new Error("postprocessing.js has no EffectComposer or BloomEffect");
const W = 960, H = 540, h = React.createElement;
extend(THREE);
let F = 0, ready = 0;
function Knot() {
  const ref = React.useRef();
  useFrame(() => { if (ref.current) ref.current.rotation.set(F * 0.02, F * 0.03, 0); });
  return h("mesh", { ref: (m) => { ref.current = m; if (m) ready++; } }, h("torusKnotGeometry", { args: [1.4, 0.45, 256, 32] }),
           h("meshStandardMaterial", { color: "#ff8844", emissive: "#ff5522", emissiveIntensity: 1.5 }));
}
function Scene({ fx }) {
  return h(React.Fragment, null, h("ambientLight", { intensity: 0.3 }), h("pointLight", { position: [4, 4, 4], intensity: 60 }), h(Knot),
           fx ? h(EffectComposer, null, h(Bloom, { intensity: 1.2, luminanceThreshold: 0.2, mipmapBlur: true }), h(Vignette, { offset: 0.3, darkness: 0.8 })) : null);
}
const c = canvas(W, H);
const root = createRoot(c);
await root.configure({ frameloop: "never", dpr: 1, size: { width: W, height: H, top: 0, left: 0 },
                       gl: { antialias: false, preserveDrawingBuffer: true }, camera: { position: [0, 0, 6], fov: 50 } });
root.render(h(Scene, { fx: false }));
await until(() => ready > 0, "the R3F scene mounted");
const gl = glOf(c);
advance(performance.now());
const plain = look(readGL(gl));
root.render(h(Scene, { fx: true }));
await ticks(5);
advance(performance.now());
advance(performance.now());
done({ check: differ(plain, look(readGL(gl)), "no effects vs Bloom + Vignette") });
</script>
HTML
  cat > "$C/theatre-core.html" <<'HTML'
<script type="module">
import ns from "/vendor/theatre/theatre-core.bundle.mjs";
const core = ns.getProject ? ns : ns.default;
const N = 20, tracks = {};
for (let i = 0; i < N; i++) {
  tracks["o" + i] = {
    trackData: { ["t" + i]: { type: "BasicKeyframedTrack", __debugName: `o${i}:["x"]`, keyframes: [
      { id: "a" + i, position: 0, connectedRight: true, handles: [0.5, 1, 0.5, 0], value: 0 },
      { id: "b" + i, position: 1, connectedRight: true, handles: [0.5, 1, 0.5, 0], value: 100 + i }] } },
    trackIdByPropPath: { '["x"]': "t" + i },
  };
}
const state = { sheetsById: { s: { staticOverrides: { byObject: {} }, sequence: { subUnitsPerUnit: 30, length: 2, type: "PositionalSequence", tracksByObject: tracks } } },
                definitionVersion: "0.4.0", revisionHistory: ["check"] };
const project = core.getProject("check", { state });
await project.ready;
const sheet = project.sheet("s");
const objs = [];
for (let i = 0; i < N; i++) objs.push(sheet.object("o" + i, { x: 0 }));
sheet.sequence.position = 1;                        // the value at a key equals the key
const at1 = objs[7].value.x;
sheet.sequence.position = 0.5;
const mid = objs[7].value.x;
if (Math.abs(at1 - 107) > 1e-6) throw new Error(`at position 1 object o7 has x=${at1}, not the keyed 107`);
if (!(mid > 0 && mid < 107)) throw new Error(`at position 0.5 object o7 has x=${mid}, not between the keys`);
done({ o7_at_1: at1, o7_at_half: mid });
</script>
HTML
  cat > "$C/tone-js.html" <<'HTML'
<script src="/vendor/tone/Tone.js"></script>
<script type="module">
const T = window.Tone;
if (!T || !T.Offline) throw new Error("vendor/tone/Tone.js defined no Tone global");
const one = await T.Offline(() => {                 // 1 s of a 440 Hz note, rendered offline
  new T.Synth({ oscillator: { type: "sine" } }).toDestination().triggerAttackRelease(440, 0.9, 0.02);
}, 1, 1, 44100);
const d = one.getChannelData(0);
let sum = 0, ups = 0;
const a = Math.floor(0.2 * 44100), b = Math.floor(0.8 * 44100);
for (let i = 0; i < d.length; i++) sum += d[i] * d[i];
for (let i = a + 1; i < b; i++) if (d[i - 1] < 0 && d[i] >= 0) ups++;
const rms = Math.sqrt(sum / d.length), hz = ups / ((b - a) / 44100);
if (!(rms > 0.01)) throw new Error(`RMS ${rms}, not above 0.01`);
if (Math.abs(hz - 440) > 5) throw new Error(`zero crossings say ${hz.toFixed(1)} Hz, not 440 +-5`);
done({ version: T.version, rms, hz });
</script>
HTML
  cat > "$C/bone-2d.html" <<'HTML'
<script type="module">
import { createView, loadCharacter } from "/vendor/bone2d/bone2d.js";
import { kitCharacter } from "/check/kit-fixture.js";
import { canvas, differ, glOf, look, readGL } from "/check/h.js";
const W = 960, H = 540;
const data = await kitCharacter();
const hero = await loadCharacter(data);
const anim = hero.animations.includes("walk") ? "walk" : hero.animations[0];
if (!anim) throw new Error("the Kit rig has no animation");
hero.play(anim, { loop: true, mix: 0 });
hero.update(0);
const box = hero.bounds() || { x: -100, y: 0, width: 200, height: 200 };
const c = canvas(W, H);
const view = createView(c, { background: [0.08, 0.09, 0.11, 1] });
const cam = { x: box.x + box.width / 2, y: box.y + box.height / 2, zoom: 0.8 * Math.min(W / box.width, H / box.height) };
const gl = glOf(c);
view.draw(hero, cam);
const f0 = look(readGL(gl));
for (let i = 0; i < 29; i++) hero.update(1 / 30);    // step from t=0
view.draw(hero, cam);
done({ animations: hero.animations.length, check: differ(f0, look(readGL(gl)), `Kit '${anim}' frame 0 vs 29`) });
</script>
HTML
  # node.py TOOL: the Node tools' checks, each the measurement's task on a smaller input, in a folder of its own.
  cat > "$C/node.py" <<'PY'
import json, os, struct, subprocess, sys, tempfile, wave, zlib
import xml.etree.ElementTree as ET
tool = sys.argv[1]
work = tempfile.mkdtemp(prefix=f"{tool}-", dir=os.getcwd())
def need(ok, why):
    if not ok:
        sys.exit(f"{tool}: {why}")
def run(*argv):
    p = subprocess.run(argv, capture_output=True, text=True, cwd=work, timeout=300)
    need(p.returncode == 0, f"{' '.join(argv[:3])} exited {p.returncode}: {(p.stderr or p.stdout)[-600:]}")
    return p.stdout
def found(ext):
    return [os.path.join(r, f) for r, _, fs in os.walk(work) for f in fs if f.endswith(ext)]
def png_varied(path):                               # more than two byte values in the scanlines: not one colour
    data, pos, idat = open(path, "rb").read(), 8, b""
    while pos + 8 <= len(data):
        n, kind = struct.unpack(">I4s", data[pos:pos + 8])
        idat += data[pos + 8:pos + 8 + n] if kind == b"IDAT" else b""
        pos += 12 + n
    return data[:8] == b"\x89PNG\r\n\x1a\n" and len(set(zlib.decompress(idat))) > 2
if tool == "svgo":
    version = run("/opt/tools/bin/svgo", "--version").strip()
    need(version == "4.1.0", f"svgo --version printed {version!r}")
    os.makedirs(os.path.join(work, "in"))
    for n in range(20):
        shapes = "".join(
            f'<g id="layer{n}_{k}" transform="translate({k * 3.14159265:.8f} {k * 2.71828182:.8f})"><!-- part {k} -->'
            f'<rect x="{k * 1.00000001:.8f}" y="{k * 2.00000002:.8f}" width="10.000000" height="10.000000" fill="#{(n * 37 + k * 11) % 0xffffff:06x}" stroke="none" style="opacity:1.000000"/>'
            f'<path d="M {k}.000000 {k}.000000 L {k + 5}.000000 {k}.000000 L {k + 5}.000000 {k + 5}.000000 Z" fill="#ff0000"/></g>'
            for k in range(12))
        open(os.path.join(work, "in", f"icon{n:02d}.svg"), "w").write(
            '<?xml version="1.0" encoding="UTF-8"?><svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="64" height="64" viewBox="0 0 64 64">'
            f'<metadata>generated {n}</metadata><defs><linearGradient id="unused{n}"><stop offset="0"/></linearGradient></defs>{shapes}</svg>')
    before = sum(os.path.getsize(p) for p in found(".svg"))
    run("/opt/tools/bin/svgo", "-q", "-f", "in", "-o", "out")
    out = [p for p in found(".svg") if os.sep + "out" + os.sep in p]
    need(len(out) == 20, f"{len(out)} files out, not 20")
    need(all(ET.parse(p).getroot().tag.endswith("svg") for p in out), "an output is not an SVG")
    after = sum(os.path.getsize(p) for p in out)
    need(after < before, f"{before} B in, {after} B out")
    report = {"version": version, "bytes_in": before, "bytes_out": after}
elif tool in ("vex", "chirp"):
    ext, examples = (".vx.js", ("basics", "props", "comic")) if tool == "vex" else (".cx.js", ("basics", "ambience", "theme"))
    for ex in examples:
        run(f"/opt/tools/bin/{tool}", "build", f"/opt/tools/{tool}/examples/{ex}{ext}", "--out", ex, "--no-preview")
    if tool == "vex":
        pngs, svgs = found(".png"), found(".svg")
        need(pngs and svgs, f"{len(pngs)} PNG and {len(svgs)} SVG files written")
        blank = sum(not png_varied(p) for p in pngs)
        need(blank < len(pngs), "every PNG is blank")
        report = {"svg": len(svgs), "png": len(pngs), "blank_png": blank}
    else:
        wavs, seconds, silent = found(".wav"), 0.0, 0
        need(wavs, "no WAV written")
        for w in wavs:
            with wave.open(w, "rb") as f:
                n, width = f.getnframes(), f.getsampwidth()
                seconds += n / f.getframerate()
                data = f.readframes(n)
            if width == 2 and data and max(abs(x) for x in struct.unpack("<%dh" % (len(data) // 2), data)) < 30:
                silent += 1
        need(silent < len(wavs), "every WAV is silent")
        report = {"wav": len(wavs), "seconds": round(seconds, 1), "silent": silent}
else:
    sys.exit(f"no check for {tool}")
print(json.dumps({"wave2": "web_libs", "tool": tool, **report}))
PY
  chmod -R a+rwX "$C"
  for tool in rapier-js jolt-physics-wasm animejs onnxruntime-web 3dmol pixi-js kaplay phaser playcanvas three-mesh-bvh react-three-fiber \
              react-postprocessing theatre-core tone-js bone-2d; do
    light_run "w2-$tool" "python3 -I $C/page.py $tool"
  done
  for tool in svgo vex chirp; do
    light_run "w2-$tool" "python3 -I $C/node.py $tool"
  done
}
