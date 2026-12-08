---
name: render-box-worlds
description: Keep a set of files on Render Box as a world with versions, so several agents can change it, render from it and fork it, and keep a Blender scene loaded for quick edits. Use when work spans many calls or many agents.
---

# Worlds on Render Box

A **world** is a set of files in one tenant and scope. A **version** records the full file list after a change. A
**fork** makes a new world from an existing version and shares its file bytes.

This page is the engine's own verbs: a self-hosted Render Box, or Studio calling its engine. The hosted Superdirector
MCP has `world_create`, `world_change`, `world_files`, `world_version`, `world_history`, `world_events`, `world_delete`
and `world_export`; its writes take `{path, content_base64}` only, and it has no `call_start {world}`, `session_open`,
`world_call`, `world_import` or `verb_list`, so a hosted render cannot load a world. Those parts below are self-hosted
only.

## Make and change

- `world_create {files: [{path, content} | {path, content_base64} | {path, url, sha256, bytes}]}` (at most 2048 files)
  answers version 0 and the world ID. `content` is text, written as UTF-8: send a script or a note as it is, without
  encoding it. Bytes go as `content_base64`; either inline form is at most 256 KiB. Or `world_create {fork: {world, version}}`.
- `world_change {world_id, write: [...], move: [{from, to}], delete: [path], if_version, actor}` makes the next
  version; `write` takes the same three forms. Send the version you read as `if_version` to guard the paths in your edit. An edit to unrelated paths
  can land on the current version. When a path conflicts, the engine returns `WORLD_MOVED`. Read the current version
  and merge before retrying.
- `actor` is a label (letters, digits, `._-`) saying who made the version; it is a note, not an identity.

## Read

`world_history {world_id}` lists the versions and who made each. `world_files {world_id, version, prefix?}` lists a
version's files, or with `path` reads one as a link (valid an hour). `world_version {world_id, version: "head"}` gives
every file of a version with a read link. `world_events {world_id, since, wait_s}` is the change feed. Its
`wait_s` holds only while a session of your tenant is open on the world; with none open it answers at once, `waited: false`.

## Edit one world with several agents

Use a shared accepted version and one coordinator to integrate changes. Give each agent the exact world ID,
base version, required input files and allowed output paths. Independent work can
render the same base in parallel or use cheap forks. For a shared binary scene such as a `.blend` file,
keep one owner for the final scene. Agents can make separate assets, settings or scripted edits on forks.

1. Each agent records the exact inputs it read and their SHA-256 values, the paths it intends to write, move or
   delete, and a small check for its result. Keep the fork and candidate output separate from the accepted world.
2. The coordinator reads the base, current target head and result. Compare each named path by content. If the
   head is unchanged for that path, carry the agent's change. If both branches changed the path to the same
   bytes, keep one copy. If both changed it differently, inspect and resolve it before publishing either change.
   A move uses both its old and new paths. For structured documents, reconcile the owning fields or entities and
   check the combined result. For a binary scene, replay compatible edits against the chosen scene and rerender
   the affected check.
3. Compare the declared input hashes against the current target as well. If an input changed, repeat or rerun
   the dependent check even when the output path is disjoint. Apply the accepted paths in one
   `world_change` with `if_version` set to the reviewed head. Record the source branch, base version and receipt
   beside the accepted result. Keep other shared writes routed through the coordinator during this review and commit.
4. Reopen the new version and check the joined result. Carry earlier checks whose full inputs still agree.

`world_change` checks only the paths it names, including both ends of a move. For `WORLD_MOVED` with named paths,
reopen the current head and review those paths; with an empty list, reread the head and recheck the inputs.

## Branch, compare, merge, promote

- `world_branch {world_id, version?, name, group?}` makes a named branch: a new world listing that version's files,
  no bytes copied. `world_diff {world_id, version, to_world, to_version, hunks?}` compares any two versions from
  storage alone. `world_tag {world_id, version, name, checks}` names a version for good.
- `world_merge {world_id, theirs: {world, version?}}` merges at file level against the nearest common version:
  one-sided changes land, text is merged by lines, and `.blend` files, bakes, images, video, audio and derived paths
  are never merged. `merged` is the next version with two parents; `conflicted` is a merge branch with
  `conflicts/<n>.json`, settled with the `render-box-merge` skill.
- `world_promote {world_id, branch, if_head}` lands a branch whose history holds that head; else `WORLD_MOVED`.
- `world.types.json` (`[{glob, type, derived?, derived_from?, recipe?}]`) marks derived paths, rebuilt, never merged.
  Type a keyed text file `curves`, `cue`, `panels`, `timeline`, `midi_region` or `json` and it merges by unit
  (channel and frame span, field, clip, note id): different units never conflict, and `world_diff` lists its units.
- `world_perf_check {world_id, timeline}` scores a `studio.timeline.v1` (the shot's frame clock) in milliseconds:
  sync, gaps and overlaps, curve ranges, line lengths. Run it after a merge and before a promote.
- `world_render_diff {version, to_version, frames, ids?}` measures two renders; `world_compare` ranks versions by reports.
  `owners.json` (`{owners: [{glob, branch}], shared: [glob]}`) gives paths to branches (`PATH_NOT_OWNED` for others;
  requests go to `inbox/`), and a shared path needs `if_version`. `world_change {lock: [path], actor}` holds a path
  for 30 minutes (`WORLD_PATH_LOCKED`) where nothing merges, such as a painted matte.

| Two contributions | Integration decision |
| --- | --- |
| One agent edits a prop pose file and another edits a lighting file. | Carry both if their inputs still match. Reopen a combined frame before accepting it. |
| Both agents edit different objects inside the same `.blend`. | Send both edits to the scene owner to replay on one selected file. Check the affected objects and a held object. |
| One agent retimes a latch, while another cut Foley against the earlier release. | Reopen the event-to-sample mapping before accepting the Foley. The paths are separate and the dependency is shared. |

## Render from a world

`call_start {world: {id, version?}}` loads that version's files as inputs under their paths; no version means the head.
Name them in params by path. A render therefore reads one consistent version, whatever others do after.

## A live scene

`session_open {world: {id, scene}, op_family: "blender", compute: "cpu"}`, opened on the head, is the world's one writing
session: it keeps the scene loaded and saves it back into the world after each call, so each call is a small patch to the
scene, not a reload. A second writing session on the head is refused `WORLD_HELD`. Several agents can take turns with
`world_call {world_id, op, params, if_version}`: calls run one at a time in the order accepted (at most 16 wait). A call
whose `if_version` found the scene changed is refused `WORLD_MOVED` and nothing ran. Close the session (`session_close`)
when done: it holds a machine.

## Delete and move

`world_delete {world_id, if_version?}` removes a world; files a fork or its source still lists stay. It is refused
`WORLD_HELD` while a session is open on it or a call that loaded it still runs: close them first. `world_export
{world_id, versions?}` answers a link to one bundle file; another engine's `world_import {bundle: {url, bytes}}` makes a
new world from it with the same version numbers. Equal `content` on both sides means the move kept every version.

## Many members, one wait

- `world_group_open {world_id, name, members: [{name, brief, budget, env}], parent?}` forks one branch per member
  (`<group>.<member>`). A member settles when its branch head holds `verdict.json` at the root: write it last.
- `world_wait {world_id, until: {branches: {group, state: settled, need: all}}, wait_s: 180}` answers once they
  settle, holding no session (`{head_above: n}` and `{tag: name}` too); while `met` is false, send it again.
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
- A failed check imports nothing and names itself: `DOWNLOAD_TRUNCATED`, `DOWNLOAD_OVERSIZED`,
  `DOWNLOAD_HASH_MISMATCH`, `DOWNLOAD_CORRUPT`, `DOWNLOAD_CONTENT_MISMATCH`, `DOWNLOAD_MANIFEST_INVALID` (exit 2);
  `DOWNLOAD_FAILED` (exit 3) is a link or engine that did not answer. Fetch the file again; never edit the manifest
  to make it pass.

## Habits

- Read the selected version and include `if_version`. If the World moves, check the named paths and the inputs before retrying.
- One world per project, forks for variants. Keep each tool's outputs by its state class (`docs/tool-state.md`).
- Check `verb_list` for whether this engine can delete a world; if not, a world stays until the operator removes the data. Put no secrets in one.

## A staged pipeline in a world

The studio kit (`render-box-studio`) keeps a film pipeline's state in one world per department, under `pipeline/`:
`pipeline/graph.json` (the stages, their needs and gates), and per stage `pipeline/stages/<id>.json` (its key,
outputs and receipts) and `pipeline/gates/<id>.json` (the signed approval). The kit's own code goes in as `studio/`
inputs, so the two never collide.

- Budget the files: two records per stage plus the graph leave about 2000 of a version's 2048 paths for the
  department's own files. Put large evidence (sheets, reports over 256 KiB) in storage and record it as
  `{url, sha256, bytes}`.
- The driver writes a stage's record and its gate's in one `world_change` with `if_version` (an integer). A
  `WORLD_MOVED` that names paths is a real conflict: read the head and plan again. One that names none lost a race:
  send it again.
- Never hand-edit a gate record. Its signature covers every field, and the driver reruns a stage whose gate does not
  verify.
