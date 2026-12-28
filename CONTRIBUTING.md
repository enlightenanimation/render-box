# Contributing

Thank you for helping. This page covers what you need to change the engine and to show that your change works. Read
[under the hood](docs/self-hosting.md#under-the-hood) first: it says which file owns what, and how one call travels
through the engine.

**This repository is an export.** Its files are generated from the maintainers' source tree, and each release
replaces the whole tree with a new export. A pull request here is still the way to propose a change: when a
maintainer accepts it, they apply it to the source tree, and the next export carries it, so the commit that lands may
differ from yours. A change merged here that never reaches the source tree is overwritten by the next export, which
is why a maintainer ports every accepted change before exporting again.

## Taking part

- **A question or an idea:** start a thread in [Discussions](https://github.com/enlightenanimation/render-box/discussions).
- **Something that does not work:** open an [issue](https://github.com/enlightenanimation/render-box/issues/new/choose)
  with what you ran, what it printed, and the commit and platform you run it on.
- **A change:** fork the repository, make the change on a branch and open a pull request to `main`. Every change
  reaches `main` through a pull request.
- **A security problem:** report it privately, never in an issue; [SECURITY.md](SECURITY.md) says how.
- **The files that run inside Blender** (anything that imports `bpy`) live in
  [render-box-blender](https://github.com/enlightenanimation/render-box-blender) under GPL-3.0-or-later. Changes to
  them go to that repository.

Everyone who takes part follows the [code of conduct](CODE_OF_CONDUCT.md).

**What a pull request must pass.** The checks in [run one check](#run-one-check) that cover what you changed, and the
`doors-ok` check. The project's own build machine checks every pull request from a branch of this repository on Linux
x86_64 (the native and package install routes, and the Docker image when `render/` or the workflow changes) and posts
`doors-ok` on its head. It does not run code from forks: for a pull request from a fork, link your fork's own manual run
of the install workflow, and a maintainer runs the doors on your head before review. Then a maintainer reviews it. The
pull request template lists what to include.

There are five kinds of contribution, each with its own steps:

1. [A new operation](#1-a-new-operation)
2. [A new tool or model in the image](#2-a-new-tool-or-model-in-the-image)
3. [A new skill](#3-a-new-skill)
4. [A new example or tutorial](#4-a-new-example-or-tutorial)
5. [A package measure](#5-measure-a-package)

## Rules that apply to every change

**Evidence.** A claim in the docs needs a receipt: a test, a workflow run, or a recorded render with its numbers. If
you have not measured something, say "not measured" instead of estimating it. The docs write "not yet verified"
where nothing has checked a claim; do the same in your pull request, and name the receipt behind every other claim.

**Licences.** New tools, libraries, models and assets must be under a permissive licence (MIT, BSD, Apache-2.0, ISC or
similar). The image already carries some LGPL and other weak-copyleft components under the terms listed in
[the third-party notices](THIRD_PARTY_NOTICES.md); adding another copyleft component needs a maintainer's agreement
before you start. Never add anything non-commercial, AGPL, research-only, or with use restrictions that would pass to
users (for example OpenRAIL-style model licences). The image carries no H.264 or HEVC encoder and no GSAP; do not add
them. Blender is GPL and is never in the image: the person fetches it at first use. Any file that imports `bpy`, or that
Blender runs, is GPL-3.0-or-later and never lives in this repository: it goes to [render-box-blender](https://github.com/enlightenanimation/render-box-blender), pinned by SHA-256 in
`render/blender_files.json`, and the export refuses a file with Blender code that is not.

**Identity and consent.** `video.face_replace` and `audio.voice_convert` change who a person looks or sounds like. Any
contribution that touches them, their fixtures or their docs follows the
[identity skill](skills/render-box-identity/SKILL.md): documented consent from everyone whose face or voice is used
or replaced, for that use. Public-domain status is a copyright fact, not consent. Do not commit, upload or attach a
replaced face, a converted voice or a cleaned take of a real person, including in a pull request or an issue.

**Nothing private in the tree.** No keys, tokens, signed links, email addresses, or paths from your own machine. Only
text files: binary media is generated at build time or fetched by a pinned link and SHA-256 (see
[examples](#4-a-new-example-or-tutorial)). The release export runs a leak check that rejects all of these.

## Run the engine locally

You need Python 3.12 or newer. The commands below run from the repository root in a Bash-compatible shell; on Windows
use Git Bash and `python` where these say `python3`.

### From a checkout

```bash
python3 -m venv .venv
. .venv/bin/activate                     # Windows (Git Bash): . .venv/Scripts/activate
python3 -m pip install aiohttp
export RENDER_DATA="$PWD/out/engine-data" # /out/ is ignored by git
python3 -m render.cli setup              # finds your tools and offers downloads for missing ones
python3 -m render.cli serve
```

`render setup` takes `--only TOOL` (for example `--only typst`), `--yes` to accept every download, and `--json` for a
machine-readable report. It never runs a package manager or `sudo`; for tools with no official download it prints
the package-manager line to run yourself.

In a second terminal, with the same `RENDER_DATA`:

```bash
export RENDER_DATA="$PWD/out/engine-data"
export RENDER_URL=http://127.0.0.1:8080
export RENDER_KEY="$(python3 -m render.cli key)"
python3 -m render.cli ops list            # every op, and why any is unavailable here
```

### With Docker

Docker is the closest match to the published image and the easiest way to get Chrome, FFmpeg and the ML tools.

```bash
docker build -f render/images/Dockerfile -t render-box:local render
docker run -d --name render --rm -p 127.0.0.1:8080:8080 --shm-size=2g \
  -v render-data:/data render-box:local
export RENDER_URL=http://127.0.0.1:8080
export RENDER_KEY="$(docker exec render python3 -m render.cli key)"
```

Blender is a first-use install inside the container: `docker exec render /opt/render/blender.sh enable-blender`, then
`docker restart render`.

### Run the first-render check

`render/ci/first_render.py` is the check the install workflow runs on every install route. It renders a Typst page, a
media group and a Chrome page, downloads every output, checks its size and SHA-256 against the call record and opens
it. It exits 0 only when every expected step passed.

```bash
python3 -m pip install pypdf              # optional: lets it read PDF text
python3 render/ci/first_render.py --tenants-file "$RENDER_DATA/tenants.json" --out out/first-render \
  --expect typst,media,chrome
```

For Docker, copy the tenants file out first (`mkdir -p out && docker cp render:/data/tenants.json out/tenants.json`),
then pass `--tenants-file out/tenants.json`. If your native host has no Chrome, use `--expect typst,media`; the Chrome group is
then skipped and the summary says why. Add `kit` to `--expect` to also run the studio kit's mix gate self-test
through `sandbox.run`; it needs numpy, FFmpeg and whisper-cli, which the image has. Read `out/first-render/summary.md`.

### Run an example against your engine

Each example's `build.py` takes `--url` (default `http://127.0.0.1:8080`), a key from `--tenants-file` or from
`RENDER_KEY`, and `--out`:

```bash
python3 examples/one-day-of-tides/build.py --plan-only --out out/tides
python3 examples/one-day-of-tides/build.py --out out/tides
```

`--plan-only` checks the timeline, the one edit and every pinned file without an engine. The film needs
`blender.render` and `sandbox.run`, so use the Docker engine with Blender enabled unless your native host lists both as
available. `--size ci` (the default) draws six small frames of every shot. Read `out/tides/summary.md`.

## Run one check

Each line is one command for one area, run from the repository root. "Runs in CI" marks a command that needs a running
engine or the image, so the install workflow runs it and you do not have to.

| Area | Command | What it proves |
| --- | --- | --- |
| Syntax | `python3 -m py_compile render/ops.py` (any file you changed) | The file parses. |
| Unused and undefined names | `ruff check` | Pyflakes (`F`) is selected in `pyproject.toml`; the command reads that table. |
| Verb manifest | `python3 -m render.verbs \| diff - render/VERBS.json` | The committed manifest equals what the verb table generates. Silence is a pass. |
| Generated index | `python3 docs/index/build_index.py --check` | The committed `docs/index/index.json` and `llms.txt` match the operations, skills and examples. If it exits 1, run the command without `--check` and commit both files. |
| A film's plan | `python3 examples/one-day-of-tides/build.py --plan-only --out out/plan` | The timeline, the one edit and every pinned model, texture, sky and recording check without an engine. Every film of `examples/common/scanfilm.py` takes the flag; a tutorial with a `world/compile.py` checks its compiled files with `compile.py --check`. |
| Studio kit mix gate | `(cd render && python3 -c "import sys; sys.path.insert(0, '.'); from studio import cli; sys.exit(cli.main(['mix-gate', '--self-test']))")` | A clean synthetic mix passes, then each planted fault fails. Needs numpy and FFmpeg; prints `mix-gate self-test: ok (24/24 cases)`. |
| A whole engine | `python3 render/ci/first_render.py --tenants-file "$RENDER_DATA/tenants.json" --out out/first-render` | Typst, media and Chrome steps pass against a running engine. Runs in CI. |

## Where the contracts are

When a change alters one of these, change the file in the right-hand column and nothing else.

| Contract | Where it lives |
| --- | --- |
| Wire schemas: `render.call.v2`, `render.worker_call.v2`, `render.worker_result.v2`, `render.result.v2` | [`render/protocol.py`](render/protocol.py): the constants `CALL_SCHEMA`, `WORKER_CALL_SCHEMA`, `WORKER_RESULT_SCHEMA` and `RESULT_SCHEMA`, each parsed by a section of the file with its name in the heading. |
| The op row | `OpSpec` in [`render/ops.py`](render/ops.py), with the rows in the `CORE` pack. |
| The verb manifest | The `Verb` rows (`render/verbs.py`, filled in `render/service.py`) generate [`render/VERBS.json`](render/VERBS.json). |
| The studio report envelope, `studio.report.v1` | `REPORT_SCHEMA` in [`render/studio/canon.py`](render/studio/canon.py); the field list is in [docs/agents.md](docs/agents.md#the-report-every-measuring-command-writes). |

## What else you can run

The engine's own contract tests live in the maintainers' source tree and are not part of this repository. The public
check is the install workflow, [`.github/workflows/doors.yml`](.github/workflows/doors.yml). Beyond the table above:

- A local engine with your change, `python3 -m render.cli ops list` to see your row listed and available, and a call of
  it from the CLI (`python3 -m render.cli call start --help` lists the arguments).
- `render/ci/first_render.py` and any example driver that uses what you changed.
- The install workflow on your own fork, started by hand (workflow dispatch): the native and package jobs on Windows
  and macOS (switch macOS off if you like), and the Docker job on Linux arm64. It can add the `passlist` acceptance walk,
  the tutorials (`tutorials` takes `all` or a comma-separated list of folders under `examples/`) and the identity check.
  It does not run on pushes or pull requests; a release tag (`v*`) runs the full matrix on every route and both
  architectures. Link your fork's run in the pull request.

In the pull request, say which maintainers' contract tests your change will need updated (the steps below name
them). The maintainers run and update those tests when they take the change.

## 1. A new operation

An operation is one row of the catalogue. The row decides routing, limits, what the worker collects and the text every
client reads, so most of the work is in the row and its builder.

1. **Name it and check it is new.** Names are `family.verb`, lower case (`media.verify`, `image.segment`). A new row
   starts at version 1. Read `python3 -m render.cli ops list` first: the op may exist, or `sandbox.run` may already
   cover the need.
2. **Add the row** to the `CORE` pack in [`render/ops.py`](render/ops.py) with `cpu_row(...)`:
   - `params`: one `protocol.Param` per key, with `kind` (`int`, `float`, `bool`, `enum`, `id`, `input`, `argv`,
     `numbers`, `windows`, `clips`), `required`, and the narrowest `minimum`, `maximum` or `choices` the tool accepts.
     The engine validates every call against these before anything runs.
   - `declared`: the outputs the worker collects, under `out/` (for example `("out/report.json",)`; an entry ending
     in `/` takes every file under it). `max_files` is the number of output files; the engine adds a slot for the log.
   - `state` (required): what the outputs are to a world, one of `ops.STATES`. `SOURCE` (`world_source`) when they
     are text people go on editing and a merge merges; `DERIVED` (`world_derived`) when they are built from source a
     world keeps (a scene, program, spec or cue sheet) and are rebuilt, never merged; `READS` (`reads`) when the op
     only measures or checks and writes reports; `FILES` (`files`) for file in, file out with no recipe in a world.
     The meaning of each is beside `STATES` in `render/ops.py`.
   - `model_output` (required by a test): what a trained model in the op gives back, one of `ops.MODEL_OUTPUTS`.
     `NO_MODEL` when none runs; `MODEL_DATA` when a model only reads (words, boxes, depth, a score) and code makes any
     picture or sound; `MODEL_MEDIA` when a model draws, cleans, fills, mattes or speaks the image, video or audio
     that comes back. A directory that bars AI-made media lists ops by this field.
   - `wall` (the ceiling in seconds) and, if the op is quick, `default_wall` (at least 120 s).
   - `est`: use `estimate(seconds, unit, "design estimate: ...")` until you have a measurement; use `measured(...)`
     only with the run it came from named in its `basis`.
   - `guidance`: plain sentences an agent reads in `GET /render/ops` and in every tool description. Say what the op
     makes, where the output lands, its limits and how to use it well.
   - Leave `cacheable`, `seats` and `warm` at their defaults unless you can show the need: `cacheable` only when the
     outputs are a pure function of the params and input bytes (no clock, network or unseeded randomness); more than one
     `seat` only for a fixed tool with bounded memory that runs no caller code and opens no browser, with the reason in a
     comment beside the row.
   - If the op uses Chrome, add it to `BROWSER_OPS`. If it needs a GPL-only FFmpeg filter, add it to
     `GPL_FFMPEG_OPS`, so hosts without one list it unavailable with the reason.
3. **Write the builder** in [`render/worker/ops_tools.py`](render/worker/ops_tools.py) (or `ops_media.py` for a
   structured FFmpeg op): `def <name>_command(call) -> list[str]`, named in the row as
   `command=_ops_tools("<name>_command")`. Read inputs with `one_input` and `input_names`, program paths with `tool`,
   and refuse what the tool cannot make with `raise refuse("...")`, naming the parameter. Build an argument list; never a
   shell string. For anything beyond one program call, return `_run("<python>", "<verb>", call)` and write a verb.
4. **Write the verb** in [`render/worker/tool_run.py`](render/worker/tool_run.py): `def verb_<verb>(spec)`, added to
   `VERBS`. Keep top-level imports to the standard library and import the tool's packages inside the verb. Write
   outputs under `OUT`. Call `fail("reason")` when it cannot finish. Read no network. Put the decisions (verdicts,
   measurements) in a pure module of their own beside it, as `media_verify.py` does, so they can be tested without the
   tool.
5. **Name the tool.** A new program needs a path in `protocol.IMAGE_TOOLS`, a row in `toolchain.TOOLS` for native
   hosts, and the image steps in [section 2](#2-a-new-tool-or-model-in-the-image).
6. **Document it.** Add the op to its area in [docs/ml-models.md](docs/ml-models.md) and, if it changes
   what an agent should do, to the right skill. Then rewrite the generated index with
   `python3 docs/index/build_index.py` (check it with `--check`) and commit `docs/index/index.json` and
   `docs/index/llms.txt`; a maintainers' test fails when they fall behind.
7. **Show it works.** Run it on a local engine with a small redistributable input, download the output and check it.
   Include the exact call body, the output's SHA-256 and what you checked in the pull request. Include one call the
   builder must refuse.

Maintainers' contract tests a new operation touches: `test_render_ops.py` (the table's names, order and versions; every
row's guidance and estimate rules), `test_render_tool_ops.py` (builders and runner verbs, including refusals),
`test_render_native_door.py` (every tool a builder names has exactly one toolchain row, and every op a toolchain row
names exists), and `test_render_images_manifest_shape.py` (every binary and weight has an SPDX id). A new verb also
touches `test_render_verbs.py`, which compares the table with `render/VERBS.json`.

### The support ladder

A tool or integration that is not yet an operation is tracked as a row in
[docs/ml-models.md](docs/ml-models.md#held-left-out-and-not-built-yet), with the GitHub `software-support` label
on its issue. A row moves up one stage at a time, with this evidence:

| Stage | Evidence it needs |
| --- | --- |
| Proposed | A small redistributable fixture that exercises what a caller would do. |
| Evaluating | That fixture and results in progress: exact version, delivery (image, setup, template or separate tool), runtime and hardware needs, licence review. |
| Ready | Tested inputs and outputs, failure behaviour, and platform and distribution evidence for its stated scope. |
| Available | In the operation catalogue or the published templates, with that evidence. |
| Deferred | A record of what would reopen the work. |

Record a check you skipped or could not run as skipped, never as passed.

## 2. A new tool or model in the image

1. **Check the licence** against the rules above, for the code and, separately, for any model weights.
2. **Pin and install it** in [`render/images/render_cpu.sh`](render/images/render_cpu.sh): a version variable at the
   top, a download checked against a published SHA-256 (or a size and SHA-256 you measured, with a comment saying so),
   and a short fixture check that fails the build if the tool does not run.
3. **Record it** with the recipe's helpers from [`render/images/common.sh`](render/images/common.sh):
   `render_record_binary NAME VERSION SPDX SOURCE FILE`, `render_record_weight NAME VERSION SPDX SOURCE FILE`, or
   `render_record_pip VENV_PYTHON PACKAGE SPDX`. These write the image's `IMAGE.json`, and the build stops when a
   record is incomplete.
4. **Declare it** in [`render/images/open/MANIFEST.json`](render/images/open/MANIFEST.json) under `binaries` or
   `weights`: `name`, `version`, `sha256` (or null with the reason in `source`), `spdx`, `source`, `images:
   ["render-box"]`, and `size_bytes` for weights. Add a row to [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
5. **Make it reachable.** If a builder calls it, add its path to `protocol.IMAGE_TOOLS` and a `toolchain.TOOLS` row:
   label, pinned version, licence, the ops that need it, how it is found on `PATH` and in the usual install folders,
   and, where an official build exists for that OS and architecture, a pinned download checked against the publisher's
   SHA-256. Where there is none, give the package-manager line as a hint. If an architecture's image cannot carry it,
   set `image_arches` and `image_absent` so the ops say why they are unavailable there.
6. **Models run offline.** Weights are fetched at build time by pinned revision and SHA-256 and read from the image at
   run time; a verb never downloads.
7. **Build and check.** Run the Docker build and the first-render check above. A push that changes `render/images/`
   runs the Docker jobs on your fork. Update [docs/ml-models.md](docs/ml-models.md) with the version and
   what was checked.

## 3. A new skill

A skill is a folder under [`skills/`](skills/) holding one `SKILL.md` that a coding agent reads when a task fits.

1. **Start with the frontmatter**, as the existing skills do:

   ```markdown
   ---
   name: render-box-<topic>
   description: What the skill does on Render Box, in one sentence. Use when <the task that should load it>.
   ---
   ```

2. **Build on `render-box`.** Open with "Read `render-box` first for the flow" and cover only what differs for
   your topic. Do not repeat the general flow.
3. **Name only what exists.** Every verb, op, parameter and error code you mention must be in `GET /render/ops` or
   `render/VERBS.json`. Tell the agent to read `ops_list` rather than guess a parameter.
4. **Write for an agent.** Short sections, imperative sentences, concrete calls. Say what to check after a call and
   what each likely refusal means. Never put a key or a signed link in an example.
5. **Try it.** Give an agent the skill and a real task against a local engine, and say in the pull request what it did
   and where it went wrong.
6. **List it** by rewriting the generated index: run `python3 docs/index/build_index.py` (check with `--check`) and commit
   `docs/index/index.json` and `docs/index/llms.txt`. Add a row to the skills table in [docs/agents.md](docs/agents.md)
   only if the skill is a top-level entry point; that table is a short list of the core skills. The maintainers add it to the export's
   required files (`test_render_export.py`).

## 4. A new example or tutorial

An example is a folder under [`examples/`](examples/) that builds something real against any engine and checks its own
results. Use [One Day of Tides](examples/one-day-of-tides/README.md) and [The Iris](examples/the-iris/README.md) as
models.

1. **Lay it out like the others:**

   ```text
   examples/<name>/
     README.md        what it makes, how the pieces fit, how to run it, expected results, what to do when a step fails
     CREDITS.md       rights in every file
     build.py         the driver: every call, every check, the report
     expected.json    the numbers build.py asserts, written before the run
     world/           the files of world version 0
       compile.py     sources to compiled/, deterministic, with --check
   ```

2. **One timebase.** Keep every time, frame number and cue in one editable source (The Iris uses `timeline.json`).
   Everything else that depends on timing is derived from it by `world/compile.py` into `world/compiled/`.
3. **A compile step that can fail.** `compile.py` must give the same bytes on every run, and `compile.py --check` must
   exit non-zero, naming the file, when a committed compiled file is stale.
4. **Use the shared client.** `build.py` puts `examples/` on `sys.path` and imports from `common.client`: `Report`
   for steps and the summary, `connect` to check that every op the plan needs is available, `engine_args` for the
   standard flags, and `Client` for uploads, calls, downloads checked by size and SHA-256, worlds and `media.verify`.
   See [examples/common/README.md](examples/common/README.md). Standard library only.
5. **Two versions.** Save `world/` as version 0, then make version 1 with one small authored change through
   `world_change` with `if_version: 0`, and render both. Check that the change reaches exactly the outputs it should
   and leaves the others byte-identical where the design says so.
6. **Verification that can fail.** Every check compares a measured number from a downloaded file or a `media.verify`
   report with `expected.json`. Include at least one deliberate wrong expectation that must come back `passed: false`,
   so a check that always passes is caught.
7. **Text files only.** Commit no rendered output and no binary file. Generate media at build time from code in the
   world (The Iris builds its audio from code in `world/sound/`), or publish it as a release asset and pin it in
   the example by link, byte size and SHA-256, checked before use. The README's pictures are the one exception:
   `docs/media/media.json` lists each by SHA-256 after a maintainer has looked at it, and the leak check refuses any
   other.
8. **Credits for every file.** `CREDITS.md` lists each file, how it was made and its rights. Third-party data or media
   needs its source, its licence and the credit line to use. No real person's face or voice without the consent the
   identity skill requires.
9. **List it** in [examples/README.md](examples/README.md) with the ops it uses, then rewrite the generated index with
   `python3 docs/index/build_index.py` and commit `docs/index/index.json` and `docs/index/llms.txt`. The maintainers add
   its files to the
   export's required list.
10. **Run it** against a local engine and attach `summary.md` to the pull request. Say which steps you could not run
    (for example the second engine) and why.

## 5. Measure a package

A row in the measured tables of [docs/ml-models.md](docs/ml-models.md) (the light set and wave two) is a
size and a CPU cost, taken the same way every time so rows can be compared.

1. **Start from a clean copy of the open image.** Install the one package into it, alone, on a GitHub runner (wave two used 4 vCPUs, the light set 2: write which), once
   for each architecture the image ships (amd64 and arm64). Never install two candidates into the same copy.
2. **Size is the bytes the install added**, in MB of 10^6 bytes, for the whole install: code, dependencies and weights.
   A dependency that other packages share is counted in every row that needs it, so rows do not sum to the image's
   growth; say so beside the table.
3. **CPU cost is CPU seconds of every process the task starts** (for a browser library, every Chrome process), divided
   by a named unit: per frame, per input second, per file. Run one small offline task that needs no network. Write the
   task beside the number, so a reader knows what the unit means.
4. **Write the architecture pair** as `amd64 / arm64`. Where you did not measure something, write "not measured" and
   say why; do not estimate, and do not fill a cell with the other architecture's number.
5. **Pick the stage.** A measurement is the evidence for **Evaluating** in [the support ladder](#the-support-ladder). The
   row moves to Ready only with tested inputs and outputs, failure behaviour and platform evidence, and to Available
   only once an operation or a published template carries it.

## Coding conventions

These are what the existing files do; follow them so a change reads like the code around it.

- **A docstring at the top of every module** says what the file is, the rules it keeps, and ends with a
  `Public API:` list of what other files may use. Code names in docstrings use double backticks.
- **Comments say why**, in full sentences. When a rule comes from a measured failure, the comment says what was
  measured and when. Constants are `UPPER_CASE` with a `#:` comment above that says what the value means.
- **Standard library first.** `protocol.py`, `cli.py`, `bundle.py`, `download.py` and everything the worker runs use
  only the standard library, so they run on any host and inside the image. aiohttp is imported only inside the
  functions that serve HTTP, with a `# noqa: PLC0415` comment saying why the import is late. A worker verb imports its
  tool's packages inside the verb.
- **Types and immutability.** Modules start with `from __future__ import annotations`. Functions are annotated;
  records such as `OpSpec`, `Verb` and `RenderCall` are frozen dataclasses; arguments take `Mapping` and `Sequence`.
- **Names.** Operations are `family.verb`; verbs are `noun_verb` (`world_change`), which the CLI turns into
  `render world change`; schemas are `render.<name>.v<N>`; private helpers start with an underscore.
- **Errors are named codes.** Refuse with `protocol.RenderRefusal(code, message, status)`. Codes are `UPPER_SNAKE`;
  a failed call's code must be in `protocol.ERROR_CODES`. A message is one sentence that names the parameter or input
  and never includes a link or a key. Refuse as early as possible: in validation, then in the builder's dry run, before
  a worker starts.
- **One owner per rule.** If two places need a rule, one imports it from the other (the op row for routing and text,
  `protocol` for the wire format, the host record for tool paths). Do not copy a list.
- **Lines** are kept to about 120 characters.

## Commits and pull requests

- One concern per pull request. A new operation, its builder, its tool rows and its docs go together; an unrelated fix
  goes separately.
- The commit summary says what changes for a user, in the imperative: "Add the One Day of Tides tutorial and a shared
  client for example builders". The body explains why and what was checked or measured, in plain sentences.
- The pull request lists the evidence: commands run, the fork's workflow run, output hashes, and anything not run or not
  measured. It names the maintainers' contract tests that will need changes.
- This repository is generated from the maintainers' source tree by an export (see the top of this page). Open your
  pull request here as usual; when it is accepted, a maintainer applies it to the source tree and the next export
  carries it, so the commit that lands may differ from yours.

For security problems, do not open a public issue; see [SECURITY.md](SECURITY.md).
