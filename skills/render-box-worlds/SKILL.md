---
name: render-box-worlds
description: Keep a set of files on Render Box as a world with versions, so several agents can change it, render from it and fork it, and keep a Blender scene loaded for quick edits. Use when work spans many calls or many agents.
---

# Worlds on Render Box

A **world** is a set of files in one tenant and scope. A **version** records the full file list after a change. A
**fork** makes a new world from an existing version and shares its file bytes.

## Make and change

- `world_create {files: [{path, content_base64} | {path, url, sha256, bytes}]}` (at most 256 files) answers version 0 and
  the world ID. Or `world_create {fork: {world, version}}`.
- `world_change {world_id, write: [...], move: [{from, to}], delete: [path], if_version, actor}` makes the next
  version. Send the version you read as `if_version` to guard the paths in your edit. An edit to unrelated paths
  can land on the current version. When a path conflicts, the engine returns `WORLD_MOVED`. Read the current version
  and merge before retrying.
- `actor` is a label (letters, digits, `._-`) saying who made the version; it is a note, not an identity.

## Read

`world_history {world_id}` lists the versions and who made each. `world_files {world_id, version, prefix?}` lists a
version's files, or with `path` reads one as a link (valid an hour). `world_version {world_id, version: "head"}` gives
every file of a version with a read link. `world_events {world_id, since, wait_s}` is the change feed. Its
`wait_s` holds only while a session of your tenant is open on the world; with none open it answers at once, `waited: false`.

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

- Read the head, change with `if_version`, retry on `WORLD_MOVED`. Never assume nobody else is writing.
- One world per project; fork to try a variant without touching the original.
- Check `verb_list` for whether this engine can delete a world; if not, a world stays until the operator removes the data. Put no secrets in one.

## A staged pipeline in a world

The studio kit (`render-box-studio`) keeps a film pipeline's state in one world per department, under `pipeline/`:
`pipeline/graph.json` (the stages, their needs and gates), and per stage `pipeline/stages/<id>.json` (its key,
outputs and receipts) and `pipeline/gates/<id>.json` (the signed approval). The kit's own code goes in as `studio/`
inputs, so the two never collide.

- Budget the files: two records per stage plus the graph leave about 220 of a version's 256 paths for the
  department's own files. Put large evidence (sheets, reports over 256 KiB) in storage and record it as
  `{url, sha256, bytes}`.
- The driver writes a stage's record and its gate's in one `world_change` with `if_version` (an integer). A
  `WORLD_MOVED` that names paths is a real conflict: read the head and plan again. One that names none lost a race:
  send it again.
- Never hand-edit a gate record. Its signature covers every field, and the driver reruns a stage whose gate does not
  verify.
