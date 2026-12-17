---
name: render-box-worlds
description: "Reopen and render a creative project from remote code and source assets. Several agents can fork a version, edit a shared set of files and revise a scene without changing the accepted version. Keep results separate. Use for multi-shot production, iterations, identity review, continuity, cloud migration, rework and handoff. Covers quick Blender edits in a separate warm session. 项目交接、分镜制作、云端迁移、版本存档、创作树和继续返工。"
---

# Worlds on Render Box

A **world** is a set of files in one tenant and scope. A **version** records the full file list after a change. A
**fork** makes a new world from an existing version and shares its file bytes.

## Save a production you can resume

For iterative creation, open the existing project and last accepted version before the first trial. For new work, create one project when authorized. Respect explicit no-save and one-off requests. Keep one writer on the accepted version. Never start a duplicate after a timeout.

- A source-only project contains `world.render.json`, code or editable instructions in `src/` and original or explicitly selected reusable inputs in `assets/`. Include consented references and dependencies needed to resume. The recipe holds `op`, `params`, `goal`, `style`, `checks` and `sources`. List every source path exactly once, excluding the recipe. For example, a Blender scene belongs in `assets/`. A web capture declares its required root `index.html`. See `docs/world-render.md`.
- Intermediate results, caches, reports, rejected takes and deliveries stay outside this tree, even when a tool can write them. Preserve required media separately in authorized storage. A staging link expires. Canvas files can back a source import. A session checkpoint covers only its supported live state. Never put credentials or temporary URLs in a project.
- Keep a separate project record with the accepted world ID, version, parent, job IDs, decisions and remaining work. Do not add prior results to a version just to compare them. Use an existing output as a new input only when deliberately selected as reusable source with appropriate rights.

## Render, judge and revise

Before each step find and read the operation and style guides separately. Start with `render-box-planning` for goals and `render-studio-look-dev` for a visual style. Reuse a current read when the step is unchanged. Open the exact numbered version, verify its complete sources and use its declared recipe. Do not append inputs or use a session. Check that the connection supports this workflow before submitting.

- On hosted MCP inspect `world_files {canvasId, world_id, version}` without a path or prefix. Use its `render` recipe. Send `render_quote {canvasId, world:{id,version}, op, skillReceipt, styleReceipt}`. Carry the quoted request unchanged to `render_start` with both receipts at top level. Follow `render_job`.
- On the open MCP use `call_start {schema:"render.call.v2", world:{id,version}, op, op_version, params, idempotency_key, skill_receipt, style_receipt}` with the recipe’s exact operation and parameters. Follow `call_wait`. Keep all receipts private.
- Inspect the returned media against the recipe checks. Compare parent and candidate at the same times, framing and listening level. Report unreviewed channels. Branch from an accepted version to try a different approach. Record why each change is necessary, repeat only the affected step and keep the previous version when the result regresses. Stop when the goal is met, the budget runs out or another attempt lacks a concrete improvement.

## SuperDirector on a hosted workspace

Read the connected tool schemas. Use the same owned `canvasId` on all storage and world calls, or omit it throughout for default storage. Check for an existing checkpoint before writing. Use the chosen source file’s path, `sha256` and `sizeBytes` directly. Fill `bytes` from `sizeBytes`. No download or manual checksum is needed. Read `fs_stat` only when metadata is missing or the path may have changed. Never silently adopt changed bytes. For a batch, reconcile job outcomes separately from the source list.

When `fs_path` is listed on the hosted file entry, both storage read and write permissions are needed. The caller supplies a path and an exact file fingerprint. The service reads the source directly. Do not pass a URL, storage key or workspace ID. Inline UTF-8 text or base64-decoded bytes are limited to 256 KiB per file. A version contains at most 2,048 files. A linked file can be at most 5,242,880,000 bytes and must fit the remaining storage and transfer limits. Consult the live grant for quotas. If the schema allows only inline writes, report the gap and preserve the source files. Never describe a list of paths alone as a complete backup.

### Example using a Canvas source

1. Use the source metadata or `fs_stat {canvasId, path:"raw/interview.mp4"}` to prepare `entry = {path:"assets/interview.mp4", fs_path:"raw/interview.mp4", sha256, bytes}`. Declare `assets/interview.mp4` in the recipe’s `sources`.
2. For a new project, call `world_create {canvasId, files:[{path:"world.render.json", content:recipeText}], idempotency_key}` with the UTF-8 JSON. Keep the returned world ID and version. For an existing project, read `world_history {canvasId, world_id}` and verify the base. Add the source with `world_change {canvasId, world_id, if_version, write:[entry]}`. Use a numeric version. The recipe and the actual source set must agree before rendering.
3. For file creation, persist a unique 8–128 character `idempotency_key` before sending. Use ASCII letters, digits, dots, underscores, colons or hyphens. If available, read `world_files {canvasId, creation_key}` with the original key first. This checks version zero without transferring files again. Verify the manifest. If the original write is still pending, wait. Any authorized retry must reuse the exact key, files and actor and may count against transfer limits. A fork cannot use this key. If a legacy create lost its reply and has no key or ID, stop. Keep its UTC time, actor and request identifier for recovery. After a conflict or uncertain reply, read history and compare the exact files before retrying. Recheck a changed source and obtain the intended revision. Never silently refresh the expected hash or accept a newer head as the approved one.
4. Reopen `world_files {canvasId, world_id, version}` with the returned number. Compare the entire expected path set, byte counts and hashes. Check the manifest and every dependent file. Record missing, stale and unexpected files and withhold a complete handoff until reconciled. Use `world_files` with `path` for a short-lived read link when needed.
5. Where the schema offers world restore, call `fs_import {canvasId, world:{world_id, version, path:"assets/interview.mp4", sha256, bytes, fs_path:"restore/interview.mp4"}}` into a fresh path. Verify with `fs_stat`. Use the restored storage input for a later authorized render. Verify the restored dependencies separately. A rendered preview is not proof of a complete editable project.

## Other self-hosted world features

Use only advertised tools. Legacy unrestricted worlds, pipeline records and scene sessions have different storage rules. Avoid applying their output saves, stored frame comparisons or gate records to a source-only project. Keep existing data intact.

## Make and change

- `world_create {files: [{path, content} | {path, content_base64} | {path, url, sha256, bytes}]}` (at most 2048 files)
  answers version 0 and the world ID. `content` is text, written as UTF-8: send a script or a note as it is, without
  encoding it. Bytes go as `content_base64`; either inline form is at most 256 KiB. Or `world_create {fork: {world, version}}`.
- `world_change {world_id, write: [...], move: [{from, to}], delete: [path], if_version, actor}` makes the next
  version; `write` takes the same three forms. Send the version you read as `if_version` to guard the paths in your edit. An edit to unrelated paths
  can land on the current version. When a path conflicts, the engine returns `WORLD_MOVED`. Read the current version and merge before retrying.
- `actor` is a label (letters, digits, `._-`) saying who made the version; it is a note, not an identity.

## Read

`world_history {world_id}` lists the versions and who made each. `world_files {world_id, version, prefix?}` lists a
version's files, or with `path` reads one as a link (valid an hour). `world_version {world_id, version: "head"}` gives every file of a version with a read link. `world_events {world_id, since, wait_s}` is the change feed. Its
`wait_s` holds only while a session of your tenant is open on the world; with none open it answers at once, `waited: false`.

## Edit one world with several agents

Use a shared accepted version and one coordinator to integrate changes. Give each agent the exact world ID,
base version, required input files and allowed output paths. Independent work can render the same base in parallel or use cheap forks. For a shared binary scene such as a `.blend` file,
keep one owner for the final scene. Agents can make separate assets, settings or scripted edits on forks.

1. Each agent records the exact inputs it read and their SHA-256 values, the paths it intends to write, move or delete, and a small check for its result. Keep the fork and candidate output separate from the accepted world.
2. The coordinator reads the base, current target head and result. Compare each named path by content. If the head is unchanged for that path, carry the agent's change. If both branches changed the path to the same
   bytes, keep one copy. If both changed it differently, inspect and resolve it before publishing either change. A move uses both its old and new paths. For structured documents, reconcile the owning fields or entities and
   check the combined result. For a binary scene, replay compatible edits against the chosen scene and rerender the affected check.
3. Compare the declared input hashes against the current target as well. If an input changed, repeat or rerun the dependent check even when the output path is disjoint. Apply the accepted paths in one
   `world_change` with `if_version` set to the reviewed head. Record the source branch, base version and receipt
   beside the accepted result. Keep other shared writes routed through the coordinator during this review and commit.
4. Reopen the new version and check the joined result. Carry earlier checks whose full inputs still agree.

`world_change` checks only the paths it names, including both ends of a move. For `WORLD_MOVED` with named paths, reopen the current head and review those paths; with an empty list, reread the head and recheck the inputs.

## Branch, compare, merge, promote

- `world_branch {world_id, version?, name, group?}` makes a named branch: a new world listing that version's files,
  no bytes copied. `world_diff {world_id, version, to_world, to_version, hunks?}` compares any two versions from storage alone. `world_tag {world_id, version, name, checks}` names a version for good.
- `world_merge {world_id, theirs: {world, version?}}` merges at file level against the nearest common version:
  one-sided changes land, text is merged by lines, and `.blend` files, bakes, images, video, audio and derived paths
  are never merged. `merged` is the next version with two parents; `conflicted` is a merge branch with `conflicts/<n>.json`, settled with the `render-box-merge` skill.
- `world_promote {world_id, branch, if_head}` lands a branch whose history holds that head; else `WORLD_MOVED`. `branch` is the branch's world id (the `world` that `world_branch` answered), not its name; edit, render and judge the branch under that id too.
- `world.types.json` (`[{glob, type, derived?, derived_from?, recipe?}]`) marks derived paths, rebuilt, never merged.
  Type a keyed text file `curves`, `cue`, `panels`, `timeline`, `midi_region` or `json` and it merges by unit
  (channel and frame span, field, clip, note id): different units never conflict, and `world_diff` lists its units.
- `world_perf_check {world_id, timeline}` scores a `studio.timeline.v1` (the shot's frame clock) in milliseconds: sync, gaps and overlaps, curve ranges, line lengths. Run it after a merge and before a promote.
- `world_render_diff {version, to_version, frames, ids?}` measures two renders; `world_compare` ranks versions by reports.
  `owners.json` (`{owners: [{glob, branch}], shared: [glob]}`) gives paths to branches (`PATH_NOT_OWNED` for others;
  requests go to `inbox/`), and a shared path needs `if_version`. `world_change {lock: [path], actor}` holds a path for 30 minutes (`WORLD_PATH_LOCKED`) where nothing merges, such as a painted matte.

| Two contributions | Integration decision |
| --- | --- |
| One agent edits a prop pose file and another edits a lighting file. | Carry both if their inputs still match. Reopen a combined frame before accepting it. |
| Both agents edit different objects inside the same `.blend`. | Send both edits to the scene owner to replay on one selected file. Check the affected objects and a held object. |
| One agent retimes a latch, while another cut Foley against the earlier release. | Reopen the event-to-sample mapping before accepting the Foley. The paths are separate and the dependency is shared. |

## A live scene

`session_open {world: {id, scene}, op_family: "blender", compute: "cpu"}`, opened on the head, is the world's one writing
session: it keeps the scene loaded and saves it back into the world after each call, so each call is a small patch to the
scene, not a reload. A second writing session on the head is refused `WORLD_HELD`. Several agents can take turns with
`world_call {world_id, op, params, if_version}`: calls run one at a time in the order accepted (at most 16 wait). A call
whose `if_version` found the scene changed is refused `WORLD_MOVED` and nothing ran. Close the session (`session_close`) when done: it holds a machine.

## Delete and move

`world_delete {world_id, if_version?}` removes a world; files a fork or its source still lists stay. It is refused
`WORLD_HELD` while a session is open on it or a call that loaded it still runs: close them first. `world_export
{world_id, versions?}` answers a link to one bundle file; another engine's `world_import {bundle: {url, bytes}}` makes a
new world from it with the same version numbers. Equal `content` on both sides means the move kept every version.

## Many members, one wait

- `world_group_open {world_id, name, members: [{name, brief, budget, env}], parent?}` forks one branch per member (`<group>.<member>`). A member settles when its branch head holds `verdict.json` at the root: write it last.
- `world_wait {world_id, until: {branches: {group, state: settled, need: all}}, wait_s: 180}` answers once they settle, holding no session (`{head_above: n}` and `{tag: name}` too); while `met` is false, send it again.
- `world_group_close {winner}` records each member's head. Tag what you will reread: an untagged version that is not a
  head, merge, branch base or group result expires after 7 days (`WORLD_VERSION_EXPIRED`; history keeps it).

## Download a world as a file

To hand a world to a person, compress the export on your own machine; the engine only ever imports the plain `.rwb`.

- `render world pack world.rwb [--out world.rwb.gz] [--manifest m.json]` writes `world.rwb.gz` (gzip level 6, mtime 0,
  no file name, so the same `.rwb` always packs to the same bytes) and its manifest, `world.rwb.gz.json` by default:
  `render.world_download.v1 {name, compressed: {bytes, sha256}, raw: {bytes, sha256}, bundle, content}`. Ship both.
- `render world fetch <world.rwb.gz or https link> --manifest m.json [--scope s] [--actor a]` (with `RENDER_URL` and
  `RENDER_KEY`) checks the compressed size and sha256, inflates as a stream that stops at `raw.bytes`, checks the raw
  size, sha256, `bundle` and `content`, and only then puts the `.rwb` in an upload slot and calls `world_import`.
- A failed check imports nothing and names itself: `DOWNLOAD_TRUNCATED`, `DOWNLOAD_OVERSIZED`, `DOWNLOAD_HASH_MISMATCH`, `DOWNLOAD_CORRUPT`, `DOWNLOAD_CONTENT_MISMATCH`, `DOWNLOAD_MANIFEST_INVALID` (exit 2);
  `DOWNLOAD_FAILED` (exit 3) is a link or engine that did not answer. Fetch the file again; never edit the manifest to make it pass.

See `docs/tool-state.md` for operation classes. Keep secrets out of every world.

## A staged pipeline in a world

The studio kit (`render-box-studio`) keeps a film pipeline's state in one world per department, under `pipeline/`:
`pipeline/graph.json` (the stages, their needs and gates), and per stage `pipeline/stages/<id>.json` (its key,
outputs and receipts) and `pipeline/gates/<id>.json` (the signed approval). The kit's own code goes in as `studio/` inputs, so the two never collide.

- Budget the files: two records per stage plus the graph leave about 2000 of a version's 2048 paths for the
  department's own files. Keep large evidence in separate storage.
- The driver writes a stage's record and its gate's in one `world_change` with `if_version` (an integer). A
  `WORLD_MOVED` that names paths is a real conflict: read the head and plan again. One that names none lost a race: send it again.
- Never hand-edit a gate record. Its signature covers every field, and the driver reruns a stage whose gate does not verify.

More in this folder: [`field-notes.md`](field-notes.md) (notes from published guides).
