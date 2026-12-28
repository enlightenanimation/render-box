---
name: render-box-worlds
description: "Reopen and render a creative or simulation project from remote code and source assets. Several agents can fork a version, edit a shared set of files, and revise a scene without changing the accepted version. Keep results separate. Use for multi-shot production, iterations, identity review, continuity, cloud migration, rework, and handoff. Covers quick Blender edits in a separate warm session. 项目交接、分镜制作、云端迁移、版本存档、创作树和继续返工。"
---

# Worlds on Render Box

A **world** is a set of files in one tenant and scope. A **version** records the full file list after a change. A **fork** makes a new world from an existing version and shares its file bytes.

## Save a production you can resume

For iterative creation, open the existing project and last accepted version before the first trial. For new work, create one project when authorized. Respect explicit no-save and one-off requests. Keep one writer on the accepted version. Never start a duplicate after a timeout. **Reuse `world_create` and `world_change` checkpoints instead of re-sending full inputs**: upload each source once into the world and render from its numbered version. In hosted traffic of 14 to 21 December 2026, 106.6 of 122.4 GB of inputs were bytes the workspace had already sent.

- A source-only project contains `world.render.json`, code or editable instructions in `src/`, and original or explicitly selected reusable inputs in `assets/` (including consented references, MJCF/CAD assets, boundary specs, or `.blend` scenes). The recipe holds `op`, `params`, `goal`, `style`, `checks`, and `sources` (each source path listed once, excluding the recipe). A web capture declares its required root `index.html`. See `docs/world-render.md`.
- Intermediate results, caches, reports, rejected takes, and deliveries stay outside this tree. Preserve required media separately in authorized storage; staging links expire. Canvas files can back a source import. A session checkpoint covers only its supported live state. Never store credentials or temporary URLs in a project.
- Keep a separate project record with the accepted world ID, version, parent, job IDs, decisions, and remaining work. Use an existing output as a new input only when deliberately selected as reusable source with appropriate rights.

## Render, judge and revise

Start token-efficiently: run `docs_list {q, budget: 350}` (or `render_docs {q, budget: 350}`) for compact plan-first cards, then read only the chosen operation and style guides with `docs_get {path}` / `render_docs {path}` (start with `render-box-planning` for goals and `render-studio-look-dev` for visual style). On hosted or Knowledge MCP, filter operations with `render_ops {family}` or `render_ops {op}` instead of dumping the catalog; locally, filter `ops_list {}` by family or op name client-side. Reuse valid readings when the step is unchanged. Open the exact numbered version, verify its sources, and run its declared recipe. Batch like calls as one call with `items`.

- On hosted MCP inspect `world_files {canvasId, world_id, version}` without a path or prefix. Send `render_quote {canvasId, world:{id,version}, op, skillReceipt, styleReceipt}` and pass the quoted request unchanged to `render_start` with both receipts at top level. Follow `render_job`.
- On open MCP call `call_start {schema:"render.call.v2", world:{id,version}, op, op_version, params, idempotency_key, skill_receipt, style_receipt}` with the recipe's exact op and params. Follow `call_wait`. Keep all receipts private.
- For **robotics and engineering worlds (v0.2.9)**, keep MJCF, mesh, netlist, and boundary files in `assets/` and solver scripts in `src/`. Record robot-model `stability_checks` (explicit velocity damping, inertia anisotropy, `mujoco` version), rollout `max_qvel` divergence reasons, Euler/RK4/`implicitfast` integrator crosschecks, MJCF GPU-readiness audits, trajectory/MPC outputs, and structural/thermal/fluid/circuit/metrology verification residuals in the external project record so every promoted checkpoint stays reproducible.
- Inspect returned media against recipe checks, comparing parent and candidate at matched times, framing, and listening levels. Report unreviewed channels. Branch from an accepted version for competing approaches, change one cause, and promote only improvements.

## SuperDirector on a hosted workspace

Read the connected tool schemas. Use the same owned `canvasId` on all storage and world calls, or omit it throughout for default storage. Check for an existing checkpoint before writing. Fill `bytes` from `sizeBytes` and reuse `sha256` directly without re-downloading. Read `fs_stat` only when metadata is missing, the path may have changed, or to read your own text file inline (up to 16 KB). Upload a file once: `fs_upload` of bytes already held by a world version sends nothing and returns that version with the `fs_import {world}` that copies them. Reconcile batch job outcomes separately from the source list.

When `fs_path` is listed on a hosted file entry, both storage read and write permissions are required. Pass a path and exact fingerprint (no URL, storage key, or workspace ID). Inline UTF-8 or base64-decoded bytes are capped at 256 KiB per file; a version holds at most 2,048 files; a linked file is capped at 5,242,880,000 bytes subject to live grant quotas. If a schema allows only inline writes, report the gap and preserve source files. Never treat a path list alone as a complete backup.

### Example using a Canvas source

1. Read source metadata or `fs_stat {canvasId, path:"raw/interview.mp4"}` to prepare `entry = {path:"assets/interview.mp4", fs_path:"raw/interview.mp4", sha256, bytes}` and declare `assets/interview.mp4` in the recipe's `sources`.
2. For a new project call `world_create {canvasId, files:[{path:"world.render.json", content:recipeText}], idempotency_key}` and keep the returned ID and version. For an existing project read `world_history {canvasId, world_id}`, verify the base, and add the source with `world_change {canvasId, world_id, if_version, write:[entry]}`. Recipe and source set must agree before rendering.
3. Persist a unique 8–128 character `idempotency_key` (ASCII letters, digits, `._:-`) before creating. If available, check `world_files {canvasId, creation_key}` first to inspect version 0 without transferring files again. A fork cannot use this key. On a lost reply without a key or ID, stop and keep UTC time, actor, and request ID for recovery. On conflict or uncertain reply, read history and verify exact files before retrying; never silently adopt changed hashes or a newer head.
4. Reopen `world_files {canvasId, world_id, version}` with the returned number and compare the full path set, byte counts, and hashes. Use `world_files` with `path` for a short-lived read link when needed.
5. Where world restore is offered, call `fs_import {canvasId, world:{world_id, version, path:"assets/interview.mp4", sha256, bytes, fs_path:"restore/interview.mp4"}}` into a fresh path, verify with `fs_stat`, and verify dependencies separately.

## Other self-hosted world features

Use only advertised tools. Legacy unrestricted worlds, pipeline records, and scene sessions follow separate storage rules; keep existing data intact. Where operators opt into multi-tier compute routing (`RENDER_ROUTER_POLICY`, `RENDER_HOME_GPU_URLS` / `RENDER_HOME_GPU_SECRET`, off by default), worlds still pass exact versioned inputs via signed-link mailbox execution with no credentials stored in the world or on workers.

## Make and change

- `world_create {files: [{path, content} | {path, content_base64} | {path, url, sha256, bytes}]}` (max 2048 files; inline max 256 KiB) answers version 0 and the world ID. Or `world_create {fork: {world, version}}`.
- `world_change {world_id, write: [...], move: [{from, to}], delete: [path], if_version, actor}` produces the next version. Passing `if_version` guards only the paths in your edit (both ends of a move); unrelated edits land on current head. Conflicts return `WORLD_MOVED`: read head and merge before retrying.
- `actor` is a label (letters, digits, `._-`) identifying the collaborator on the version; it is a note, not an identity.

## Read

`world_history {world_id}` lists versions and actors. `world_files {world_id, version, prefix?}` lists files, or with `path` returns a 1-hour read link. `world_version {world_id, version: "head"}` returns every file with a read link. `world_events {world_id, since, wait_s}` streams changes while a tenant session is open (`waited: false` immediately when none is open).

## Edit one world with several agents

Use a shared accepted version and one coordinator. Give each agent the exact world ID, base version, required input paths, and allowed output paths. Run independent work in parallel on the same base or cheap forks; keep one owner for any shared binary scene such as a `.blend` file.

1. Each agent records input hashes read, intended writes/moves/deletes, and a small verification check, keeping forks and outputs separate from the accepted world.
2. The coordinator compares base, head, and candidate by content: carry unchanged-head paths, deduplicate identical writes, resolve diverging text/structured docs by owning fields, and replay compatible binary edits on the chosen scene before re-rendering.
3. Verify declared input hashes against the target head; rerun dependent checks whenever an input changed even on disjoint paths. Commit accepted paths in one `world_change` with `if_version` set to the reviewed head.
4. Reopen the new version and confirm the joined result.

For `WORLD_MOVED` with named paths, reopen head and review those paths; with an empty list, reread head and recheck inputs.

## Branch, compare, merge, promote

- `world_branch {world_id, version?, name, group?}` creates a zero-copy named branch. `world_diff {world_id, version, to_world, to_version, hunks?}` compares any two versions from storage alone. `world_tag {world_id, version, name, checks}` permanently names a rendered, judged version (otherwise returns `judge_required`); call `world_named` only for names returned by `world_tag` in this workspace.
- `world_merge {world_id, theirs: {world, version?}}` merges at file level against the nearest common ancestor: one-sided edits land, text merges by line, and binaries (`.blend`, bakes, images, video, audio, derived paths) never merge. `merged` creates a two-parent version; `conflicted` creates a merge branch with `conflicts/<n>.json` (settle with `render-box-merge`).
- `world_promote {world_id, branch, if_head}` lands a branch whose history contains `if_head` (else `WORLD_MOVED`); `branch` is the branch's world ID, not its name.
- `world.types.json` (`[{glob, type, derived?, derived_from?, recipe?}]`) marks derived paths (never merged) and typed keyed files (`curves`, `cue`, `panels`, `timeline`, `midi_region`, `json`) that merge by unit.
- `world_perf_check {world_id, timeline}` scores a `studio.timeline.v1` clock in milliseconds (sync, gaps/overlaps, curves, line lengths); run after merge and before promote.
- `world_render_diff {version, to_version, frames, ids?}` measures two renders; `world_compare` ranks versions by reports. `owners.json` (`{owners: [{glob, branch}], shared: [glob]}`) restricts paths (`PATH_NOT_OWNED`); `world_change {lock: [path], actor}` locks a path for 30 minutes (`WORLD_PATH_LOCKED`).

| Two contributions | Integration decision |
| --- | --- |
| One agent edits a prop pose file and another edits lighting. | Carry both if inputs still match; reopen a combined frame before accepting. |
| Both edit different objects inside the same `.blend`. | Replay both edits on the owner's chosen scene and check affected plus held objects. |
| One retimes a latch while another cuts Foley to the old release. | Reopen the event-to-sample mapping before accepting the Foley (shared dependency). |

## A live scene

`session_open {world: {id, scene}, op_family: "blender", compute: "cpu"}` on head is the world's single writing session (second attempt returns `WORLD_HELD`). Collaborators take turns via `world_call {world_id, op, params, if_version}` (FIFO, max 16 waiting; `WORLD_MOVED` if head changed). Close the session (`session_close`) when finished.

## Delete and move

`world_delete {world_id, if_version?}` removes a world (shared fork bytes remain; refuses `WORLD_HELD` while a session or call runs). `world_export {world_id, versions?}` returns a bundle link; another engine's `world_import {bundle: {url, bytes}}` recreates it with matching version numbers and `content` hash.

## Many members, one wait

- `world_group_open {world_id, name, members: [{name, brief, budget, env}], parent?}` forks one branch per member (`<group>.<member>`). Members settle by writing `verdict.json` at branch head root last.
- `world_wait {world_id, until: {branches: {group, state: settled, need: all}}, wait_s: 180}` waits with no session held (`{head_above: n}` and `{tag: name}` also accepted); resend while `met` is false.
- `world_group_close {winner}` records each member's head. Tag versions to keep: untagged non-head, non-merge, non-branch-base, non-group versions expire after 7 days (`WORLD_VERSION_EXPIRED`).

## Download a world as a file

Compress exports locally; the engine imports only plain `.rwb`:

- `render world pack world.rwb [--out world.rwb.gz] [--manifest m.json]` writes deterministic `world.rwb.gz` and `world.rwb.gz.json` (`render.world_download.v1`). Ship both.
- `render world fetch <world.rwb.gz or https link> --manifest m.json [--scope s] [--actor a]` (with `RENDER_URL` and `RENDER_KEY`) verifies compressed size/hash, streams inflation up to `raw.bytes`, checks raw size/hash/`bundle`/`content`, uploads, and runs `world_import`.
- Failed checks import nothing (`DOWNLOAD_TRUNCATED`, `DOWNLOAD_OVERSIZED`, `DOWNLOAD_HASH_MISMATCH`, `DOWNLOAD_CORRUPT`, `DOWNLOAD_CONTENT_MISMATCH`, `DOWNLOAD_MANIFEST_INVALID`, exit 2; `DOWNLOAD_FAILED`, exit 3). Refetch rather than editing the manifest.

See `docs/tool-state.md` for operation classes. Keep secrets out of every world.

## A staged pipeline in a world

The studio kit (`render-box-studio`) stores a film pipeline in one world per department under `pipeline/`: `pipeline/graph.json`, `pipeline/stages/<id>.json`, and signed `pipeline/gates/<id>.json`. The kit's code enters as `studio/` inputs. Two records per stage plus the graph leave roughly 2000 of 2048 paths for department files; keep large evidence outside. Write stage and gate records in one `world_change` with integer `if_version`, and never hand-edit a gate record.

More in this folder: [`field-notes.md`](field-notes.md) (notes from published guides).
