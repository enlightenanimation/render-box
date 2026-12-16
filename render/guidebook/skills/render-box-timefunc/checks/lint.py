"""Source lint for code-made frames: finds what breaks a pure render-at-time function, before any render.

Run it in ``sandbox.run``::

    {"runtime": "python", "entry": "lint.py", "argv": ["lint_spec.json"]}

with a spec ``{"packs": ["timefunc", "three147"], "files": ["index.html", "scene.js"]}``. Each pack is one check in
``out/report.json`` (``studio.report.v1``), id ``<pack>.lint``, whose value lists every hit as file, line, rule and
fix. Packs: ``timefunc`` (pages and canvases), ``three147`` (the image's three.js r147), ``manim`` (Manim Community
0.22), ``lottie`` (Bodymovin JSON for lottie.render and ThorVG), ``glsl`` (the ``glsl.render`` op). A line that
contains the comment ``lint: allow <rule>`` is skipped for that rule. Standard library only.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

SCHEMA = "studio.report.v1"

#: (rule, pattern, fix). Patterns are matched per line.
PACKS: dict[str, list[tuple[str, str, str]]] = {
    "timefunc": [
        ("wall_clock", r"\bDate\.now\s*\(|\bnew\s+Date\s*\(|\bperformance\.now\s*\(",
         "draw from the seeked time t only; a wall clock differs on every machine"),
        ("frame_loop", r"\brequestAnimationFrame\s*\(|\bsetAnimationLoop\s*\(",
         "no loop: the capture seeks, so call draw(t) from the timeline's seek"),
        ("timer", r"\bset(Timeout|Interval)\s*\(", "no timers: schedule events as functions of t"),
        ("unseeded_random", r"\bMath\.random\s*\(", "use the seeded rng(seed) from the template"),
        ("network", r"\bfetch\s*\(|XMLHttpRequest|\bsrc\s*=\s*[\"']https?://|\bhref\s*=\s*[\"']https?://|"
                    r"\bfrom\s+[\"']https?://|@import\s+url\(\s*[\"']?https?://",
         "no network: send every file as an input and load it by relative path"),
        ("gsap", r"\bgsap\.", "the open engine does not carry GSAP (refused NOT_IN_IMAGE); write your own easing over t"),
        ("delta_time", r"\bgetDelta\s*\(|\bTHREE\.Clock\b|\bdt\s*\+=|\btime\s*\+=",
         "no accumulated time: derive every value from t, or re-simulate from 0 at fixed dt"),
    ],
    "three147": [
        ("es_module", r"\bfrom\s+[\"']three[\"'/]|\bimport\s*\(\s*[\"']three",
         "the image vendors build/three.min.js r147, a global script: load vendor/three.min.js and use THREE.*"),
        ("addons_path", r"three/addons|examples/jsm", "addons are not vendored; build geometry in code, or send the "
                                                     "matching r147 file as an input"),
        ("webgpu", r"WebGPURenderer|three/webgpu|three/tsl|NodeMaterial\b",
         "WebGPU and TSL do not exist in r147; use WebGLRenderer and ShaderMaterial"),
        ("output_colour_space", r"\boutputColorSpace\b|SRGBColorSpace|LinearSRGBColorSpace",
         "r147 names it renderer.outputEncoding = THREE.sRGBEncoding (texture.encoding for textures)"),
        ("texture_colour_space", r"\.colorSpace\s*=", "r147: texture.encoding = THREE.sRGBEncoding for colour maps"),
        ("colour_management", r"ColorManagement\.enabled",
         "r147: THREE.ColorManagement.legacyMode = false (enabled arrived in r150)"),
        ("legacy_lights", r"\buseLegacyLights\b",
         "r147: renderer.physicallyCorrectLights = true (useLegacyLights arrived later)"),
        ("batched_mesh", r"\bBatchedMesh\b", "BatchedMesh arrived in r159; use InstancedMesh"),
        ("controls", r"OrbitControls|TrackballControls|PointerLockControls",
         "nothing is interactive in a capture; drive the camera from t"),
        ("drawing_buffer", r"new\s+THREE\.WebGLRenderer\s*\(\s*\)",
         "pass {preserveDrawingBuffer: true, antialias: true} so the capture reads the drawn frame"),
    ],
    "manim": [
        ("manimgl", r"\bfrom\s+manimlib\b|\bimport\s+manimlib\b", "ManimGL needs OpenGL; write Manim Community "
                                                                 "(from manim import *)"),
        ("old_names", r"\bShowCreation\b|\bTextMobject\b|\bTexMobject\b|\bCONFIG\s*=\s*\{",
         "old API: Create, Text or Tex, MathTex, and __init__ arguments"),
        ("opengl_renderer", r"renderer\s*=\s*[\"']opengl|--renderer", "manim.render runs the Cairo renderer"),
        ("sound_in_scene", r"\badd_sound\s*\(", "sound belongs in the cue sheet and the mix, not in the scene"),
        ("unseeded_random", r"\brandom\.(random|uniform|randint|choice)\s*\(|\bnp\.random\.(rand|randn|uniform|"
                            r"choice|randint)\s*\(", "seed it: rng = np.random.default_rng(SEED) and draw from rng"),
    ],
    "lottie": [
        ("expression", r'"x"\s*:\s*"', "no expressions: ThorVG leaves them off by default; bake the motion to keyframes"),
        ("text_layer", r'"ty"\s*:\s*5\b', "no text layers: fonts differ between renderers; draw shapes, or no words"),
        ("effects", r'"ef"\s*:\s*\[\s*\{', "no layer effects: lottie-web's SVG renderer and ThorVG differ on them"),
        ("three_d", r'"ddd"\s*:\s*1', "no 3D layers: keep ddd 0"),
        ("linked_image", r'"p"\s*:\s*"(?!data:)[^"]+\.(png|jpe?g|webp)"',
         "inline images as data URIs; lottie.render reads no linked file"),
    ],
    "glsl": [
        ("channels", r"\biChannel\d\b|\bsampler2D\b|\btexture\s*\(", "glsl.render binds no texture; make the "
                                                                    "pattern in code"),
        ("mouse_date", r"\biMouse\b|\biDate\b|\biSampleRate\b", "iMouse is always 0 and iDate is not set; use iTime"),
        ("es2", r"\bgl_FragColor\b|\btexture2D\s*\(", "GLSL ES 3.00: mainImage writes fragColor, a plain shader "
                                                      "declares out vec4"),
        ("extension", r"#\s*extension\b", "no extensions under SwiftShader WebGL2"),
    ],
}


def lint_file(path: Path, rules: list[tuple[str, str, str]]) -> list[dict]:
    """Every rule hit in one file, skipping lines that allow the rule by comment."""
    hits = []
    for number, line in enumerate(path.read_text(errors="replace").splitlines(), start=1):
        for rule, pattern, fix in rules:
            if re.search(pattern, line) and f"lint: allow {rule}" not in line:
                hits.append({"file": path.name, "line": number, "rule": rule, "text": line.strip()[:160], "fix": fix})
    return hits


def run(spec: dict) -> dict:
    files = [Path(name) for name in spec["files"]]
    missing = [str(f) for f in files if not f.is_file()]
    checks = []
    for pack in spec["packs"]:
        if missing:
            checks.append({"id": f"{pack}.lint", "kind": "blocker", "status": "fail", "value": "not_measured",
                           "limit": 0, "where": [], "tool": "lint.py", "reason": "missing input: " + ", ".join(missing)})
            continue
        hits = [hit for f in files for hit in lint_file(f, PACKS[pack])]
        checks.append({"id": f"{pack}.lint", "kind": "blocker", "status": "fail" if hits else "pass", "value": hits,
                       "limit": 0, "where": [], "tool": "lint.py"})
    rules = json.dumps({p: PACKS[p] for p in spec["packs"]}, sort_keys=True).encode()
    failed = [c["id"] for c in checks if c["status"] == "fail"]
    return {"schema": SCHEMA, "kind": "lint",
            "inputs": {str(f): hashlib.sha256(f.read_bytes()).hexdigest() for f in files if f.is_file()},
            "code_digest": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "thresholds": {"packs": spec["packs"]}, "thresholds_sha256": hashlib.sha256(rules).hexdigest(),
            "checks": checks, "blockers_failed": failed, "warnings_raised": [], "verdict": "fail" if failed else "pass"}


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if argv and argv[0] in ("-h", "--help") else 2
    report = run(json.loads(Path(argv[0]).read_text()))
    Path("out").mkdir(exist_ok=True)
    Path("out/report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps({"verdict": report["verdict"], "blockers_failed": report["blockers_failed"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
