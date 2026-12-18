"""The GCE bake's resume: recipe rows with done-markers, the state a failed bake keeps, and what it may delete
(``live/build_gce_image.sh``; render-engine.md, Machine images, "Resume a failed bake").

Four bakes on 8 Dec 2026 each failed (an apt mirror, worker files missing from render.tgz, a PyPI cutoff, a smoke call
without ``op``) and each rerun started from a fresh builder: about 45 minutes of recipe before the fault came round again.
Now a failed bake keeps what it finished, for ``KEEP_HOURS``:

- the stopped builder (it bills only its disk), with every row and step it finished marked done on its own disk;
- the cold image (made from the builder before the first GPU warm) and the mid image (after it).

Each kept resource carries the label ``keep-until=<epoch seconds>``; every later bake deletes by exact name the ones
past it. ``build_gce_image.sh --resume-from builder:NAME | cold:NAME | mid:NAME`` reruns from there.

GPU types. The GPU image carries everything for every GPU type (``ops.MACHINE_TYPES``: the 580 driver, the ML and GPU
sets), and its kernel caches are warmed, and it is verified, on the types one bake is given (``--gpu-types``, default
``GPU_TYPES``). Each warmed type is labelled ``gpu-<type>=warmed`` on the image, and ``gpu-<type>=proved`` once its
verify machine answered. A finished GPU bake records its image in the state file without an end, so
``--resume-from image:NAME`` later warms the same image on a type it lacks (Bell, 9 Dec 2026: no G4 quota yet, so the
image is baked and proved on L4 first, and G4 is added when the quota lands); the new image is verified on every type.

Rows. ``render_cpu.sh`` is one script whose sections each begin with an ``echo "== ..."`` line. A section line at the
top level (the text before it parses as complete shell, with no open here-document) starts a row. Each row is written
as the whole recipe with every line outside the row blanked, so ``$LINENO`` still names the recipe's own line. The row
runner (``RUNNER``) runs the rows in order, each in its own bash: it restores what the row before left (variables,
functions, shell options, traps, the working folder), sources the row, and saves the same for the next. A row is done
when its marker holds its hash: the row's text without comments and blank lines, the sha256 of each upload it names
(``/root/NAME``), and the hash of the row before, so a change reruns that row and every row after it. The last row
always runs. A rerun puts the image's ``*.jsonl`` records back where the row before left them. If a boot emptied
``/tmp`` (the rows' scratch), every row runs again. If any row does not parse on its own, the runner runs the recipe
whole, as before.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
#: How long a failed bake's builder and images are kept for a resume.
KEEP_HOURS = 3
KEEP_LABEL = "keep-until"
#: A section's first line in render_cpu.sh: where a row may begin.
ROW_MARK = re.compile(r'^echo "== (.+)"\s*$')
ROOT_NAME = re.compile(r"/root/([A-Za-z0-9_.\-]+)")
#: Uploads that change every bake without changing the tree: the two-hour tarball link and the inputs' own hash.
VOLATILE = frozenset({"render-gpu-tools.url", "inputs.sha256"})
COMMENT = re.compile(r"^\s*(#.*)?$")
#: The GPU types a GPU bake warms and verifies when none are given, in the order they are warmed.
GPU_TYPES = ("g4", "l4")
#: A GPU type's row in ops.MACHINE_TYPES: its name, machine type and architecture (read from ops.py's text, so this
#: module imports nothing of the engine).
_MACHINE_ROW = re.compile(r'"([a-z0-9]+)": MachineType\("\1", "([a-z0-9-]+)", \d+, \d+, "[^"]*", "(sm_\d+)"')


def gpu_arches(ops_text: str) -> dict[str, str]:
    """{GPU type: architecture} of ops.MACHINE_TYPES (``{"g4": "sm_120", "l4": "sm_89"}``)."""
    return {name: arch for name, _machine, arch in _MACHINE_ROW.findall(ops_text)}


def gpu_types(value: str, known: set[str] | dict[str, str]) -> list[str]:
    """``--gpu-types``'s list (commas or spaces) in the order given; empty means ``GPU_TYPES``. Raises ValueError on an
    unknown type, a type named twice, or a list with nothing in it."""
    types = [t for t in re.split(r"[,\s]+", value.strip()) if t] if value.strip() else list(GPU_TYPES)
    unknown = [t for t in types if t not in known]
    if unknown:
        raise ValueError(f"--gpu-types names {', '.join(unknown)}; the GPU types are {', '.join(sorted(known))}")
    if len(set(types)) != len(types):
        raise ValueError(f"--gpu-types names a type twice: {' '.join(types)}")
    return types


def gpu_labels(warmed: list[str], proved: list[str] = ()) -> dict[str, str]:
    """The image's GPU-type labels: ``gpu-<type>=proved`` for a type whose verify answered, else ``warmed``."""
    return {f"gpu-{t}": ("proved" if t in proved else "warmed") for t in warmed}


def warmed_of(labels: dict[str, str] | None) -> list[str]:
    """The GPU types an image's labels say were warmed (proved ones included), in GPU_TYPES order."""
    labels = labels or {}
    found = {k[len("gpu-"):] for k, v in labels.items() if k.startswith("gpu-") and v in ("warmed", "proved")}
    return [t for t in GPU_TYPES if t in found] + sorted(found - set(GPU_TYPES))


def grown_from(labels: dict[str, str] | None) -> str:
    """The CPU image a GPU builder, cold, mid or finished image says it grew from (its ``grown-from`` label), or ""."""
    return str((labels or {}).get("grown-from") or "")


def modern_bash() -> str | None:
    """A bash of version 4 or later (the builder's is 5; macOS's /bin/bash is 3.2), or None."""
    for candidate in ("/opt/homebrew/bin/bash", "/usr/local/bin/bash", shutil.which("bash"), "/usr/bin/bash", "/bin/bash"):
        if not candidate or not Path(candidate).exists():
            continue
        done = subprocess.run([candidate, "-c", "echo ${BASH_VERSINFO[0]}"], capture_output=True, text=True)
        if done.returncode == 0 and done.stdout.strip().isdigit() and int(done.stdout) >= 4:
            return candidate
    return None


def parses(text: str, bash: str) -> bool:
    """True when ``bash -n`` reads the text as complete shell, with no warning (an open here-document only warns)."""
    done = subprocess.run([bash, "-n"], input=text, capture_output=True, text=True)
    return done.returncode == 0 and not done.stderr.strip()


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40] or "row"


def recipe_rows(text: str, bash: str | None = None) -> list[dict]:
    """The recipe's rows: ``[{"name", "start", "end"}]``, lines counted from 1, ``end`` inclusive. One row, the whole
    recipe, when no bash of version 4 is here or a row does not parse on its own."""
    lines = text.split("\n")
    whole = [{"name": "000-recipe", "start": 1, "end": len(lines)}]
    bash = bash or modern_bash()
    if not bash:
        return whole
    starts = [1]
    for number, line in enumerate(lines, 1):
        if number > 1 and ROW_MARK.match(line) and parses("\n".join(lines[: number - 1]) + "\n", bash):
            starts.append(number)
    rows = []
    for i, start in enumerate(starts):
        end = starts[i + 1] - 1 if i + 1 < len(starts) else len(lines)
        mark = ROW_MARK.match(lines[start - 1])
        rows.append({"name": f"{i:03d}-{_slug(mark.group(1)) if mark else 'begin'}", "start": start, "end": end})
    if any(not parses(row_text(lines, row), bash) for row in rows):
        return whole
    return rows


def row_text(lines: list[str], row: dict) -> str:
    """The recipe with every line outside the row blanked: the row's own lines keep their numbers."""
    return "\n".join(line if row["start"] <= n <= row["end"] else "" for n, line in enumerate(lines, 1))


def row_body(lines: list[str], row: dict) -> str:
    return "\n".join(lines[row["start"] - 1: row["end"]])


def normalized(text: str) -> str:
    """The text without comment-only and blank lines: a comment edit does not rerun a row."""
    return "\n".join(line.rstrip() for line in text.split("\n") if not COMMENT.match(line))


def row_hashes(text: str, rows: list[dict], uploads: dict[str, str]) -> list[str]:
    """Each row's done-marker: its normalized text, the sha256 of each upload it names, and the row before's hash."""
    lines, before, out = text.split("\n"), "", []
    for row in rows:
        body = row_body(lines, row)
        names = sorted(set(ROOT_NAME.findall(body)) - VOLATILE)
        parts = [before, normalized(body)] + [f"{n}={uploads.get(n, '-')}" for n in names]
        before = hashlib.sha256("\0".join(parts).encode()).hexdigest()
        out.append(before)
    return out


def write_rows(stage: Path, recipe: str = "render_cpu.sh") -> list[dict]:
    """Writes stage/rows/NN-name.sh and NN-name.hash for the staged recipe, against the staged uploads' sha256s, and
    returns the rows with their hashes. The rows folder is uploaded beside the recipe."""
    stage = Path(stage)
    text = (stage / recipe).read_text()
    uploads = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in stage.iterdir() if p.is_file()}
    rows = recipe_rows(text)
    folder = stage / "rows"
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir()
    lines = text.split("\n")
    for row, digest in zip(rows, row_hashes(text, rows, uploads)):
        row["hash"] = digest
        (folder / f"{row['name']}.sh").write_text(row_text(lines, row))
        (folder / f"{row['name']}.hash").write_text(digest + "\n")
    return rows


def row_fingerprints(text: str) -> dict[str, str]:
    """Each row's own fingerprint, by its section name without its number: the sha256 of its normalized text. The proven
    record keeps these, so a row added or changed since the last proven image is on the risk list."""
    lines, out = text.split("\n"), {}
    for row in recipe_rows(text):
        key = row["name"].split("-", 1)[1]
        while key in out:
            key += "+"
        out[key] = hashlib.sha256(normalized(row_body(lines, row)).encode()).hexdigest()
    return out


#: The GPU builder steps' files (images/), for their fingerprints in the proven record.
#: Each GPU-kind step's script, and what the bake uploads beside it: its whole folder (images/ml, images/gpu), so a
#: list a step newly reads (pe-core.txt, 8 Dec) goes up without anyone adding it to a hand list.
STEP_EXTRA = {"ml": (), "gpu": ("gpu_warm.py",)}
#: Uploaded with a step but no part of its done-marker, nor so of a cold or mid image's resume identity: the cache warm
#: takes this checkout's gpu_warm.py from the warm machine's metadata, so a resume from a kept image runs the fixed
#: cases (9 Dec 2026: a gpu_warm.py fix alone refused GPU bake B's resume from its cold image). The final image records
#: its hash instead (warm_script_label).
WARM_FROM_METADATA = ("gpu_warm.py",)


def step_files(step: str, images: Path = HERE) -> list[Path]:
    """The files a step reads, in a fixed order: render_<step>.sh, every file under images/<step>/, then its extras."""
    images = Path(images)
    return [images / f"render_{step}.sh", *sorted(p for p in (images / step).rglob("*") if p.is_file()),
            *(images / f for f in STEP_EXTRA[step])]


def marker_files(step: str, images: Path = HERE) -> list[Path]:
    """The files a step's done-marker hashes: step_files without what the warm takes from metadata."""
    return [p for p in step_files(step, images) if p.name not in WARM_FROM_METADATA]


def warm_script_label(images: Path = HERE) -> str:
    """The final GPU image's ``warm-script=`` label value: the first 16 hex digits of the gpu_warm.py its warm ran. Not
    ``gpu-...``: those labels name GPU types (warmed_of)."""
    return hashlib.sha256((Path(images) / "gpu_warm.py").read_bytes()).hexdigest()[:16]


def step_fingerprints(images: Path = HERE) -> dict[str, str]:
    return {name: step_hash("", *marker_files(name, images)) for name in STEP_EXTRA}


def mirror_files(images: Path = HERE) -> list[Path]:
    """What the weights mirror step runs and reads on the builder, in a fixed order: its two scripts, weightsets.py and
    every weight set's manifest (images/weights/*.json). Empty when no set is declared: such a bake has no mirror step."""
    images = Path(images)
    manifests = sorted((images / "weights").glob("*.json"))
    if not manifests:
        return []
    return [images / "mirror_weights.sh", images / "mirror_weights.py", images.parent / "weightsets.py", *manifests]


def mirror_hash(dest: str, images: Path = HERE) -> str:
    """The mirror step's done-marker: where it writes and each file it runs or reads; "" when there is nothing to
    mirror. A kept builder that mirrored these sets to this store skips the step."""
    files = mirror_files(images)
    return step_hash(f"weights:{dest}", *files) if files else ""


def proven_path(kind: str, images: Path = HERE) -> Path:
    """images/proven/KIND.json: what the last proven image of the kind ran (written by a bake whose verify passed)."""
    return Path(images) / "proven" / f"{kind}.json"


def step_hash(before: str, *files: Path) -> str:
    """A builder step's done-marker: the step before's hash and each file it runs or reads."""
    h = hashlib.sha256(before.encode())
    for path in files:
        h.update(b"\0" + Path(path).name.encode() + b"\0" + Path(path).read_bytes())
    return h.hexdigest()


def keep_until(now: float | None = None) -> int:
    return int((now if now is not None else time.time()) + KEEP_HOURS * 3600)


def expired(listing: str, now: float | None = None, spare: str = "") -> list[list[str]]:
    """The rows of a ``gcloud ... list --format='value(name,zone.basename(),labels.keep-until)'`` listing (tab or space
    separated; an image has no zone) whose keep-until has passed, except ``spare`` (the resource being resumed)."""
    now = now if now is not None else time.time()
    out = []
    for line in listing.splitlines():
        fields = line.split()
        if not fields or fields[0] == spare or not fields[-1].isdigit():
            continue
        if int(fields[-1]) < now:
            out.append(fields[:-1])
    return out


#: Recipe checkpoints (build_gce_image.sh): snapshots of a builder's disk between two rows, labelled with the row and
#: its chained hash (row_hashes), kept this long, then deleted by exact name by the next bake.
CKPT_PREFIX = "render-bake9-ckpt-"
CKPT_KEEP_HOURS = 12


def ckpt_key(digest: str) -> str:
    """A checkpoint's key: the row's chained hash (row_hashes) and the row runner's (RUNNER) together. The runner
    decides what a row leaves in its saved state, so a checkpoint from another runner is another disk even when every
    row is the same (14 Dec 2026: a checkpoint saved before 70a153cf4 changed the runner was picked after it, and row
    031 died 'RENDER_SMOKE_SKIP: unbound variable'). The done-markers keep the row hash alone."""
    return hashlib.sha256(f"{digest}\0{hashlib.sha256(RUNNER.encode()).hexdigest()}".encode()).hexdigest()


def ckpt_name(commit: str, row: str, digest: str) -> str:
    """``render-bake9-ckpt-<commit8>-<row number>-<hash8>``: the row's checkpoint key (ckpt_key) keeps two attempts of
    one commit whose uploads or runner differ apart."""
    return f"{CKPT_PREFIX}{commit[:8]}-{row.split('-', 1)[0]}-{ckpt_key(digest)[:8]}"


def ckpt_labels(kind: str, row: str, digest: str, now: float | None = None) -> str:
    """The snapshot's labels: what --from-checkpoint matches (kind, row number, the first 40 hex of the chained hash)
    and the keep-until the sweep reads."""
    until = int((now if now is not None else time.time()) + CKPT_KEEP_HOURS * 3600)
    return (f"purpose=render-bake-ckpt,owner=bake-tool,kind={kind},row={row.split('-', 1)[0]},"
            f"row-hash={ckpt_key(digest)[:40]},keep-until={until}")


def pick_checkpoint(listing: str, rows: list[tuple[str, str]]) -> tuple[str, str] | None:
    """The newest usable checkpoint: from a ``value(name,labels.row,labels.row-hash,status)`` listing, the READY
    snapshot of the latest row (never the last row, which always runs) whose label hash is that row's chained hash in
    this checkout (rows: ``[(name, hash)]`` in order). The chained hash holds every row before it and their uploads, so
    an equal hash means the disk is what this checkout's rows would have made. Returns (snapshot, row name) or None."""
    want = {name.split("-", 1)[0]: (name, ckpt_key(digest)[:40]) for name, digest in rows[:-1]}
    best = None
    for line in listing.splitlines():
        fields = line.split()
        if len(fields) < 4 or fields[3] != "READY" or fields[1] not in want:
            continue
        name, digest = want[fields[1]]
        if fields[2] == digest and (best is None or fields[1] > best[2]):
            best = (fields[0], name, fields[1])
    return (best[0], best[1]) if best else None


#: The recipe row that runs every op's smoke case (the matrix shards it).
SMOKE_ROW = "the-tool-ops-on-fixtures"


# Smoke ops whose outputs later rows read (the served-transcription row reuses the smoke's one-shot audio.transcribe):
# their group always runs on the machine that runs the rows after the smoke.
SMOKE_READ_LATER = ("audio.transcribe",)


def matrix_plan(rows: list[str], after: str, machines: int, groups: list[list[str]]) -> list[dict]:
    """--matrix: who runs what from a checkpoint after row ``after``. The smoke's op groups (``groups``: ops that share
    fixtures stay together) are shared among all machines, each running the remaining rows up to and including the smoke
    row with the other ops skipped; machine 0 also runs every row after the smoke, so its share always holds the groups
    later rows read (SMOKE_READ_LATER), and the smoke row's own state (its fixtures folder, its report variables) is
    there for them. Without a smoke row ahead, one machine runs the rest. Each entry: {"only": [row, ...], "skip": [op]}.
    """
    rest = rows[rows.index(after) + 1:] if after in rows else list(rows)
    smoke = next((r for r in rest if r.split("-", 1)[-1].startswith(SMOKE_ROW)), None)
    if smoke is None or machines < 2:
        return [{"only": rest, "skip": []}]
    upto = rest[: rest.index(smoke) + 1]
    shares: list[list[str]] = [[] for _ in range(min(machines, max(1, len(groups))))]
    later = [g for g in groups if any(op in SMOKE_READ_LATER for op in g)]
    for group in later:
        shares[0].extend(group)
    for group in sorted((g for g in groups if g not in later), key=len, reverse=True):
        min(shares, key=len).extend(group)
    every = sorted({op for g in groups for op in g})
    return [{"only": rest if k == 0 else upto, "skip": sorted(set(every) - set(share))} for k, share in enumerate(shares)]


def bake_family(kind: str, asked: str, on_main: bool) -> str:
    """The family a bake's image joins: the one asked for, else render-gce-<kind> (the family production machines boot
    from) only for a commit already on origin/main, else render-cand-<kind>. 14 Dec 2026: an unpushed candidate joined
    render-gce-cpu by default and the family resolved to it until it was moved by hand."""
    return asked or (f"render-gce-{kind}" if on_main else f"render-cand-{kind}")


def promote_refusal(image: dict, on_main, main_proven: str | None) -> str | None:
    """Why ``image`` (gcloud's describe JSON) may not join render-gce-<kind>, or None. It must be READY, a Render image
    of kind cpu or gpu, and its commit on origin/main: its ``commit`` label (``on_main(sha)``), or, for an image made
    before images carried one, origin/main's images/proven/<kind>.json naming it (``main_proven``)."""
    labels = image.get("labels") or {}
    name, kind = image.get("name", "?"), labels.get("kind")
    if image.get("status") != "READY":
        return f"{name} is {image.get('status') or 'not readable'}, not READY"
    if labels.get("purpose") != "render" or kind not in ("cpu", "gpu"):
        return f"{name} is not a Render cpu or gpu image (labels purpose={labels.get('purpose')}, kind={kind})"
    if main_proven == name:
        return None
    commit = labels.get("commit")
    if commit:
        return None if on_main(commit) else f"{name} was baked from {commit[:10]}, which is not on origin/main"
    return f"{name} names no commit and origin/main's images/proven/{kind}.json names {main_proven or 'no image'}"


def resume_target(value: str) -> tuple[str, str]:
    """``builder:NAME``, ``cold:NAME``, ``mid:NAME`` or ``image:NAME`` as (what, name)."""
    what, _, name = value.partition(":")
    if what not in ("builder", "cold", "mid", "image") or not re.fullmatch(r"[a-z][a-z0-9-]{0,62}", name):
        raise ValueError(f"--resume-from is builder:NAME, cold:NAME, mid:NAME or image:NAME, not {value!r}")
    return what, name


def state_path(kind: str, out: Path | None = None) -> Path:
    return (out or HERE / "out") / f"gce-bake-{kind}.json"


def read_state(path: Path) -> dict:
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return {}


def resume_refusal(state: dict, what: str, name: str, builder_hash: str, now: float | None = None) -> str | None:
    """Why a resume from ``what:name`` cannot use this state, or None. A cold or mid image holds the builder's disk, so
    it serves only while every builder step's hash is the one it was made with; a kept builder reruns what changed."""
    now = now if now is not None else time.time()
    kept = state.get("kept") or {}
    if kept.get(what) != name:
        return f"the state file keeps no {what} named {name} (it keeps {kept or 'nothing'})"
    if what == "image":
        # A finished image has no end: it is its family's, and only gpu_warm.py from this checkout runs on it.
        return None
    if int(state.get("keep_until") or 0) < now:
        return f"{name} was kept until {state.get('keep_until')}; it has expired (a new bake deletes it)"
    if what in ("cold", "mid") and state.get("builder_hash") != builder_hash:
        return (f"the {what} image {name} was made from other recipe rows or inputs than this checkout's; "
                "resume from the builder, or bake again")
    return None


def cpu_base_refusal(proven: dict, now: dict) -> str | None:
    """Why the GPU bake cannot grow from the proven CPU image, or None. ``proven`` is images/proven/cpu.json, ``now``
    this checkout's record of the same form (preflight.proven_record("cpu")). The GPU image is the CPU image of the same
    commit plus the ML set, the GPU set and the driver, so the CPU image's recipe rows, smoke cases and render package
    must be this checkout's; the builder then checks the image's own report against the uploaded recipe and inputs."""
    if not proven.get("image"):
        return "there is no proven CPU image (images/proven/cpu.json)"
    changed = [f"{part} {name}" for part in ("rows", "cases", "package")
               for name in sorted(set(proven.get(part) or {}) | set(now.get(part) or {}))
               if (proven.get(part) or {}).get(name) != (now.get(part) or {}).get(name)]
    if changed:
        shown = ", ".join(changed[:6]) + (f" and {len(changed) - 6} more" if len(changed) > 6 else "")
        return f"the proven CPU image {proven['image']} was baked from other recipe rows, cases or package files ({shown})"
    return None


def builder_resume_refusal(later: int, rows_done: int, rows: int, kept_reds: int = 0) -> str | None:
    """Why a kept builder cannot be resumed, or None. ``later`` counts what a step after the recipe left (the ML, GPU
    and driver steps' done-markers and records), ``rows_done`` the rows whose done-marker the runner will honour. A
    builder that ran a later step and would rerun a finished row is refused: the rows would meet what the later steps
    installed, which is not the recipe's run (9 Dec 2026: 19 rows re-ran over the ML set and failed).
    ``kept_reds`` is the number of red rows a --keep-going GPU attempt recorded (/root/done/keep-going-reds) before it
    ran the later steps over them anyway. Those rows never passed, so nothing they write was there when the later
    steps ran; a resume reruns exactly them, then the later steps check their own markers (14 Dec 2026: two GPU
    builders, g1 and g3, could not be resumed after one red smoke row, and each fix cost a fresh builder)."""
    if later and rows_done < rows and not (kept_reds and rows_done + kept_reds >= rows):
        return (f"the builder ran steps after the recipe ({later} of their markers or records) and holds the done-markers "
                f"of {rows_done} of its {rows} rows: rerunning the others over the later steps is not the recipe's run; "
                "bake fresh, or resume from its cold or mid image")
    return None


#: The row runner on the builder: `bash run_rows.sh` in /root, after the uploads. Its exit is the recipe's.
RUNNER = r'''#!/usr/bin/env bash
# run_rows.sh: render_cpu.sh row by row (images/gce_bake.py). Each row runs in its own bash, from what the row before left.
set -uo pipefail
# The folders are the builder's; a contract test points them at a scratch tree.
ROOT="${RENDER_BAKE_ROOT:-/root}" OPT="${RENDER_BAKE_OPT:-/opt/render}" KEEP="${RENDER_BAKE_KEEP:-/tmp/render-bake-rows.keep}"
ROWS="$ROOT/rows" DONE="$ROOT/done"
mkdir -p "$DONE"
say() { echo "run_rows: $*" >&2; }
# RENDER_BAKE_KEEP_GOING=1 (build_gce_image.sh --keep-going): a red row is recorded in $ROOT/reds.jsonl (row, exit,
# seconds, first error line, log tail) and the rows after it run from the state the last green row left, so one attempt
# shows every red. A row whose tool smoke recorded failed cases ($ROOT/smoke-failures.txt) is red too. A red row gets no
# done-marker, so a resume reruns it; the runner exits 1 when any row was red, and no image is made.
KEEP_GOING="${RENDER_BAKE_KEEP_GOING:-0}" REDS="$ROOT/reds.jsonl"
rm -f "$REDS"
# Checkpoints (RENDER_BAKE_CKPT=1; build_gce_image.sh keeps them unless --no-checkpoints): after a green row, once at
# least RENDER_BAKE_CKPT_MIN_S seconds of rows ran since the last one and no row was red, the runner syncs the disk,
# writes "ROW HASH" to $ROOT/ckpt.want and waits (up to RENDER_BAKE_CKPT_WAIT_S) for the driver to snapshot the disk
# and write ROW to $ROOT/ckpt.done. The disk is still between rows, so a builder made from that snapshot resumes at the
# next row (--from-checkpoint). The last row is never a checkpoint: it always runs.
CKPT="${RENDER_BAKE_CKPT:-0}" CKPT_MIN_S="${RENDER_BAKE_CKPT_MIN_S:-240}" CKPT_WAIT_S="${RENDER_BAKE_CKPT_WAIT_S:-900}"
rm -f "$ROOT/ckpt.want" "$ROOT/ckpt.done"
since_ckpt=0
# RENDER_BAKE_ONLY="ROW ROW ..." (a --matrix machine): only those rows run; any other row not already done is skipped
# (ROW_SKIP), gets no marker, and the rows after it start from the state the row before it left.
ONLY="${RENDER_BAKE_ONLY:-}"
checkpoint() {   # checkpoint ROW HASH
  local waited=0
  sync
  echo "$1 $2" > "$ROOT/ckpt.want"
  say "CKPT_WANT $1"
  while [ "$(cat "$ROOT/ckpt.done" 2>/dev/null)" != "$1" ] && [ "$waited" -lt "$CKPT_WAIT_S" ]; do sleep 2; waited=$(( waited + 2 )); done
  if [ "$(cat "$ROOT/ckpt.done" 2>/dev/null)" = "$1" ]; then say "CKPT_TAKEN $1 after $waited s"; else say "CKPT_SKIPPED $1: no snapshot in $CKPT_WAIT_S s"; fi
  rm -f "$ROOT/ckpt.want"
}
red() {   # red ROW EXIT SECONDS LOG: one line of reds.jsonl
  python3 - "$1" "$2" "$3" "$4" >> "$REDS" <<'PY'
import json, re, sys
row, code, secs, log = sys.argv[1:5]
try:
    lines = open(log, errors="replace").read().splitlines()
except OSError:
    lines = []
pick = re.compile(r"error|fail|traceback|no such|not found|denied|refus|cannot|could not|exception", re.I)
first = next((l for l in lines if pick.search(l)), lines[-1] if lines else "")
print(json.dumps({"row": row, "exit": int(code), "seconds": int(secs), "first_error": first.strip()[:400],
                  "tail": lines[-40:]}))
PY
}
for f in "$ROWS"/*.sh; do
  "$BASH" -n "$f" 2>/dev/null || { say "row $(basename "$f") does not parse alone; running the recipe whole"; exec "$BASH" "$ROOT/render_cpu.sh"; }
done
# The rows' scratch is /tmp; a boot that emptied it (or the recipe's own cleanup) means every row runs again.
[ -e "$KEEP" ] || rm -f "$DONE"/row-*
touch "$KEEP"
names=$(cd "$ROWS" && ls *.sh | sed 's/\.sh$//' | sort)
last=$(echo "$names" | tail -n 1)
prev="" ran=0
for n in $names; do
  want=$(cat "$ROWS/$n.hash")
  if [ "$ran" = 0 ] && [ "$n" != "$last" ] && [ "$(cat "$DONE/row-$n" 2>/dev/null)" = "$want" ] && [ -s "$DONE/row-$n.state" ]; then
    say "ROW_DONE $n"; prev="$DONE/row-$n"; continue
  fi
  ran=1
  if [ -n "$ONLY" ] && [[ " $ONLY " != *" $n "* ]]; then say "ROW_SKIP $n (not this machine's: RENDER_BAKE_ONLY)"; continue; fi
  rm -f "$DONE/row-$n" "$DONE/row-$n.state" "$DONE/row-$n.sizes"
  if [ -n "$prev" ]; then
    # The image's records, back where the row before left them: a rerun row appends its own again.
    for j in "$OPT"/*.jsonl; do
      [ -e "$j" ] || continue
      size=$(awk -v f="$j" '$2 == f {print $1}' "$prev.sizes")
      if [ -n "$size" ]; then head -c "$size" "$j" > "$j.rr" && mv "$j.rr" "$j"; else rm -f "$j"; fi
    done
  fi
  say "ROW_START $n $(date -u +%H:%M:%S)"
  began=$SECONDS
  rm -f "$ROOT/smoke-failures.txt"
  { RENDER_ROW_STATE="${prev:+$prev.state}" RENDER_ROW_FILE="$ROWS/$n.sh" RENDER_ROW_OUT="$DONE/row-$n.state" "$BASH" -c '
__rr_save() {
  local __rr_v __rr_d __rr_f
  {
    for __rr_v in $(compgen -v); do
      case "$__rr_v" in
        BASH*|EUID|UID|PPID|SHELLOPTS|GROUPS|FUNCNAME|LINENO|RANDOM|SRANDOM|SECONDS|EPOCHREALTIME|EPOCHSECONDS|HISTCMD|PIPESTATUS|DIRSTACK|OPTIND|OPTARG|OPTERR|COMP_*|_|PWD|OLDPWD|SHLVL|RENDER_ROW_*|RENDER_SMOKE_FIRST|RENDER_SMOKE_RECORD_ONLY|RENDER_SMOKE_SKIP_MORE|RENDER_BAKE_*|__rr_*) continue ;;
      esac
      __rr_d="$(declare -p "$__rr_v" 2>/dev/null)" || continue
      __rr_f="${__rr_d#declare -}"; __rr_f="${__rr_f%% *}"
      case "$__rr_f" in *r*) continue ;; esac
      printf "%s\n" "$__rr_d"
    done
    declare -f | sed "/^__rr_save ()/,/^}/d"
    printf "cd %q\n" "$PWD"
    umask -p
    shopt -p | grep -v -e login_shell -e restricted_shell
    set +o
    trap -p
  } > "$1.tmp" && mv "$1.tmp" "$1"
}
if [ -n "$RENDER_ROW_STATE" ]; then
  . "$RENDER_ROW_STATE"
  # The recipe hash render_begin took is the uploaded recipe, even when the row that took it was already done.
  RENDER_RECIPE_SHA256="$(cat "$(dirname "$0")/common.sh" "$0" | sha256sum | cut -d" " -f1)"
fi
. "$RENDER_ROW_FILE"
__rr_save "$RENDER_ROW_OUT"
' "$ROOT/render_cpu.sh"; } > >(tee "$DONE/row-$n.log") 2>&1
  code=$?
  wait $! 2>/dev/null || true   # the row's log is whole before anyone reads it
  if [ "$code" != 0 ]; then
    say "ROW_FAIL $n exit $code after $(( SECONDS - began )) s"
    [ "$KEEP_GOING" = 1 ] || exit "$code"
    red "$n" "$code" "$(( SECONDS - began ))" "$DONE/row-$n.log"
    say "ROW_RED $n: going on from the state the last green row left (--keep-going)"
    continue
  fi
  if [ "$KEEP_GOING" = 1 ] && [ -s "$ROOT/smoke-failures.txt" ]; then
    # The row finished, so its state serves the rows after it; its failed cases make it red and leave it unmarked.
    red "$n" 1 "$(( SECONDS - began ))" "$ROOT/smoke-failures.txt"
    say "ROW_RED $n: its tool smoke recorded failed cases (smoke-failures.txt); going on (--keep-going)"
    for j in "$OPT"/*.jsonl; do [ -e "$j" ] && echo "$(wc -c < "$j" | tr -d ' ') $j"; done > "$DONE/row-$n.sizes"
    prev="$DONE/row-$n"
    continue
  fi
  for j in "$OPT"/*.jsonl; do [ -e "$j" ] && echo "$(wc -c < "$j" | tr -d ' ') $j"; done > "$DONE/row-$n.sizes"
  echo "$want" > "$DONE/row-$n"
  say "ROW_OK $n $(( SECONDS - began )) s"
  prev="$DONE/row-$n"
  since_ckpt=$(( since_ckpt + SECONDS - began ))
  if [ "$CKPT" = 1 ] && [ "$n" != "$last" ] && [ ! -s "$REDS" ] && [ "$since_ckpt" -ge "$CKPT_MIN_S" ]; then
    checkpoint "$n" "$want"; since_ckpt=0
  fi
done
if [ -s "$REDS" ]; then
  say "REDS $(wc -l < "$REDS" | tr -d ' ') red rows: $(python3 -c 'import json,sys; print(" ".join(json.loads(l)["row"] for l in open(sys.argv[1])))' "$REDS")"
  exit 1
fi
'''
