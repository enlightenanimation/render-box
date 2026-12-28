# Connect an AI agent

Render Box speaks MCP, so your agent can use every engine verb as a tool, and the skills in `skills/` teach it how.

This page is about the open engine you run yourself. The hosted Superdirector Cloud Render Box is a separate service
with its own MCP tools (`render_ops`, `render_quote`, `render_start`, `render_job`, and file tools that name paths in
your storage), limits and price, described in its own documentation. If SuperDirector also exposes Generative Media,
read [Choose a generator](../skills/render-box-generators/SKILL.md) before choosing a model. The self-hosted engine
does not provide those generation tools. The hosted `image.edit` modality in `gen_models` and the Render Box
`image.edit` operation have separate inputs and capabilities. Check each in its own catalogue.

## Add Render Box to your client

- The MCP address is `http://127.0.0.1:8080/render/mcp` (from another machine, your `RENDER_PUBLIC_URL`).
- Every request needs `Authorization: Bearer <key>`, `initialize` included. [Get the key](first-render.md#connect).
- It is plain JSON over HTTP, with no session id or event stream, for MCP versions `2025-06-18`, `2025-03-26` and
  `2024-11-05`.
- The tools are the engine's verbs, the same as `GET /render/verbs` and [`VERBS.json`](../render/VERBS.json). Path
  parts such as `world_id` and `call_id` become plain arguments.

**Claude Code**

```bash
claude mcp add --transport http render http://127.0.0.1:8080/render/mcp --header "Authorization: Bearer <key>"
```

**Codex**

```bash
export RENDER_KEY=<key>
codex mcp add render --url http://127.0.0.1:8080/render/mcp --bearer-token-env-var RENDER_KEY
```

<img src="media/agents-connect.webp" width="880" alt="Claude Code adds Render Box and its health check says Connected; Codex adds it and lists it as enabled">

Both commands on 4 December 2026, against the engine on a Mac. Claude Code's health check connected. Codex added the
server; it has no health check, and its connection was not tested.

**Cursor and others:** add a streamable HTTP server with the same URL and header. A client that can only start a local
command can use the CLI instead: `render <noun> <verb>` runs the same verbs (`render --help`). Every install route is
checked with `initialize`, `tools/list` and one Typst render through `tools/call`.

### Recommended: add the free Knowledge MCP (`RENDER_KNOWLEDGE_MCP_URL`)

The lean open-source engine ships core engine skills offline. For the full style, audio, and multi-tool
Knowledge Index, Render Box embeds `RENDER_KNOWLEDGE_MCP_URL` defaulting to `https://superdirector.app/mcp/knowledge`
(free with a SuperDirector account, sign-in opens in your AI app; read-only). Replace it with your own server via `RENDER_KNOWLEDGE_MCP_URL=<url>`, or disable with
`RENDER_KNOWLEDGE_MCP_URL=off`:

```bash
# Claude Code
claude mcp add --transport http render-knowledge https://superdirector.app/mcp/knowledge

# Codex
codex mcp add render-knowledge --url https://superdirector.app/mcp/knowledge
```

**Privacy.** Render Box makes no call to the Knowledge MCP itself; it only names the address for your agent. Your agent signs in there with your free SuperDirector account and its verified email. After that, each search sends its search words and the guide paths it reads to that server. Render Box never sends your files, renders, worlds, keys or job inputs there. Kept with your account: the connection (your app's name, the access you approved, when you connected and disconnected, and its sign-in tokens, only as one-way hashes); how many requests it made, for the limits, for up to a day; and, on a free account, a hashed mark for each guide opened, for two days. That you approved a connection is also counted in our analytics under your account. Your search words are not kept with your account. The latest searches and guide reads of everybody together stay in the server's memory to improve search, with no account name, and with the links, emails and keys it recognizes removed; a restart clears them. The server also counts requests per IP address for its limits, and counts connections and calls in its analytics under a hash of the IP address that changes every day, with the kind of app, without the search words or paths. This is about the Knowledge MCP address; the full Superdirector connection (`/mcp`) keeps more with your account, as Superdirector's privacy policy says. Set `RENDER_KNOWLEDGE_MCP_URL=off` to keep every search on your machine.

<img src="media/agents-tools.webp" width="880" alt="Claude Code's first event: the render server connected, and its 31 tools from call_cancel to world_version">

What your agent then holds: Claude Code, given Render Box as its only server, receives one tool per engine verb (`VERBS.json` lists them; the picture, from 4 Dec 2026, shows the 31 there were then).

## Keep a project across calls

For a creative request, read [planning](../skills/render-box-planning/SKILL.md) and describe what a successful result should look and sound like. Suggest the shortest useful path. Before each step search for the method and style separately, read each relevant skill, then check the installed operation. A new style or method calls for a new lookup. For visual direction try [look development](../skills/render-studio-look-dev/SKILL.md).

For iterations, remote work and handoffs, read [worlds](../skills/render-box-worlds/SKILL.md) before the first attempt. Reopen the accepted version or start a [source-only project](world-render.md) when authorized. Each numbered version carries its own recipe, code and source assets. Keep intermediate files and deliveries separately. Retain the link from each job to its exact world and version.

Inspect the actual media. Compare alternatives with the approved parent against the brief, including transitions and sound where available. Say what you could assess. Choose the stronger branch and suggest the next targeted change only for a gap you can name. Stop when the result meets the brief or the permitted attempts run out.

## Give it the skills

Each folder in `skills/` is one skill: a `SKILL.md` your agent reads when the task fits. Copy the whole folder into
your agent's skills folder (for Claude Code, `~/.claude/skills/` or a project's `.claude/skills/`). One skill's Blender
script (`render-box-procedural/gn_seed.py`) is GPL-3.0-or-later and lives in render-box-blender: run
`python3 render/blender_files.py examples` first to put it beside its page. The lean open-source repository ships
core engine skills offline, while the full Knowledge Index is served via `RENDER_KNOWLEDGE_MCP_URL`
(default `https://superdirector.app/mcp/knowledge`). There are 355; these are the core ones:

| Skill | Reach for it when |
| --- | --- |
| [`render-box-planning`](../skills/render-box-planning/SKILL.md) | Weigh the routes the Knowledge Index lists (steps, cheap preview, projected time, grade) and choose one, assign the supplied files and define a stop condition before spending a trial. Then read the skill for that route. |
| `render-box` | Any render: read the ops, start a call, follow it, find the outputs, read an error. |
| `render-box-blender` | A Blender scene or script: preview, final frames, frames to video. |
| `render-box-pages` | A web page to video, a still or a PDF. |
| `render-box-worlds` | Remote source storage, versions, forks, review and revision. |
| `render-box-identity` | Before any face replacement or voice conversion, with consent; and to clean a dialogue take. |
| `render-box-speech` | A spoken line made, read back or measured. |
| `render-box-cutout-inpaint` | A subject cut out, or a thing removed from a picture. |
| `render-box-detect-track-depth` | What is in a shot, where it goes and how far away it is. |
| `render-box-studio` | A film made in stages, each approved by a gate. |

**Read before computing over MCP.** Ask `docs_list` with the task or operation in `q`. Inspect the ranked
`matches`, the terms they matched, and the supporting paths in `via`. Pick a path from `skills`, read it with
`docs_get`, and check that `skill_ops` includes the requested operation. Pass the returned `skill_receipt` as a
top-level argument on `call_start`, `world_call`, `session_open` and `session_call`. For an open MCP project render also send `style_receipt` from the style skill. For `world_render_diff`,
read a skill covering `measure.visual`. A receipt lasts one hour on the same endpoint and key. If it expires,
the server restarts or the skill does not match, `SKILL_REQUIRED` lists relevant paths. Read again before
retrying. Status, cancellation and session close do not require a receipt. HTTP routes and the CLI retain
their existing arguments.

**Look first, then render.** Before any render of a project, write down the look: the goal, the style and the
checks that will say it worked. Ask `docs_list` (or `render_docs` on your `RENDER_KNOWLEDGE_MCP_URL` server) with the
request in plain words; when it names a kind of project or a style, the hosted Knowledge Index returns a `grid` object:
`project` (the skill for that kind of project), `style`, `cell` (how well that style fits that project, the route of
operations to take and the gap to expect), and `other_projects` and `other_styles` when the request could mean more
than one. Read the project skill and style guide with `docs_get` (or `render_docs`). Look them up again before each
step, not only at the start. Write only source into a world version, render each version once, and judge it against its
parent and the checks you wrote. Add complexity in the order the project skill gives, one step at a time, until the
brief is met.

**Search, then follow one link.** `docs_list` (and `render_docs` on the Knowledge MCP) ranks guides and graph nodes
together, and answers nothing when no page is about it. Every node page lists its Links and Linked from: for a
question with two parts (a job and the check or tool it needs), read the top hit, then the pages it links. On a sealed
set of 29 such questions that found the answer 83% of the time, against 66% for the top hit alone.

**Give it the map first.** Call `docs_get {}` (with no path) for a short map of the offline core skills and docs, and
connect `RENDER_KNOWLEDGE_MCP_URL` (default `https://superdirector.app/mcp/knowledge`) when you want the full hosted
Knowledge Index.

<details>
<summary>Skills served by the engine, and writing your own</summary>

An engine run from a checkout serves the skills too: `docs_list` names every skill, page and example, and `docs_get`
returns one file (or `render docs list` and `render docs get`). The public export carries an allowlisted guidebook
for Docker and package installs. An incomplete install reports `DOCS_NOT_INSTALLED`. Both index files are generated by [`build_index.py`](index/build_index.py). To
write a skill, see [contributing](../CONTRIBUTING.md#3-a-new-skill).

</details>

## A first render as tool calls

For a recipe project, use [the versioned render workflow](world-render.md). The older example below uses an unrestricted world. Call `ops_list` to see every op with its version and parameters, and which ones this host cannot run and
why. Never guess a parameter name. The poster from [the first-render page](first-render.md), as tool calls:

1. `ops_list {}`: find `typst.compile`, check it is available, note its `version`.
   Read `docs_get {"path":"skills/render-box-documents-diagrams/SKILL.md"}` and save its receipt.
2. `world_create {"files": [{"path": "poster.typ", "content_base64": "<base64 of poster.typ>"}]}`: answers `world`
   and version 0. A text file may also go as it is, `{"path": "poster.typ", "content": "<the text>"}`, written as UTF-8.
3. `call_start {"skill_receipt": "<receipt>", "schema": "render.call.v2", "op": "typst.compile", "op_version": <version>, "world": {"id": "<world>", "version": 0}, "idempotency_key": "poster-<world>-v0", "params": {"document": "poster.typ", "format": "png", "ppi": 144}}`.
   The same key and body return the same call, so a retry is safe.
4. `call_wait {"call_id": "<call_id>", "seconds": 45}` while the state is `queued` or `running`.
5. Download the PNG from its `url` (it needs no key) and compare its size and SHA-256 with the output's `bytes` and
   `sha256`. A checksum the agent did not compute itself is not a check. Links expire; `call_get` gives fresh ones.

<img src="media/agents-call.webp" width="880" alt="call_start answers queued; call_wait answers succeeded with the PNG's size and SHA-256; shasum of the download gives the same SHA-256">

Steps 3 to 5 on that engine: the call succeeded, and the SHA-256 of the downloaded PNG matches the receipt.

6. `world_change {"world_id": "<world>", "if_version": 0, "write": [{"path": "poster.typ", "content_base64": "<base64 of the edit>"}]}`:
   answers version 1 with `parent` 0, and version 0 stays.
7. `world_history {"world_id": "<world>"}` lists both.

<img src="media/agents-versions.webp" width="720" alt="world_change answers version 1 with parent version 0; world_history lists versions 0 and 1 with head 1">

## Worlds and sessions

A **world** keeps named files with a version history, so several agents can read, change and render the same files. A
**session** keeps a Blender scene or a model loaded on one machine for many quick calls.

<details>
<summary>Versions, forks, bundles, and closing a session</summary>

- `call_start {world: {id, version}}` renders exactly that version, whatever others change afterwards.
- `world_change` with `if_version` is refused `WORLD_MOVED` when a path it names changed since: read the head and
  merge. `world_create {fork: {world, version}}` branches without copying bytes.
- `world_export` packs versions into a `.rwb` bundle, and `world_import` restores it on another engine with the same
  version numbers.
- A session is `session_open`, then `session_call` per step, then `session_close`. It holds a machine until closed or
  idle, so close it when you are done.

The [worlds skill](../skills/render-box-worlds/SKILL.md) has the details, and [how several agents edit one world](../skills/render-box-worlds/SKILL.md#edit-one-world-with-several-agents) walks through a coordinator merging their changes; [several agents, one box](several-agents-one-box.md) is what happened when three did.

</details>

## Faces and voices

Load the [identity skill](../skills/render-box-identity/SKILL.md) before any `video.face_replace`, `video.lip_sync` or
`audio.voice_convert` call. Use them only with the documented consent of everyone whose face or voice is used or
replaced; if the agent cannot point to that consent, it should ask the person instead. Numbers and limits are in
[what's inside](ml-models.md#faces-and-voices).

## The examples

Every tutorial in [`examples/`](../examples/README.md) has a `build.py` that shows every call and check in order. They
all follow three rules: never make a version by hand-editing compiled files, never rerender a part whose inputs did not
change, and count a check as passed only when its number was measured from a downloaded file.

## The studio kit

The studio kit (`render/studio/`) lets a team of model agents make a film the way a studio does: one stage at a time,
each made by a model and approved by a gate before the next starts. A gate reads numbers first, then asks a small batch
of model voters, and a failed gate reruns only its own stage. The [studio skill](../skills/render-box-studio/SKILL.md)
gives an agent the rules.

Agents cannot hear, so the kit draws the sound for them:

<img src="media/sound-sheet.webp" width="720" alt="An audio sheet: lanes of effects, ambience and music for the Chain Reaction, with cut lines, loudness curves and spectrograms over a timecode ruler">

The Chain Reaction's mix as an agent reads it: cuts, loudness and spectrograms on a timecode ruler. Agents also tend to
draw slides, so the kit fails any frame that looks like a web page, a deck or an interface.

<details>
<summary>The kit's two halves, running it in <code>sandbox.run</code>, and its commands</summary>

| Half | Runs | Imports |
| --- | --- | --- |
| Driver: `records`, `store`, `driver`, `votes`, `kit` | On your machine: `from render.studio import driver` | Standard library only |
| Sandbox: everything else | Inside a `sandbox.run` call, as inputs | Standard library, numpy, Pillow; `ffmpeg`, `ffprobe`, `tesseract` |

The driver holds the signing keyring, so it never goes to a sandbox. The keyring path comes only from `--keyring` or
`STUDIO_KEYRING` and must be readable by its owner alone.

`kit.kit_inputs()` lists every sandbox file with its sha256, plus `studio_main.py`, the entry. Upload the kit once per
version (`POST /render/uploads` answers `present` for files the engine already holds), then send it beside the
command's own inputs:

```json
{"op": "sandbox.run",
 "params": {"runtime": "python", "entry": "studio_main.py", "argv": ["audio-sheet", "spec.json"]}}
```

The command writes under `out/`, and the call returns up to 64 files from there. `sandbox.run` is never cached: the
gate, not the engine, decides whether a stage reruns.

Each command takes one spec JSON and writes under `out/`; `studio_main.py --help` lists them.

| Command | What it does |
| --- | --- |
| `audio-sheet spec.json` | Draws stems, cues, cuts, words and beats as pictures, like the one above |
| `mix-gate spec.json` | Measures the master and stems against loudness, sync and speech targets |
| `mix-gate --self-test` | A clean synthetic mix, then one planted fault per blocker |
| `sheets <kind> spec.json` | Contact sheets with every tile's frame and timecode |
| `not-slide spec.json` | Fails a shot that reads as a slide, a page or an interface |
| `picture spec.json` | Checks the film's shots, colour script, light and matte seams |
| `lipsync spec.json` | Checks word times against a mouth track |

The install workflow runs `mix-gate --self-test` inside the image on both architectures, so a tool upgrade that
changes a measure fails there first.

</details>

The [reference](#reference) at the end has the report format, the records, how gates vote, how to read an audio sheet,
and the rules that keep frames looking like film.

## Reference

### The report every measuring command writes

<details>
<summary>The <code>studio.report.v1</code> envelope</summary>

```text
{schema, kind, inputs: {name: sha256}, code_digest, thresholds, thresholds_sha256,
 checks: [{id, kind: "blocker"|"warning", status: "pass"|"fail"|"not_applicable",
           value, limit, where: [{t0, t1, cue?}], tool, reason?}],
 blockers_failed, warnings_raised: [{id, cue?, exempted_by?}], verdict}
```

- A spec may override a known threshold, never add one, and the limits used are copied with their sha256 into the
  report.
- `not_applicable` means an input was missing (no music, so "music ducks under speech" cannot apply), with a reason.
- A missing tool or an exception is `fail` with value `"not_measured"`. A check nobody could run is never a pass.
- `blockers_failed` is recomputed when the report is read, so a hand-edited report does not pass.

</details>

### Records in a world

These driver records use a separate legacy layout. Keep them outside source-only projects.

<details>
<summary>Where a pipeline keeps its state</summary>

One world per department, under `pipeline/`: `graph.json` (`studio.graph.v1`, every stage with its needs, inputs,
code and gate), `targets/<id>.json` (`studio.targets.v1`, the thresholds and metrics the gate will hold the stage
to, written before any candidate), `stages/<id>.json` (`studio.stage.v1`, the stage's key, outputs, receipts and its
own verdict: done, partial, needs_input, refused or failed) and `gates/<id>.json` (`studio.gate.v1`, what the gate
approved, its evidence, verdict and signature).

- A stage's key digests its inputs, params, code and each need's approved record. A changed key reruns the stage.
- The driver signs each gate with HMAC-SHA256; a world's `actor` is a label, not an identity.
- The gate's numbers must come from the gate's own calls. Numbers an agent typed are not evidence.

`driver.plan(graph, store, keyring, code)` says which stages will run and why. `driver.run(...)` runs ready stages, at
most 8 at a time, and writes each record in one `world_change` with `if_version`.

</details>

### Gates: numbers first, then votes

<details>
<summary>How a gate decides</summary>

1. **Numbers.** The gate's measuring commands run. Any failed blocker fails the gate before a vote is read.
2. **Votes.** At least three voters of different model families, none the generator's, each admitted by a calibration
   pack with planted flaws, a shifted copy and a no-picture probe. A live vote carries a planted control from this
   film. A score whose cite is not inside the ballot's own pack abstains, and every answer names its must-fix items
   or says why there are none. The kit calls no model: your orchestrator sends the ballots.
3. **Reduce.** 2 of 3 voters pass (3 of 3 at a lock), 2 of 3 fail, anything else is `no_majority`.
4. **On fail.** The stage retries with the gate's fix note, then may bounce the work to an earlier stage. A change
   already tried is refused; a criterion failing twice, or a vote that barely gained, bounces at once. After two
   bounces, or two `no_majority` rounds in a row, it goes to a person. A `lock` gate can require a person's approval,
   which the driver never supplies.

</details>

### Reading an audio sheet

<details>
<summary>What each lane of the sheet shows</summary>

Each window (24 s by default) is one 1,600 px PNG; `per_second.json` has the same numbers as a table. Read the JSON
first. From top to bottom: a ruler with `MM:SS f<frame>` every 5 s, a red line at each cut, each transcribed word,
beats (downbeats taller), one bar per effect cue, short-term loudness per stem on a fixed −60 to 0 LUFS scale, and a
spectrogram per stem on a fixed scale so two sheets compare by eye.

`lane_status` says whether each lane was `measured`, `not_applicable` or `not_measured`. A blank lane with no status is
a bug, never silence. Voters given a sheet judge only whether sound and picture line up; loudness and sync are the mix
gate's numbers.

</details>

### Frames are film

<details>
<summary>Why a frame that looks like a slide fails</summary>

Every frame must read as a photographed or painted scene with depth. A frame that looks like a slide, a web page, an
infographic or an interface fails, however good it looks.

- Text in a frame is allowed only as a lit, in-perspective prop listed in `props.json`. The film may have one title
  and one credit card, under 8 s together.
- `not-slide` fails a shot on its sources first: prompts that ask for a slide or poster, pages with plain DOM text or
  buttons, an `ffmpeg.run` receipt that burned in `drawtext` or `subtitles`.
- Then it measures the pixels: stray OCR words, large flat rectangles, too few depth bands, static runs.
- A borderline shot goes to a person; it never passes silently.

</details>
