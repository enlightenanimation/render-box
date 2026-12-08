"""The bake's pre-flight: the faults that cost three bakes on 8 Dec 2026, checked on the operator's machine before any
builder is made (render-engine.md, Machine images).

    python3 preflight.py            offline: render.tgz carries every worker file; every pinned install row in
                                    render_cpu.sh has a publish date in pin_dates.json at or before the cutoff it runs under
    python3 preflight.py --online   also reads each pin's publish date from PyPI and npm and checks pin_dates.json against
                                    it, and resolves each uv row with `uv pip compile` under its own cutoff (linux x86_64 glibc 2.39, the builder's Ubuntu 24.04,
                                    CPython 3.12), so a transitive pin newer than the cutoff fails here, not on a builder
    python3 preflight.py --dates    prints pin_dates.json as PyPI and npm give it today (to add a new row's date)

The three faults: render.tgz without the runners the smoke cases call (human_build, previs_build, physics); a pin
published after the uv cutoff its row resolves under (MuJoCo 4.1.0, 1 Dec, under the 10 Nov RENDER_PIN_TIME). A row
pins its version; its cutoff is RENDER_PIN_TIME (common.sh) unless the row sets UV_EXCLUDE_NEWER or npm_config_before.
"""
from __future__ import annotations

import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

IMAGES = Path(__file__).resolve().parent
RENDER = IMAGES.parent
WORKER = RENDER / "worker"
RECIPE = IMAGES / "render_cpu.sh"
DATES = IMAGES / "pin_dates.json"
#: Files the builder receives beside render.tgz (build_gce_image.sh uploads them by name), and drivers no smoke case
#: runs yet (each names the bake that adds its install).
UPLOADED_APART = {"render_worker.py", "session_server.py"}
NOT_RUN_YET = {"surge_xt_render.py"}  # Surge XT's install and smoke row come with the next image commit
#: Files whose text names the worker files a bake runs.
CALLERS = ("render_cpu.sh", "gpu_warm.py", "render_gpu.sh", "render_ml.sh")

_ASSIGN = re.compile(r'^([A-Z][A-Z0-9_]*)=("?)([^"$\s]*)\2\s*(?:#.*)?$')
_UV_PIN = re.compile(r'"([A-Za-z0-9_.\-]+)(?:\[[a-z,]+\])?==([^"]+)"')
_NPM_PIN = re.compile(r'"((?:@[a-z0-9\-]+/)?[a-z0-9.\-]+)@([^"]+)"')


def variables() -> dict[str, str]:
    """The recipe's plain assignments (common.sh first): versions, pin times."""
    out: dict[str, str] = {}
    for path in (IMAGES / "common.sh", *sorted((IMAGES / "carries").glob("*.env")), RECIPE):
        for line in path.read_text().splitlines():
            m = _ASSIGN.match(line.strip())
            if m:
                out[m.group(1)] = m.group(3)
    return out


def _expand(text: str, env: dict[str, str]) -> str:
    return re.sub(r"\$\{?([A-Z][A-Z0-9_]*)\}?", lambda m: env.get(m.group(1), m.group(0)), text)


def install_rows(env: dict[str, str] | None = None) -> list[dict]:
    """Every pinned uv and npm install row: line, manager, cutoff, no_deps and its (name, version) pins."""
    env = env if env is not None else variables()
    rows = []
    for number, line in enumerate(RECIPE.read_text().splitlines(), 1):
        text = line.strip()
        if text.startswith("#"):
            continue
        if "uv pip install" in text:
            m = re.search(r'UV_EXCLUDE_NEWER="\$\{?([A-Z_]+)\}?"', text)
            cutoff = env[m.group(1)] if m else env["RENDER_PIN_TIME"]
            pins = [(n.lower().replace("_", "-"), v) for n, v in _UV_PIN.findall(_expand(text, env))]
            rows.append({"line": number, "manager": "pypi", "cutoff": cutoff, "no_deps": "--no-deps" in text,
                         "pins": pins})
        elif re.search(r"\bnpm install\b", text):
            m = re.search(r'npm_config_before="\$\{?([A-Z_]+)\}?"', text)
            cutoff = env[m.group(1)] if m else env["RENDER_PIN_TIME"]
            rows.append({"line": number, "manager": "npm", "cutoff": cutoff, "no_deps": False,
                         "pins": _NPM_PIN.findall(_expand(text, env))})
    return [r for r in rows if r["pins"]]


def missing_worker_files() -> list[str]:
    """Worker files the recipes, gpu_warm and the worker modules name that the hosted render.tgz lacks."""
    sys.path.insert(0, str(IMAGES))
    import bake
    names = set(tarfile.open(fileobj=io.BytesIO(bake.render_tar(bake.KINDS["render-cpu"]))).getnames())
    wanted: set[str] = set()
    sources = [IMAGES / c for c in CALLERS] + sorted(WORKER.glob("*.py"))
    for src in sources:
        if src.exists():
            text = src.read_text(errors="ignore")
            wanted |= set(re.findall(r"worker/([a-z_0-9]+\.py)", text))
            wanted |= {m + ".py" for m in re.findall(r'["/ (]([a-z_0-9]+)\.py\b', text)}
    return sorted(w for w in wanted
                  if (WORKER / w).exists() and w not in UPLOADED_APART | NOT_RUN_YET
                  and f"render/worker/{w}" not in names)


def date_faults(dates: dict[str, str] | None = None) -> list[str]:
    """Rows whose pin has no recorded publish date, or one after the cutoff its row runs under."""
    dates = dates if dates is not None else json.loads(DATES.read_text())
    faults = []
    for row in install_rows():
        for name, version in row["pins"]:
            key = f"{row['manager']}:{name}=={version}"
            when = dates.get(key)
            if not when:
                faults.append(f"line {row['line']}: {key} has no publish date in pin_dates.json "
                              "(python3 preflight.py --dates prints it)")
            elif when > row["cutoff"]:
                faults.append(f"line {row['line']}: {key} was published {when}, after its cutoff {row['cutoff']}; "
                              "give the row its own cutoff (UV_EXCLUDE_NEWER or npm_config_before)")
    return faults


def _published(manager: str, name: str, version: str) -> str:
    if manager == "pypi":
        with urllib.request.urlopen(f"https://pypi.org/pypi/{name}/{version}/json", timeout=30) as r:
            files = json.load(r)["urls"]
        return min(f["upload_time_iso_8601"] for f in files)[:19] + "Z"
    with urllib.request.urlopen(f"https://registry.npmjs.org/{name.replace('/', '%2F')}", timeout=30) as r:
        return json.load(r)["time"][version][:19] + "Z"


def published_dates() -> dict[str, str]:
    out = {}
    for row in install_rows():
        for name, version in row["pins"]:
            key = f"{row['manager']}:{name}=={version}"
            if key not in out:
                out[key] = _published(row["manager"], name, version)
    return dict(sorted(out.items()))


def resolve_faults() -> list[str]:
    """Each uv row resolved with `uv pip compile` under its own cutoff, for the builder's platform and Python."""
    uv = shutil.which("uv")
    if not uv:
        return ["uv is not on PATH: the online pre-flight resolves every uv row with it"]
    faults = []
    for row in install_rows():
        if row["manager"] != "pypi":
            continue
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write("\n".join(f"{n}=={v}" for n, v in row["pins"]) + "\n")
        cmd = [uv, "pip", "compile", f.name, "--python-version", "3.12", "--python-platform", "x86_64-manylinux_2_39",
               "-q", "--exclude-newer", row["cutoff"]] + (["--no-deps"] if row["no_deps"] else [])
        done = subprocess.run(cmd, capture_output=True, text=True)
        Path(f.name).unlink()
        if done.returncode:
            faults.append(f"line {row['line']}: uv cannot resolve under {row['cutoff']}: "
                          + " ".join(done.stderr.split())[:300])
    return faults


def smoke_command_faults() -> list[str]:
    """Every case of the recipe's tool smoke (smoke.py's CASES) has its parameters checked and its command built here,
    the way smoke.py's main() does on the builder (8 Dec 2026: the call lacked ``op``, which measure_command reads, and
    the bake failed 25 minutes in). The hosted flavour: no carries, nothing skipped."""
    import types
    lines = RECIPE.read_text().splitlines()
    start = lines.index("cat > /tmp/toolsmoke/smoke.py <<'PY'") + 1
    end = lines.index("PY", start)
    src = "\n".join(lines[start:end])
    head = src[: src.index("\ndef main(")].replace(
        'json.loads((ROOT / "flavour.json").read_text())', '{"skip": [], "fixture_video": "clip.mp4", "carries": None}')
    if "render" not in sys.modules:  # smoke.py imports the package as `render`, as the image's /opt/render does
        package = types.ModuleType("render")
        package.__path__ = [str(RENDER)]
        sys.modules["render"] = package
    scope: dict = {"__name__": "preflight_smoke"}
    exec(compile(head, "smoke.py", "exec"), scope)
    ops, protocol = scope["ops"], scope["protocol"]
    faults = []
    for op, params, names, _ in scope["CASES"]:
        spec = ops.OPS[op]
        names = ["index.html" if (op == "web.capture" and n == "plain.html") else n for n in names]
        call = types.SimpleNamespace(op=op, params=params, inputs=[{"name": n} for n in names],
                                     slots=[{}] * spec.slot_count)
        try:
            protocol.check_params(spec, params, set(names))
            spec.command(call)
        except Exception as error:  # the builder would stop the bake on this case
            faults.append(f"smoke case {op}: its command does not build: {type(error).__name__}: {error}"[:300])
    if "types.SimpleNamespace(op=op," not in src:
        faults.append("smoke.py's main() builds a call without op; every real call carries it")
    return faults


#: What the GPU bake uploads beside each step's script besides its whole folder (build_gce_image.sh).
STEP_EXTRA = {"ml": (), "gpu": ("gpu_warm.py",)}


def step_input_faults(images: Path = IMAGES) -> list[str]:
    """Each file render_ml.sh and render_gpu.sh read from their folder ("$SET/name") is one the bake uploads: the
    step's whole images/<step>/ folder plus STEP_EXTRA. The 8 Dec GPU bake needed ml/pe-core.txt copied by hand."""
    images, faults = Path(images), []
    for step, extra in STEP_EXTRA.items():
        script = images / f"render_{step}.sh"
        sent = {p.relative_to(images / step).as_posix() for p in (images / step).rglob("*") if p.is_file()} | set(extra)
        for name in sorted(set(re.findall(r'\$SET"?/([A-Za-z0-9_./-]+)', script.read_text()))):
            folder = name.endswith("/")   # "$SET"/models/*.xml: the folder must go up with a file in it
            if not (any(n.startswith(name) for n in sent) if folder else name in sent):
                faults.append(f"{script.name} reads $SET/{name}, which the bake does not upload (images/{step}/ or STEP_EXTRA)")
    return faults


def main(argv: list[str]) -> int:
    if argv[:1] == ["--dates"]:
        print(json.dumps(published_dates(), indent=1))
        return 0
    faults = [f"render.tgz lacks worker/{w}" for w in missing_worker_files()] + date_faults() + smoke_command_faults() + step_input_faults()
    if argv[:1] == ["--online"]:
        recorded = json.loads(DATES.read_text())
        for key, when in published_dates().items():
            if recorded.get(key) and recorded[key] != when:
                faults.append(f"pin_dates.json says {key} was published {recorded[key]}; its registry says {when}")
        faults += resolve_faults()
    for fault in faults:
        print(f"preflight: {fault}", file=sys.stderr)
    print(json.dumps({"preflight": "fail" if faults else "pass", "faults": len(faults),
                      "rows": len(install_rows()), "online": argv[:1] == ["--online"]}))
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
