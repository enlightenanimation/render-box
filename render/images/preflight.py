"""The bake's pre-flight: the faults that cost three bakes on 8 Dec 2026, checked on the operator's machine before any
builder is made (render-engine.md, Machine images).

    python3 preflight.py            offline: every pinned install row in
                                    render_cpu.sh has a publish date in pin_dates.json at or before the cutoff it runs under;
                                    `bash -n` (bash 4+) on every recipe script, the bake script and its here-documents, and on
                                    each recipe row alone; every Python file the recipes and warm cases run compiles; each
                                    warm case's interpreter is in gpu.env and its worker and model files go up; each GPU
                                    step uploads every "$SET/file" it reads
    python3 preflight.py --online   also reads each pin's publish date from PyPI and npm and checks pin_dates.json against
                                    it, and resolves each uv row with `uv pip compile` under its own cutoff (linux x86_64 glibc 2.39, the builder's Ubuntu 24.04,
                                    CPython 3.12), so a transitive pin newer than the cutoff fails here, not on a builder;
                                    asks every pinned download and Hugging Face file for its size (one-byte ranged GET);
                                    and finds every apt name, the NVIDIA 580 server-open GCP modules and their kernel in
                                    Ubuntu 24.04's archive index (about 2-4 min on the Mac)
    python3 preflight.py --warm-imports   the builder's CPU-only check that every warm case's imports load (the bake
                                    runs it after render_gpu.sh, before the cold image)
    python3 preflight.py --machine  on the cloud preflight machine (live/bake_preflight.sh): every pinned download
                                    fetched whole and hashed, the head of every on-demand weight link, and apt-get
                                    install -s over every apt name
    python3 preflight.py --licences every weight set's and baked model's declared licence (ml/models.txt, MANIFEST.json's
                                    weights, weights/*.json), read at its source today and at our pinned revision: exits 1
                                    when one is non-commercial or differs from what we recorded (--online runs it too,
                                    uncached)
    python3 preflight.py --dates    prints pin_dates.json as PyPI and npm give it today (to add a new row's date)
    python3 preflight.py --risk KIND   the rows, smoke ops, GPU steps and warm cases no proven image of KIND ran, against
                                    images/proven/KIND.json (the GCE bake runs those smoke ops' cases first)
    python3 preflight.py --proven KIND IMAGE [LABELS]   the record a proven bake writes to images/proven/KIND.json

The three faults: render.tgz without the runners the smoke cases call (human_build, previs_build, physics: render.tgz now
takes every worker file but the launch side by folder, bake.worker_files); a pin
published after the uv cutoff its row resolves under (MuJoCo 4.1.0, 1 Dec, under the 10 Nov RENDER_PIN_TIME). A row
pins its version; its cutoff is RENDER_PIN_TIME (common.sh) unless the row sets UV_EXCLUDE_NEWER or npm_config_before.
"""
from __future__ import annotations

import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

IMAGES = Path(__file__).resolve().parent
RENDER = IMAGES.parent
WORKER = RENDER / "worker"
RECIPE = IMAGES / "render_cpu.sh"
DATES = IMAGES / "pin_dates.json"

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
            m = re.search(r'UV_EXCLUDE_NEWER="\$\{?([A-Z][A-Z0-9_]*)\}?"', text)
            cutoff = env[m.group(1)] if m else env["RENDER_PIN_TIME"]
            pins = [(n.lower().replace("_", "-"), v) for n, v in _UV_PIN.findall(_expand(text, env))]
            if re.search(r"--find-links /tmp/", text):
                # Built on the builder from a pinned source archive (GeoCalib, LavaSR and its Vocos fork, boxes.py):
                # no registry carries that name and version, so there is no publish date or resolve to check.
                pins = []
            rows.append({"line": number, "manager": "pypi", "cutoff": cutoff, "no_deps": "--no-deps" in text,
                         "pins": pins})
        elif re.search(r"\bnpm install\b", text):
            m = re.search(r'npm_config_before="\$\{?([A-Z][A-Z0-9_]*)\}?"', text)
            cutoff = env[m.group(1)] if m else env["RENDER_PIN_TIME"]
            rows.append({"line": number, "manager": "npm", "cutoff": cutoff, "no_deps": False,
                         "pins": _NPM_PIN.findall(_expand(text, env))})
    return [r for r in rows if r["pins"]]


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


def _read_json(url: str, tries: int = 3, pause: float = 5.0) -> dict:
    """A registry's JSON answer, read again on a timeout or a dropped connection (9 Dec 2026: one PyPI read through the
    Mac's proxy timed out and failed the whole pre-flight); an HTTP error answer is the registry's own and is not."""
    import time
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError:
            raise
        except (OSError, ValueError):   # TimeoutError, URLError and a cut body are OSError or ValueError
            if attempt == tries - 1:
                raise
            time.sleep(pause)


def _published(manager: str, name: str, version: str) -> str:
    if manager == "pypi":
        files = _read_json(f"https://pypi.org/pypi/{name}/{version}/json")["urls"]
        return min(f["upload_time_iso_8601"] for f in files)[:19] + "Z"
    return _read_json(f"https://registry.npmjs.org/{name.replace('/', '%2F')}")["time"][version][:19] + "Z"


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


def smoke_scope() -> dict:
    """The recipe's tool smoke (smoke.py) up to its main(), run here as the hosted flavour (no carries, nothing
    skipped): its CASES, ops and protocol."""
    import types
    lines = RECIPE.read_text().splitlines()
    start = lines.index("cat > /tmp/toolsmoke/smoke.py <<'PY'") + 1
    end = lines.index("PY", start)
    src = "\n".join(lines[start:end])
    head = src[: src.index("\ndef main(")].replace(
        'json.loads((ROOT / "flavour.json").read_text())',
        '{"skip": [], "fixture_video": %r, "carries": None}' % _assigned(IMAGES / "carries" / "hosted.env")["RENDER_FIXTURE_VIDEO"])
    if "render" not in sys.modules:  # smoke.py imports the package as `render`, as the image's /opt/render does
        package = types.ModuleType("render")
        package.__path__ = [str(RENDER)]
        sys.modules["render"] = package
    scope: dict = {"__name__": "preflight_smoke", "__source__": src}
    exec(compile(head, "smoke.py", "exec"), scope)
    return scope


def smoke_command_faults() -> list[str]:
    """Every case of the recipe's tool smoke (smoke.py's CASES) has its parameters checked and its command built here,
    the way smoke.py's main() does on the builder (8 Dec 2026: the call lacked ``op``, which measure_command reads, and
    the bake failed 25 minutes in). The hosted flavour: no carries, nothing skipped."""
    import types
    scope = smoke_scope()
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
    if "types.SimpleNamespace(op=op," not in scope["__source__"]:
        faults.append("smoke.py's main() builds a call without op; every real call carries it")
    return faults


def _fingerprint(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, default=str).encode()).hexdigest()


def case_fingerprints() -> dict[str, list[str]]:
    """Each smoke op's cases, as fingerprints of (op, params, inputs, outputs)."""
    out: dict[str, set[str]] = {}
    for case in smoke_scope()["CASES"]:
        out.setdefault(case[0], set()).add(_fingerprint(list(case)))
    return {op: sorted(f) for op, f in out.items()}


def warm_fingerprints() -> dict[str, str]:
    """Each GPU cache-warm case (gpu_warm.CASES) as a fingerprint of its interpreter, script and argv."""
    sys.path.insert(0, str(IMAGES))
    import gpu_warm
    return {name: _fingerprint(list(case)) for name, case in gpu_warm.CASES.items()}


def image_labels(text: str) -> dict[str, str]:
    """``{key: value}`` from the ``,key=value,...`` image_labels.py prints (empty when the bake proved none)."""
    return dict(part.split("=", 1) for part in text.split(",") if "=" in part)


#: The labels every made image carries for the bake's own bookkeeping, never a model label (build_gce_image.sh's
#: ``images create``): a record read from an image's labels leaves them out.
BOOKKEEPING_LABELS = frozenset({"purpose", "kind", "stands-for", "keep-until"})


def model_labels_of(image: dict) -> str:
    """The ``,key=value,...`` model labels of a made image, from its ``gcloud compute images describe --format=json``
    document: what its bake applied (image_labels.py, ``grown-from``, ``gpu-<type>=proved``) without the bookkeeping.
    One source for the proven record, whether the image was proved by its bake or by a later ``--verify-only``."""
    labels = {**description_labels(image.get("description") or ""), **(image.get("labels") or {})}
    return "".join(f",{k}={v}" for k, v in sorted(labels.items()) if k not in BOOKKEEPING_LABELS)


def description_labels(description: str) -> dict[str, str]:
    """The op labels an image carries in its description after ``op-labels:`` (build_gce_image.sh: Google allows an
    image 64 labels, fewer than the ops line eleven proves). The gateway reads the same text (tiers/gce.image_labels)."""
    _, mark, rest = description.partition("op-labels:")
    return dict(pair.split("=", 1) for pair in rest.strip().split(",") if "=" in pair) if mark else {}


def proven_record(kind: str, image: str = "", labels: str = "") -> dict:
    """What this checkout bakes, in the form images/proven/KIND.json keeps for the last proven image, with the model
    labels its bake wrote (image_labels.py): the gateway lists an op with an image_label only where its image carries
    that label, and docs/index/build_index.py counts the operations an agent can call from the same labels."""
    sys.path.insert(0, str(IMAGES))
    import gce_bake
    doc = {"kind": kind, "image": image, "labels": image_labels(labels),
           "rows": gce_bake.row_fingerprints(RECIPE.read_text()), "cases": case_fingerprints(), "package": package_hashes()}
    if kind == "gpu":
        doc["steps"] = gce_bake.step_fingerprints(IMAGES)
        doc["warm"] = warm_fingerprints()
    return doc


def package_hashes(tar: bytes | None = None) -> dict[str, str]:
    """{arcname: sha256} of render.tgz's files (bake.render_tar of render-cpu), as the image unpacks them in /opt/render."""
    if tar is None:
        sys.path.insert(0, str(IMAGES))
        import bake
        tar = bake.render_tar(bake.KINDS["render-cpu"])
    with tarfile.open(fileobj=io.BytesIO(tar)) as t:
        return {m.name: hashlib.sha256(t.extractfile(m).read()).hexdigest() for m in t.getmembers() if m.isfile()}


#: The canary's payload goes in the machine's metadata, which holds at most 512 KB in all (256 KB a value), counted
#: here as 512,000 bytes. The payload is every value but the startup script (build_gce_image.sh's canary boot, about
#: 4.3 KB) and the key list, for which CANARY_STARTUP_ROOM is kept. 11 Dec 2026: the old 440,000-byte line, 72 KB
#: short of the real one, skipped pair 6's canary at 468,117 bytes, and the bake went on without it.
METADATA_MAX = 512_000
CANARY_STARTUP_ROOM = 8_000
# smoke.py's fixtures made from /tmp/whisper-speech.wav, which only the build has (render_cpu.sh removes it).
BUILD_ONLY_FIXTURES = {"speech.wav", "speech_a.wav", "speech_b.wav"}
CANARY_PAYLOAD_MAX = METADATA_MAX - CANARY_STARTUP_ROOM
CANARY_VALUE = 200_000


def op_image_labels() -> dict[str, str]:
    """{op: "key=value"} for every row that names an ``image_label``, from the engine's own table in this tree."""
    sys.path.insert(0, str(IMAGES))
    import bake  # noqa: PLC0415
    return {name: f"{spec.image_label[0]}={spec.image_label[1]}"
            for name, spec in bake.engine("ops").OPS.items() if spec.image_label}


def canary_plan(proven: dict | None, cases: dict | None = None, package: dict | None = None,
                op_labels: dict[str, str] | None = None) -> dict:
    """What the canary smoke runs on the last proven CPU image with this checkout's render package: ``new`` ops (no
    case on the proven image: their tools may not be there) are not run, nor ``needs_label`` ops, whose row now names an
    image label the proven image lacks (10 Dec 2026: music.render's ``surge`` and sound.spatial's ``hrtf`` cases failed
    on an image without surgepy or the SADIE set), so a canary failure is always a regression; when any package file
    changed, every other op runs its fixture (nearly every op goes through the shared worker/tool_run.py), else only the
    ops whose cases changed. ``image`` is None (with ``why``) when there is no proven record to compare with."""
    if not proven or not proven.get("image") or "package" not in proven:
        return {"image": None, "why": "no proven CPU record with its package (images/proven/cpu.json)", "smoke": [],
                "new": [], "files": [], "build_only": [], "needs_label": {}}
    cases = cases if cases is not None else case_fingerprints()
    package = package if package is not None else package_hashes()
    old_cases, old_package = proven.get("cases") or {}, proven["package"]
    files = sorted(n for n, h in package.items() if old_package.get(n) != h)
    new = sorted(op for op in cases if op not in old_cases)
    run = {op for op in cases if op in old_cases and (files or set(cases[op]) != set(old_cases[op]))}
    op_labels = op_labels if op_labels is not None else op_image_labels()
    held = {f"{k}={v}" for k, v in (proven.get("labels") or {}).items()}
    needs_label = {op: op_labels[op] for op in sorted(run) if op in op_labels and op_labels[op] not in held}
    run -= set(needs_label)
    # A case whose input another op writes into the fixtures (smoke.blend from human.build) runs only with that op.
    made_by = smoke_producers()
    changed = True
    while changed:
        changed = False
        for op, _params, names, _wanted in smoke_scope()["CASES"]:
            if op in run and any(made_by.get(n, op) not in run for n in names):
                run.discard(op)
                changed = True
    # The speech fixtures come from the build's whisper.cpp sample, which the image does not keep: their ops run only on
    # the builder (8 Dec 2026: fixture() died on the missing sample and the canary passed with nothing run).
    build_only = sorted(op for op, _params, names, _wanted in smoke_scope()["CASES"]
                        if op in run and set(names) & BUILD_ONLY_FIXTURES)
    run -= set(build_only)
    return {"image": proven["image"], "smoke": sorted(run), "new": new, "files": files, "build_only": sorted(set(build_only)),
            "needs_label": needs_label}


def smoke_producers() -> dict[str, str]:
    """{fixture name: op} for the fixtures a passing case writes for a later one (``if op == "human.build" ...``
    followed by ``shutil.copyfile(work / "out" / ..., shared / "smoke.blend")`` in smoke.py, or a Blender export to
    ``"--", str(shared / "head.obj")]``)."""
    made, op = {}, None
    for line in smoke_source().splitlines():
        m = re.search(r'if op == "([a-z_.]+)"', line)
        if m:
            op = m.group(1)
        m = re.search(r'shutil\.copyfile\(work / "out" / "[^"]+", shared / "([^"]+)"\)', line) \
            or re.search(r'"--", str\(shared / "([^"]+)"\)\]', line)   # a Blender export's output (head.obj)
        if m and op:
            made[m.group(1)] = op
    return made


def smoke_source() -> str:
    """The recipe's tool smoke, smoke.py, as render_cpu.sh writes it."""
    lines = RECIPE.read_text().splitlines()
    start = lines.index("cat > /tmp/toolsmoke/smoke.py <<'PY'") + 1
    return "\n".join(lines[start: lines.index("PY", start)]) + "\n"


def canary_payload(plan: dict, folder: Path, tar: bytes | None = None) -> list[str]:
    """Writes the canary's metadata values into ``folder`` (smoke.py, its flavour and the changed package files, each
    xz and base64, the package split into values of at most CANARY_VALUE) and returns the keys the machine is made
    with. 14 Dec 2026: candidate six's package was 607,234 bytes, more than the metadata holds at once, so the parts
    go in rounds (Bell: never skip the canary, never raise the limit): the machine starts with smoke.py, its flavour,
    ``canary-pkg-count`` and as many parts as fit; ``plan["later"]`` lists the rounds of part keys the bake adds once
    the machine has said ``CANARY_GOT`` for each earlier part, each round within the limit. Raises ValueError when
    smoke.py, its flavour and one part are more than the metadata holds."""
    import base64
    import lzma
    if tar is None:
        sys.path.insert(0, str(IMAGES))
        import bake
        tar = bake.render_tar(bake.KINDS["render-cpu"])
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    wanted = set(plan["files"])
    out = io.BytesIO()
    with tarfile.open(fileobj=io.BytesIO(tar)) as src, tarfile.open(fileobj=out, mode="w") as dst:
        for m in src.getmembers():
            if m.name in wanted:
                dst.addfile(m, src.extractfile(m) if m.isfile() else None)
    every = sorted({c[0] for c in smoke_scope()["CASES"]})
    # The proven image's own flavour, as render_cpu.sh writes it from carries/hosted.env (the GCE CPU image's): its
    # fixture clip's encoder and its skips. Only the apt-FFmpeg flavour runs as the hosted image (carries None).
    hosted = _assigned(IMAGES / "carries" / "hosted.env")
    if hosted.get("RENDER_FFMPEG") != "apt":
        raise ValueError("the canary runs only the apt-FFmpeg flavour (carries/hosted.env RENDER_FFMPEG)")
    flavour = {"skip": sorted({op for op in every if op not in plan["smoke"]} | set(hosted.get("RENDER_SMOKE_SKIP", "").split())),
               "fixture_video": hosted["RENDER_FIXTURE_VIDEO"], "carries": None, "first": []}
    pack = lambda data: base64.b64encode(lzma.compress(data, preset=9)).decode()
    values = {"canary-smoke": pack(smoke_source().encode()), "canary-flavour": json.dumps(flavour)}
    package = pack(out.getvalue())
    parts = {f"canary-pkg-{k // CANARY_VALUE}": package[k: k + CANARY_VALUE]
             for k in range(0, max(len(package), 1), CANARY_VALUE)}
    values["canary-pkg-count"] = str(len(parts))
    room = CANARY_PAYLOAD_MAX - sum(len(v) for v in values.values())
    if room < CANARY_VALUE:
        raise ValueError(f"the canary's payload is {sum(len(v) for v in values.values()) + CANARY_VALUE} bytes at "
                         f"least; the machine's metadata holds {CANARY_PAYLOAD_MAX}")
    rounds, held, size = [[]], room, 0
    for key, value in parts.items():
        if size + len(value) > held:
            rounds.append([])
            held, size = CANARY_PAYLOAD_MAX, 0
        rounds[-1].append(key)
        size += len(value)
    for key, value in {**values, **parts}.items():
        (folder / key).write_text(value)
    plan["later"] = rounds[1:]
    return list(values) + rounds[0]


def risk(kind: str, proven: dict | None = None) -> dict:
    """The rows, smoke ops, builder steps and warm cases no proven image of the kind ran (new, or changed since).
    ``smoke_first`` is what the GCE bake runs first in the tool smoke."""
    sys.path.insert(0, str(IMAGES))
    import gce_bake
    if proven is None:
        try:
            proven = json.loads(gce_bake.proven_path(kind, IMAGES).read_text())
        except (OSError, ValueError):
            proven = {}
    now = proven_record(kind)
    cases = proven.get("cases") or {}
    out = {"proven": proven.get("image") or None,
           "rows": [k for k, v in now["rows"].items() if (proven.get("rows") or {}).get(k) != v],
           # With no proven record every case is new: the smoke keeps its own order.
           "smoke_first": [op for op, f in now["cases"].items() if proven and set(f) - set(cases.get(op) or [])]}
    if kind == "gpu":
        out["steps"] = [k for k, v in now["steps"].items() if (proven.get("steps") or {}).get(k) != v]
        out["warm"] = [k for k, v in now["warm"].items() if (proven.get("warm") or {}).get(k) != v]
    return out


#: Every shell script a bake runs (images/), and the bake script whose here-documents run on the builder and the warm
#: and verify machines.
SCRIPTS = ("common.sh", "render_cpu.sh", "render_ml.sh", "render_gpu.sh", "gpu_start.sh", "gpu_tools.sh", "agent.sh")
BUILD = RENDER / "live" / "build_gce_image.sh"
_HEREDOC = re.compile(r"<<(-?)'([A-Za-z_]+)'")


def heredocs(text: str) -> list[tuple[str, int, str]]:
    """(delimiter, line of the opener, body) of every quoted here-document in a shell text, nested ones too."""
    lines, out = text.split("\n"), []
    for number, line in enumerate(lines):
        for m in _HEREDOC.finditer(line):
            dash, delim = m.groups()
            for end in range(number + 1, len(lines)):
                if (lines[end].lstrip("\t") if dash else lines[end]) == delim:
                    out.append((delim, number + 1, "\n".join(lines[number + 1: end])))
                    break
    return out


def bash_faults() -> list[str]:
    """``bash -n`` (bash 4 or later, as the builder's) on every recipe script, the bake script, its builder, warm and
    verify scripts, and every row of render_cpu.sh on its own (a row that does not parse alone runs the recipe whole)."""
    sys.path.insert(0, str(IMAGES))
    import gce_bake
    bash = gce_bake.modern_bash()
    if not bash:
        return []  # macOS's bash 3.2 misreads bash 5 text: the VM's local_check runs this
    texts = [(name, (IMAGES / name).read_text()) for name in SCRIPTS if (IMAGES / name).exists()]
    build = BUILD.read_text()
    texts.append(("live/build_gce_image.sh", build))
    texts += [(f"build_gce_image.sh {d} (line {n})", body) for d, n, body in heredocs(build) if d != "PY"]
    faults = [f"bash -n: {name} does not parse" for name, text in texts if not gce_bake.parses(text + "\n", bash)]
    recipe = RECIPE.read_text()
    if len(gce_bake.recipe_rows(recipe, bash)) == 1 and recipe.count('\necho "== ') > 1:
        faults.append("render_cpu.sh does not split into rows: a row does not parse alone, so a resume reruns the recipe whole")
    return faults


#: `set -o pipefail` in any spelling: set -euo pipefail, set -Eeuo pipefail, set -o pipefail.
_PIPEFAIL = re.compile(r"^\s*set\s+(?:-\w*o\s+pipefail\b|.*\s-o\s+pipefail\b)")
#: A pipe into a reader that can stop before its input ends: grep -q, -m or -l (or their long names) and head.
_EARLY_STOP = re.compile(r"(?<!\|)\|(?!\|)\s*(grep(?:\s+-[A-Za-z]+)*?\s+-[A-Za-z]*[qml][A-Za-z]*\b"
                         r"|grep\b[^|]*\s--(?:quiet|silent|max-count|files-with-matches)\b|head\b)")
#: A single pipe (not ``||``), and a producer asked for its help text.
_PIPE = re.compile(r"(?<!\|)\|(?!\|)")
_HELP = re.compile(r"(?:^|\s)-{1,2}help\b")
#: Where a pipeline's first command begins on a line.
_COMMAND_START = re.compile(r"\$\(|`|&&|\|\||;|\bif\b|\bthen\b|!\s")


def shell_scopes(name: str, text: str) -> list[tuple[str, int, str]]:
    """(name, first line, text) of a shell text and of each of its quoted here-documents but Python's: each is its own
    script, so a ``set -o pipefail`` holds only where it is written. The outer text keeps its line numbers, each
    here-document's lines left blank in it."""
    lines, docs = text.split("\n"), heredocs(text)
    inner = {n + k for _d, n, body in docs for k in range(body.count("\n") + 1)}
    outer = "\n".join("" if i in inner else line for i, line in enumerate(lines))
    return [(name, 1, outer)] + [(f"{name} {d}", n + 1, body) for d, n, body in docs if d != "PY"]


def pipe_faults(texts: list[tuple[str, str]] | None = None) -> list[str]:
    """No reader that stops early takes a producer's output under pipefail. ``grep -q`` (or -m, -l) and ``head`` exit
    at their answer; the producer's next write then dies of SIGPIPE, and pipefail fails a pipeline whose answer was
    yes (8 Dec 2026: ``ldconfig -p | grep -q libnvoptix`` failed a present library once the ML and GPU sets made the
    list long, and killed a GPU bake's driver step). Read the whole stream: ``grep PATTERN >/dev/null``, ``sed -n 1p``.
    A pipeline that starts with echo or printf writes once and is left alone. Nor is a ``--help`` piped under pipefail:
    many tools exit non-zero after their help, unless ``|| true`` follows it (10 Dec 2026: ``aliceVision_globalSfM --help | grep`` failed render_cpu.sh's
    AliceVision row and render-box#22's Docker door though grep matched)."""
    if texts is None:
        sys.path.insert(0, str(IMAGES))
        import gce_bake
        texts = [(name, (IMAGES / name).read_text()) for name in SCRIPTS if (IMAGES / name).exists()]
        texts += [("live/build_gce_image.sh", BUILD.read_text()), ("gce_bake.RUNNER", gce_bake.RUNNER)]
    faults = []
    for name, text in texts:
        for scope, first, body in shell_scopes(name, text):
            on = False
            for number, line in enumerate(body.split("\n"), first):
                if line.lstrip().startswith("#"):
                    continue
                on = on or bool(_PIPEFAIL.match(line))
                if not on:
                    continue
                for stop in _EARLY_STOP.finditer(line):
                    producer = _COMMAND_START.split(line[:stop.start()])[-1].strip()
                    if not re.match(r"(?:echo|printf)\b", producer):
                        faults.append(f"{scope} line {number}: `{stop.group(1).strip()}` stops reading before its producer "
                                      "ends, and under pipefail the producer's SIGPIPE fails the pipeline; read the whole "
                                      "stream (grep PATTERN >/dev/null, sed -n 1p)")
                for pipe in _PIPE.finditer(line):
                    producer = _COMMAND_START.split(line[:pipe.start()])[-1].strip()
                    if _HELP.search(producer) and not re.search(r"\|\|\s*(?:true|:)(?:\W|$)", line[pipe.end():]):
                        faults.append(f"{scope} line {number}: `{producer[:80]}` is piped under pipefail, and many tools "
                                      "exit non-zero after printing their help, so the pipeline fails even when the "
                                      "reader matches; capture it first (out=\"$(tool --help 2>&1 || true)\") and test that")
                        break
    return faults


_CLONE = re.compile(r"\bgit\s+clone\b(?P<args>[^;&|]*)")
_FUNCTION = re.compile(r"^\s*(?:function\s+)?[A-Za-z_][A-Za-z0-9_]*\s*\(\)\s*\{")


def clone_faults(texts: list[tuple[str, str]] | None = None) -> list[str]:
    """Every ``git clone`` in a recipe first removes its destination (``rm -rf DEST``, or a folder holding it, earlier in
    the same function or recipe). A resume re-runs the row a stopped bake cut mid-clone, and git refuses a path that is
    not empty (10 Dec 2026: ``destination path '/tmp/whisper.cpp' already exists``, row 009 exit 128 after 0 s)."""
    if texts is None:
        texts = [(name, (IMAGES / name).read_text()) for name in SCRIPTS if (IMAGES / name).exists()]
    faults = []
    for name, text in texts:
        lines = text.split("\n")
        for number, line in enumerate(lines, 1):
            if line.lstrip().startswith("#"):
                continue
            clone = _CLONE.search(line)
            if not clone:
                continue
            words = [w for w in clone.group("args").replace("\\", " ").split() if not w.startswith("-")]
            if len(words) < 2:
                continue
            dest = words[-1].strip("\"'")
            start = number - 1
            while start > 0 and not _FUNCTION.match(lines[start - 1]):
                start -= 1
            removed = [m.group(1).strip("\"'") for earlier in lines[start:number]
                       for m in re.finditer(r"\brm\s+-[a-z]*r[a-z]*f?[a-z]*\s+([^\s;&|]+)", earlier)]
            if not any(dest == path or dest.startswith(path.rstrip("/") + "/") for path in removed):
                faults.append(f"{name} line {number}: `git clone` into {dest} without removing it first; a resume re-runs "
                              f"the row a stopped bake cut mid-clone, and git refuses a path that is not empty: "
                              f"rm -rf {dest} before it")
    return faults


def serial_faults(build: str | None = None) -> list[str]:
    """A machine's answer is read whole from its serial port. The port has other writers (the startup-script runner's
    copy of each line, the journal's console records), and a record can land inside a line (8 Dec 2026: a verify's
    VERIFY_DONE cut by "kernel: fbcon: Taking over console"). So every startup script the bake writes lowers the
    kernel's console level (``dmesg -n 1``) before its first line, one that writes through ``tee`` and exits waits for
    tee on its way out (10 Dec 2026: pair 4's verify lost VERIFY_DONE when the startup service ended tee first), and the
    Mac reads a JSON answer only through verify_report (``last_json``, ``--json``), never with a regex or sed of its own."""
    build = build if build is not None else BUILD.read_text()
    faults = []
    started = {m.group(1) for m in re.finditer(r'startup-script=([^,"\s]+)', build)}
    for delim, number, body in heredocs(build):
        written = re.search(r'cat\s*>\s*"?([^"\s]+)"?\s*<<-?\'' + re.escape(delim) + "'", build)
        if not written or written.group(1) not in started:
            continue
        if not re.search(r"^\s*dmesg -n 1\b", body, re.M):
            faults.append(f"build_gce_image.sh {delim} (line {number}): a startup script without `dmesg -n 1`: a console "
                          "record can land inside its answer on the serial port")
        tees = re.search(r"^\s*exec > >\(tee\b", body, re.M)
        waits = re.search(r"^\s*tee_pid=\$!\s*$", body, re.M) and \
            re.search(r"""^\s*trap 'exec >&- 2>&-; wait "\$tee_pid"' EXIT\s*$""", body, re.M)
        endless = re.search(r"^\s*while :; do sleep \d+; done\s*$", body, re.M)
        if tees and not waits and not endless:
            faults.append(f"build_gce_image.sh {delim} (line {number}): a startup script that writes through tee and "
                          "exits without waiting for it: its last line can be lost when the startup service ends tee "
                          "(tee_pid=$!, then trap 'exec >&- 2>&-; wait \"$tee_pid\"' EXIT)")
    readers = re.findall(r"sed -n 's/\.\*[A-Z_]+ //p'", build)
    readers += [line.strip() for line in build.split("\n") if r"(\{.*\})" in line]
    faults += [f"build_gce_image.sh: `{r[:80]}` reads a JSON answer off the serial port itself; read it with "
               "verify_report.last_json (python3 verify_report.py --json MARKER FILE)" for r in readers]
    return faults


def compile_faults() -> list[str]:
    """Every Python file the recipes and the warm run: the worker package render.tgz carries, the images' own scripts,
    each quoted Python here-document in the recipes and the bake script, and each warm case's script."""
    faults = []
    sources = [(str(p.relative_to(RENDER)), p.read_text()) for p in sorted(WORKER.glob("*.py"))]
    sources += [(p.name, p.read_text()) for p in sorted(IMAGES.glob("*.py"))]
    for name in (*SCRIPTS, "../live/build_gce_image.sh"):
        path = IMAGES / name
        if path.exists():
            sources += [(f"{path.name} PY at line {n}", body) for d, n, body in heredocs(path.read_text()) if d == "PY"]
    sys.path.insert(0, str(IMAGES))
    import gpu_warm
    sources += [(f"gpu_warm case {name}", case[1]) for name, case in gpu_warm.CASES.items()]
    for name, text in sources:
        try:
            compile(text, name, "exec")
        except SyntaxError as error:
            faults.append(f"python: {name} does not compile: {error.msg} (line {error.lineno})")
    return faults


def warm_faults() -> list[str]:
    """Each warm case's interpreter is a name gpu.env defines (render_gpu.sh writes it) or a path, every worker file its
    script runs is in render.tgz, and every model file it names is in images/gpu/models."""
    sys.path.insert(0, str(IMAGES))
    import bake
    import gpu_warm
    names = set(tarfile.open(fileobj=io.BytesIO(bake.render_tar(bake.KINDS["render-cpu"]))).getnames())
    gpu_set = (IMAGES / "render_gpu.sh").read_text()
    faults = []
    for case, (python, script, argv) in gpu_warm.CASES.items():
        if not python.startswith("/") and not re.search(rf"^\s*{re.escape(python)}=", gpu_set, re.M):
            faults.append(f"warm case {case}: its interpreter {python} is not in gpu.env (render_gpu.sh)")
        for worker in re.findall(r"worker/([a-z_0-9]+\.py)", script):
            if f"render/worker/{worker}" not in names:
                faults.append(f"warm case {case}: render.tgz lacks worker/{worker}")
        for arg in argv:
            if arg.startswith(gpu_warm.MODELS) and not (IMAGES / "gpu" / "models" / Path(arg).name).exists():
                faults.append(f"warm case {case}: images/gpu/models has no {Path(arg).name}")
    return faults


def weight_faults(folder: Path | None = None) -> list[str]:
    """Each on-demand weight set's manifest (images/weights/*.json) names its publisher, licence and licence address,
    its operations, and for every file an address, a sha256 and a size (weightsets.manifest_faults): a set the mirror
    step could not check, or the engine could not sign, is refused before any machine."""
    sys.path.insert(0, str(IMAGES.parent))
    import weightsets
    return [f"weights: {fault}" for fault in weightsets.folder_faults(folder if folder is not None else IMAGES / "weights")]


def step_input_faults(images: Path = IMAGES) -> list[str]:
    """Each file render_ml.sh and render_gpu.sh read from their folder ("$SET/name") is one the bake uploads beside
    them (gce_bake.step_files): the 8 Dec GPU bake needed a hand copy of ml/pe-core.txt."""
    sys.path.insert(0, str(IMAGES))   # this checkout's gce_bake, whichever images folder is checked
    import gce_bake
    faults = []
    for step in gce_bake.STEP_EXTRA:
        script = images / f"render_{step}.sh"
        sent = {p.name if p.parent == images else p.relative_to(images / step).as_posix() for p in gce_bake.step_files(step, images)}
        for name in sorted(set(re.findall(r'\$SET"?/([A-Za-z0-9_./-]+)', script.read_text()))):
            folder = name.endswith("/")   # "$SET"/models/*.xml: the folder must go up with a file in it
            if not (any(n.startswith(name) for n in sent) if folder else name in sent):
                faults.append(f"{script.name} reads $SET/{name}, which the bake does not upload (images/{step}/ or STEP_EXTRA)")
    return faults


def warm_import_script() -> str:
    """The builder's CPU-only check, right after render_gpu.sh: every module each warm case imports loads in that
    case's interpreter (gpu.env's names resolved), with no GPU, so a missing package fails before the cold image."""
    sys.path.insert(0, str(IMAGES))
    import gpu_warm
    out = ["#!/usr/bin/env bash", "set -uo pipefail", "set -a; . /etc/render/gpu.env; set +a", "export CUDA_VISIBLE_DEVICES=", "fail=0"]
    for case, (python, script, _argv) in gpu_warm.CASES.items():
        imports = [line for line in script.split("\n") if re.match(r"(import|from) [A-Za-z_]", line)]
        if not imports:
            continue
        py = python if python.startswith("/") else f"${{{python}}}"
        out += [f'if "{py}" - <<\'IMPORTS\'', *imports, "IMPORTS", f"then echo \"WARM_IMPORT_OK {case}\"",
                f"else echo \"WARM_IMPORT_FAIL {case} ({py})\"; fail=1; fi"]
    out.append('exit "$fail"')
    return "\n".join(out) + "\n"


def _assigned(path: Path) -> dict[str, str]:
    """NAME=value and NAME="value with spaces" lines, expanded against the recipe's plain variables."""
    env, out = variables(), {}
    for line in path.read_text().splitlines():
        m = re.match(r'^([A-Z][A-Z0-9_]*)=(?:"([^"]*)"|(\S+))', line.strip())
        if m:
            out[m.group(1)] = _expand(m.group(2) if m.group(2) is not None else m.group(3), env)
    return out


def downloads() -> list[tuple[str, int | None]]:
    """(url, bytes or None) of every pinned download: the recipe's *_URL rows (with their *_BYTES), each Hugging Face
    file of a *_REPO / *_REVISION / *_FILES row, and every weight of the ML set (ml/models.txt)."""
    v, text = _assigned(RECIPE), RECIPE.read_text()
    out = []
    for name, url in v.items():
        if name.endswith("_URL") and url.startswith("https://") and "$" not in url:
            size = v.get(name[: -len("_URL")] + "_BYTES", "")
            out.append((url, int(size) if size.isdigit() else None))
    for name, repo in v.items():
        if name.endswith("_REPO"):
            stem = name[: -len("_REPO")]
            revision, files = v.get(stem + "_REVISION"), v.get(stem + "_FILES", "")
            # The folder inside the repo is the one the recipe's own resolve URL names (OpenVoice: converter/).
            where = re.search(rf"\$\{{?{stem}_REPO\}}?/resolve/\$\{{?{stem}_REVISION\}}?/([^\"$\s]*)\$", text)
            folder = where.group(1) if where else ""
            for entry in files.split() if revision else []:
                file, size, _sha = entry.split(":")
                out.append((f"https://huggingface.co/{repo}/resolve/{revision}/{folder}{file}", int(size)))
    models = IMAGES / "ml" / "models.txt"
    for line in models.read_text().splitlines() if models.exists() else []:
        fields = line.split()
        if len(fields) >= 6 and not line.startswith("#") and fields[-1].startswith("https://"):
            out.append((fields[-1], int(fields[2])))
    return sorted(set(out))


def _probe(url: str) -> tuple[int, int | None]:
    """(status, total bytes) of a one-byte ranged GET (some hosts refuse HEAD), following redirects."""
    request = urllib.request.Request(url, headers={"Range": "bytes=0-0", "User-Agent": "render-bake-preflight"})
    try:
        with urllib.request.urlopen(request, timeout=30) as r:
            total = (r.headers.get("Content-Range") or "").rpartition("/")[2]
            size = int(total) if total.isdigit() else (int(r.headers["Content-Length"]) if r.status == 200 and r.headers.get("Content-Length") else None)
            return r.status, size
    except urllib.error.HTTPError as error:
        return error.code, None


def download_faults(probe=_probe, pause: float = 3.0) -> list[str]:
    from concurrent.futures import ThreadPoolExecutor
    rows = downloads()
    with ThreadPoolExecutor(8) as pool:
        answers = list(pool.map(lambda row: _safe(probe, row[0], pause), rows))
    faults = []
    for (url, size), (status, got) in zip(rows, answers):
        if status not in (200, 206):
            faults.append(f"download {url} answers {status}")
        elif size is not None and got is not None and got != size:
            faults.append(f"download {url} is {got} bytes; the recipe pins {size}")
    return faults


def _safe(probe, url, pause: float = 3.0, tries: int = 3):
    """The probe's answer; a host that does not answer (TLS or socket error, not an HTTP status) is asked three times,
    since the Mac's proxy drops a handshake now and then, and is a named fault only when all three fail."""
    import time
    for attempt in range(tries):
        try:
            return probe(url)
        except Exception as error:
            if attempt == tries - 1:
                return f"{type(error).__name__}: {error}"[:120], None
            time.sleep(pause * (attempt + 1))


#: The archive the builder's Ubuntu reads: 24.04 (noble), amd64, every pocket and component.
UBUNTU = "http://archive.ubuntu.com/ubuntu/dists/{suite}/{component}/binary-amd64/Packages.gz"
SUITES = ("noble", "noble-updates", "noble-security")
COMPONENTS = ("main", "restricted", "universe", "multiverse")


def apt_index(cache: Path | None = None, max_age_s: int = 86400) -> dict[str, dict]:
    """{package: {"version", "depends", "provides"}} from noble's Packages indexes (cached a day in images/out/apt-index)."""
    import gzip
    import time
    cache = cache or IMAGES / "out" / "apt-index"
    cache.mkdir(parents=True, exist_ok=True)
    out: dict[str, dict] = {}
    for suite in SUITES:
        for component in COMPONENTS:
            path = cache / f"{suite}-{component}.gz"
            if not path.exists() or time.time() - path.stat().st_mtime > max_age_s:
                with urllib.request.urlopen(UBUNTU.format(suite=suite, component=component), timeout=120) as r:
                    path.write_bytes(r.read())
            for stanza in gzip.decompress(path.read_bytes()).decode(errors="replace").split("\n\n"):
                fields = dict(re.findall(r"^([A-Za-z-]+): (.*)$", stanza, re.M))
                if "Package" in fields:
                    row = out.setdefault(fields["Package"], {"version": "", "depends": "", "provides": ""})
                    row.update({"depends": fields.get("Depends", row["depends"]), "provides": fields.get("Provides", row["provides"])})
                    row["version"] = max(row["version"], fields.get("Version", ""))
    return out


def apt_names() -> list[str]:
    """The packages the hosted recipe must install: its CORE, TOOLS_APT and BUILD lists, its FFmpeg (the hosted flavour's
    apt build) and every literal apt_install word. The t64 pairs it picks between at run time are left out."""
    v = _assigned(RECIPE)
    names = set((v.get("CORE", "") + " " + v.get("TOOLS_APT", "") + " " + v.get("BUILD", "")).split())
    if _assigned(IMAGES / "carries" / "hosted.env").get("RENDER_FFMPEG") == "apt":
        names.add("ffmpeg")
    for line in RECIPE.read_text().splitlines():
        m = re.match(r"\s*(?:if .*then )?apt_install ((?:[a-z0-9][a-z0-9.+\-]+ ?)+)(?:;|$)", line)
        if m:
            names |= set(m.group(1).split())
    return sorted(names)


def driver_packages(branch: str = "580-server-open:580-server") -> list[str]:
    """The GPU image's NVIDIA packages (build_gce_image.sh's bake_gpu_and_trim.sh): the GCP kernel modules and the user space."""
    mods, user = branch.split(":")
    return [f"linux-modules-nvidia-{mods}-gcp", f"nvidia-utils-{user}", f"nvidia-compute-utils-{user}",
            f"libnvidia-compute-{user}", f"libnvidia-gl-{user}"]


def apt_faults(index: dict[str, dict] | None = None, kind: str = "gpu") -> list[str]:
    """Every package name the recipe and the driver step install, against the archive's index; and the driver's module
    package for the GCP kernel the image would boot (the meta package's dependency) is there with that kernel."""
    index = index if index is not None else apt_index()
    provided = {p.split()[0] for row in index.values() for p in row["provides"].split(",") if p.strip()}
    wanted = apt_names() + (driver_packages() if kind == "gpu" else [])
    faults = [f"apt: noble has no package {name}" for name in wanted if name not in index and name not in provided]
    if kind == "gpu":
        meta = index.get(driver_packages()[0], {})
        abi = re.findall(r"linux-modules-nvidia-580-server-open-(\d[\w.\-]*-gcp)", meta.get("depends", ""))
        if not abi:
            faults.append("apt: linux-modules-nvidia-580-server-open-gcp names no kernel's module package")
        for kernel in abi[:1]:
            for name in (f"linux-modules-nvidia-580-server-open-{kernel}", f"linux-image-{kernel}"):
                if name not in index:
                    faults.append(f"apt: noble has no {name}, which the driver's module package needs")
    return faults


#: How long a passed online pre-flight stands for the same pins, downloads and apt names (images/out/preflight-online/).
#: The registries' dates and the resolves do not change for the same pins; a download or the apt archive can, so a pass
#: is reused for half a day at most.
ONLINE_FRESH_S = 12 * 3600
ONLINE_MARKS = IMAGES / "out" / "preflight-online"


def online_key() -> str:
    """What the online pre-flight reads, hashed: every pinned install row with its cutoff, every pinned download, every
    apt name (the driver's too), pin_dates.json and this file. The same key answers the same, while fresh."""
    doc = {"rows": install_rows(), "downloads": downloads(), "apt": apt_names() + driver_packages(),
           "dates": DATES.read_text(), "preflight": Path(__file__).read_text()}
    return hashlib.sha256(json.dumps(doc, sort_keys=True, default=list).encode()).hexdigest()


def online_cached(key: str, now: float | None = None) -> float | None:
    """The age in seconds of a passed online pre-flight with this key, or None when there is no fresh one."""
    import time
    mark = ONLINE_MARKS / key
    try:
        age = (now if now is not None else time.time()) - mark.stat().st_mtime
    except OSError:
        return None
    return age if 0 <= age < ONLINE_FRESH_S else None


def pinned_hashes() -> list[tuple[str, int | None, str]]:
    """(url, bytes or None, sha256) of every download whose hash the recipe pins: each *_URL with its *_SHA256 (and
    *_BYTES), each Hugging Face file of a *_FILES row (file:bytes:sha256) and every weight of the ML set (ml/models.txt).
    The on-demand weight sets (images/weights) are the mirror step's to hash; their addresses are asked for heads."""
    v, text = _assigned(RECIPE), RECIPE.read_text()
    out = []
    for name, url in v.items():
        stem = name[: -len("_URL")] if name.endswith("_URL") else ""
        sha = v.get(stem + "_SHA256", "") if stem else ""
        if stem and url.startswith("https://") and "$" not in url and re.fullmatch(r"[0-9a-f]{64}", sha):
            size = v.get(stem + "_BYTES", "")
            out.append((url, int(size) if size.isdigit() else None, sha))
    for name, repo in v.items():
        if name.endswith("_REPO"):
            stem = name[: -len("_REPO")]
            revision, files = v.get(stem + "_REVISION"), v.get(stem + "_FILES", "")
            where = re.search(rf"\$\{{?{stem}_REPO\}}?/resolve/\$\{{?{stem}_REVISION\}}?/([^\"$\s]*)\$", text)
            folder = where.group(1) if where else ""
            for entry in files.split() if revision else []:
                file, size, sha = entry.split(":")
                out.append((f"https://huggingface.co/{repo}/resolve/{revision}/{folder}{file}", int(size), sha))
    models = IMAGES / "ml" / "models.txt"
    for line in models.read_text().splitlines() if models.exists() else []:
        fields = line.split()
        if len(fields) >= 6 and not line.startswith("#") and fields[-1].startswith("https://"):
            out.append((fields[-1], int(fields[2]), fields[3]))
    return sorted(set(out))


def weight_links() -> list[tuple[str, int | None]]:
    """(url, bytes) of every file of the on-demand weight sets (images/weights/*.json)."""
    out = []
    for path in sorted((IMAGES / "weights").glob("*.json")):
        doc = json.loads(path.read_text())
        for f in doc.get("files") or []:
            url = f.get("url") or f.get("address") or ""
            if url.startswith("https://"):
                out.append((url, f.get("bytes") or f.get("size")))
    return sorted(set(out))


def _hash_url(url: str) -> tuple[int, str]:
    """(bytes, sha256) of the whole download, streamed."""
    digest, total = hashlib.sha256(), 0
    request = urllib.request.Request(url, headers={"User-Agent": "render-bake-preflight"})
    with urllib.request.urlopen(request, timeout=120) as r:
        while chunk := r.read(1 << 20):
            digest.update(chunk)
            total += len(chunk)
    return total, digest.hexdigest()


def hash_faults(rows=None, fetch=_hash_url, workers: int = 16) -> list[str]:
    """Every pinned download fetched whole and hashed (a cloud preflight machine: minutes for the lot): a hash or a size
    that is not the pin's is a fault, named with what came."""
    from concurrent.futures import ThreadPoolExecutor
    rows = rows if rows is not None else pinned_hashes()

    def one(row):
        try:
            return fetch(row[0])
        except Exception as error:   # a host that does not answer is a fault by name, not a crash
            return None, f"{type(error).__name__}: {error}"[:160]
    with ThreadPoolExecutor(workers) as pool:
        answers = list(pool.map(one, rows))
    faults = []
    for (url, size, sha), (got, digest) in zip(rows, answers):
        if got is None:
            faults.append(f"hash {url}: {digest}")
        elif digest != sha:
            faults.append(f"hash {url}: sha256 {digest}, the pin says {sha}")
        elif size is not None and got != size:
            faults.append(f"hash {url}: {got} bytes, the pin says {size}")
    return faults


def apt_sim_faults(names=None, run=None) -> list[str]:
    """apt's own resolver, without installing (`apt-get install -s`), over every apt name the recipe installs: on an
    Ubuntu 24.04 machine whose lists are fresh. When the whole set does not resolve, each name is tried alone, and
    each that fails alone is named with apt's first error line."""
    names = names if names is not None else apt_names()
    run = run or (lambda pkgs: subprocess.run(["apt-get", "install", "-s", "-q", "--no-install-recommends", *pkgs],
                                              capture_output=True, text=True))
    whole = run(names)
    if whole.returncode == 0:
        return []
    faults = []
    for name in names:
        alone = run([name])
        if alone.returncode:
            first = next((line for line in (alone.stdout + alone.stderr).splitlines() if line.startswith("E:")),
                         (alone.stderr or alone.stdout).strip().splitlines()[-1:] or [""])
            faults.append(f"apt {name}: {first if isinstance(first, str) else first[0]}")
    if not faults:
        tail = [line for line in (whole.stdout + whole.stderr).splitlines() if line.strip()][-6:]
        faults.append("apt: the whole set does not resolve together though each name does alone: " + " | ".join(tail))
    return faults


# -- the licence re-read: every weight set's declared licence, today and at our pinned revision ----------------------

#: A declared licence that refuses commercial use (weightsets.REFUSED_LICENCE's words).
NONCOMMERCIAL = re.compile(r"non[- ]?commercial|research[- ]only|\bagpl|\bcc[- ]by[- ]nc|\bnc\b|-nc-|-nc$", re.I)
_HF = re.compile(r"https://huggingface\.co/(?!api/)([^/]+/[^/]+?)(?:/(?:resolve|blob|raw|tree)/([^/]+))?(?:/|$)")
_GH = re.compile(r"https://(?:github\.com/([^/]+/[^/]+?)(?:/(?:blob|tree|raw|archive|releases/download)/([^/]+))?"
                 r"|raw\.githubusercontent\.com/([^/]+/[^/]+)/([^/]+))(?:/|\.tar\.gz|$)")


def licence_rows(images: Path = IMAGES) -> list[dict]:
    """Every weight file and baked model this checkout pins, with the licence we recorded and where it came from:
    ``ml/models.txt`` (the ML set), ``MANIFEST.json``'s weights, and each on-demand set (``weights/*.json``)."""
    rows = []
    for line in (images / "ml" / "models.txt").read_text().splitlines():
        part = line.split()
        if len(part) == 6 and not line.startswith("#"):
            rows.append({"where": f"ml/models.txt {part[0]}", "licence": part[4], "url": part[5], "version": None})
    for w in json.loads((images / "MANIFEST.json").read_text())["weights"]:
        rows.append({"where": f"MANIFEST.json {w['name']}", "licence": w["spdx"], "url": w["source"],
                     "version": w.get("version")})
    for path in sorted((images / "weights").glob("*.json")):
        doc = json.loads(path.read_text())
        for url in {doc["licence_url"], *(f["url"] for f in doc.get("files", []))}:
            rows.append({"where": f"weights/{path.name}", "licence": doc["licence"], "url": url, "version": None})
    return rows


def licence_source(url: str, version: str | None) -> tuple[str, str, str | None] | None:
    """(host, repository, pinned revision) for a Hugging Face or GitHub address; None for anything hosted elsewhere."""
    pinned = version if version and re.fullmatch(r"[0-9a-f]{40}", version) else None
    hf = _HF.match(url)
    if hf:
        return "hf", hf.group(1), hf.group(2) or pinned
    gh = _GH.match(url)
    if gh:
        return "github", (gh.group(1) or gh.group(3)).removesuffix(".git"), gh.group(2) or gh.group(4) or pinned
    return None


def _canon(text: str | None) -> str | None:
    if not text:
        return None
    text = re.sub(r"[\s_]+", "-", text.strip().lower()).removeprefix("licenseref-")
    return None if text in ("noassertion", "other", "unknown", "none") else text


def declared_licence(host: str, repo: str, rev: str | None, fetch) -> str | None:
    """The licence line the source declares at ``rev`` (today's when None): a Hugging Face card's ``license`` (its
    ``license_name`` when that is ``other``), a GitHub repository's detected SPDX id. None: nothing machine-readable."""
    try:
        return _declared(host, repo, rev, fetch)
    except (urllib.error.HTTPError, OSError, ValueError):
        return UNREACHABLE


def _declared(host: str, repo: str, rev: str | None, fetch) -> str | None:
    if host == "hf":
        doc = fetch(f"https://huggingface.co/api/models/{repo}" + (f"/revision/{rev}" if rev else "")) or {}
        card = doc.get("cardData") or {}
        named = card.get("license")
        named = named[0] if isinstance(named, list) and named else named
        if _canon(named) is None and card.get("license_name"):
            named = card["license_name"]
        if not named:
            named = next((t.split(":", 1)[1] for t in doc.get("tags", []) if t.startswith("license:")), None)
        return _canon(named)
    doc = fetch(f"https://api.github.com/repos/{repo}/license" + (f"?ref={rev}" if rev else "")) or {}
    return _canon((doc.get("license") or {}).get("spdx_id"))


def _github_json(url: str) -> dict | None:
    import os
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    request = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                                   **({"Authorization": f"Bearer {token}"} if token else {})})
    with urllib.request.urlopen(request, timeout=30) as r:
        return json.load(r)


#: What ``declared_licence`` answers when the source could not be asked (a rate limit, a timeout): never a pass.
UNREACHABLE = "(unreachable)"


def licence_fetch(url: str) -> dict | None:
    """A source's JSON answer; None when it has none (404: no card, no detected licence). Any other failure raises."""
    try:
        return _github_json(url) if url.startswith("https://api.github.com/") else _read_json(url)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


def licence_reread(fetch=licence_fetch, rows: list[dict] | None = None) -> dict:
    """Each source read once, today and at our pinned revision. A fault: today's declared licence refuses commercial
    use, differs from the one we recorded, or differs from the one declared at our pin. A source that declares nothing
    machine-readable, or one hosted elsewhere, is listed as unread, never passed as checked."""
    from concurrent.futures import ThreadPoolExecutor
    rows = licence_rows() if rows is None else rows
    sources: dict[tuple, list[dict]] = {}
    elsewhere = []
    for row in rows:
        src = licence_source(row["url"], row["version"])
        (sources.setdefault(src, []) if src else elsewhere).append(row)
    keys = sorted(sources, key=str)
    asks = [(h, r, None) for h, r, _ in keys] + [(h, r, v) for h, r, v in keys if v]
    with ThreadPoolExecutor(8) as pool:
        answers = dict(zip(asks, pool.map(lambda a: declared_licence(*a, fetch), asks)))
    faults, unread, read = [], [], []
    for host, repo, rev in keys:
        today, at_pin = answers[(host, repo, None)], answers.get((host, repo, rev)) if rev else None
        for row in sources[(host, repo, rev)]:
            # the licence line, before any note in brackets; "A AND B" or "A OR B" names each
            recorded = {_canon(t) for t in re.split(r"\s+(?:AND|OR)\s+", re.split(r"\s+\(", row["licence"])[0])}
            name = f"{row['where']} ({host}:{repo}{'@' + rev[:12] if rev else ''})"
            if today in (None, UNREACHABLE):
                unread.append(f"{name}: " + ("could not be asked today (rate limit or network; set GITHUB_TOKEN)"
                                             if today else "declares no licence line we can read today"))
                continue
            read.append(name)
            if NONCOMMERCIAL.search(today):
                faults.append(f"licence: {name} declares {today} today: non-commercial, research-only or AGPL")
            elif today not in recorded and (at_pin in (None, UNREACHABLE) or at_pin in recorded):
                faults.append(f"licence: {name} declares {today} today; we recorded {row['licence']}")
            elif today not in recorded:   # the host's own line was never the one we recorded (a release asset)
                unread.append(f"{name}: the host declares {today}, as at our pin; our {row['licence']} is the file's own")
            if at_pin not in (None, UNREACHABLE) and at_pin != today:
                faults.append(f"licence: {name} declared {at_pin} at our pinned revision and {today} today")
    unread += [f"{row['where']}: hosted elsewhere ({row['url']})" for row in elsewhere]
    return {"faults": faults, "read": len(read), "unread": unread}


def main(argv: list[str]) -> int:
    if argv[:1] == ["--machine"]:
        # The cloud preflight (live/bake_preflight.sh) on one Ubuntu 24.04 machine: every pinned hash, the head of every
        # on-demand weight link and apt's own resolution, beside the --online checks it runs first.
        faults = hash_faults() + apt_sim_faults()
        heads = weight_links()
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(16) as pool:
            answers = list(pool.map(lambda row: _safe(_probe, row[0]), heads))
        for (url, size), (status, got) in zip(heads, answers):
            if status not in (200, 206):
                faults.append(f"weight {url} answers {status}")
            elif size and got and int(size) != got:
                faults.append(f"weight {url} is {got} bytes; its manifest says {size}")
        for fault in faults:
            print(f"preflight: {fault}", file=sys.stderr)
        print(json.dumps({"machine_preflight": "fail" if faults else "pass", "faults": len(faults),
                          "hashed": len(pinned_hashes()), "weight_heads": len(heads), "apt_names": len(apt_names())}))
        return 1 if faults else 0
    if argv[:1] == ["--licences"]:
        reread = licence_reread()
        for line in reread["faults"]:
            print(f"preflight: {line}", file=sys.stderr)
        print(json.dumps(reread, indent=1))
        return 1 if reread["faults"] else 0
    if argv[:1] == ["--dates"]:
        print(json.dumps(published_dates(), indent=1))
        return 0
    if argv[:1] == ["--risk"] and len(argv) == 2:
        print(json.dumps(risk(argv[1])))
        return 0
    if argv[:1] == ["--warm-imports"]:
        sys.stdout.write(warm_import_script())
        return 0
    if argv[:1] == ["--canary"] and len(argv) == 2:
        # The plan against images/proven/cpu.json, and its payload's metadata files in the folder named.
        try:
            proven = json.loads((IMAGES / "proven" / "cpu.json").read_text())
        except (OSError, ValueError):
            proven = {}
        plan = canary_plan(proven)
        if plan["image"] and plan["smoke"]:
            try:
                plan["keys"] = canary_payload(plan, Path(argv[1]))
            except ValueError as error:   # a canary that cannot carry the package is a named fault, not a skip
                plan.update(image=None, why=str(error), fault=str(error))
        print(json.dumps(plan))
        return 0
    if argv[:1] == ["--proven-image"] and len(argv) == 2:
        # stdin: the image's describe document; the record of a proved image, with the labels it carries.
        image = json.load(sys.stdin)
        print(json.dumps(proven_record(argv[1], image["name"], model_labels_of(image)), indent=1))
        return 0
    if argv[:1] == ["--proven"] and len(argv) in (3, 4):
        print(json.dumps(proven_record(argv[1], argv[2], argv[3] if len(argv) == 4 else ""), indent=1))
        return 0
    faults = (date_faults() + smoke_command_faults() + bash_faults() + pipe_faults() + clone_faults() + serial_faults()
              + compile_faults() + warm_faults() + step_input_faults() + weight_faults())
    cached = None
    if argv[:1] == ["--online"]:
        # A pass with the same pins, downloads and apt names, under half a day old, stands (9 Dec 2026: the online part
        # is most of the bake's 5-6 minutes before its first machine).
        key = online_key()
        cached = online_cached(key)
        if cached is None:
            online: list[str] = []
            recorded = json.loads(DATES.read_text())
            for pin, when in published_dates().items():
                if recorded.get(pin) and recorded[pin] != when:
                    online.append(f"pin_dates.json says {pin} was published {recorded[pin]}; its registry says {when}")
            online += resolve_faults() + download_faults() + apt_faults()
            faults += online
            if not online:
                mark = ONLINE_MARKS / key
                mark.parent.mkdir(parents=True, exist_ok=True)
                mark.write_text("pass\n")
        # Licences change without a pin moving (11 Dec 2026: MoGe-2's weights went non-commercial under our pin), so
        # this read is never taken from the half-day mark.
        reread = licence_reread()
        faults += reread["faults"]
        for line in reread["unread"]:
            print(f"preflight: licence unread: {line}", file=sys.stderr)
    for fault in faults:
        print(f"preflight: {fault}", file=sys.stderr)
    print(json.dumps({"preflight": "fail" if faults else "pass", "faults": len(faults),
                      "rows": len(install_rows()), "online": argv[:1] == ["--online"],
                      **({"online_cached_s": int(cached)} if cached is not None else {})}))
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
