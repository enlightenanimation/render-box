---
name: render-box-world-tree
description: "Carry a multi-step style, creative or simulation job through a world's state tree - a version per step, a branch per alternative, compare, then assemble parts built on separate branches (parallel efforts, terrain or set pieces, animation segments) by a merge the session orders and settles itself, and promote. Use when a style page's Procedure in the world tree is followed. 创作树、分支对比、按合并组装。"
---

# Working in a world tree

Every style page ends with "Procedure in the world tree": the job as numbered steps. This page teaches the calls those
steps name. Read `render-box-worlds` for files, recipes and rendering; `render-box-merge` to settle a clash.

The index is free at every step: `docs_list {q: "<keywords>"}` answers ranked pages with their paths, `docs_get {path}`
reads one. No step locks it, and nothing is metered. Each step lists keywords to start from.

These are the open engine's names. Through Superdirector's hosted connector the index is `render_docs {q}` and
`render_docs {path}`, a render is `render_quote`, `render_start` and `render_job` (`docs/world-render.md`), and the
`world_*` calls keep their names; `world_render_diff` is the open engine's alone, so there compare the two takes'
renders with the page's Checks, such as `measure.visual` of one take's frame against the other's.

## The tree

```
trunk  v0 ── v1 ── v2 ─────────────────── v5 ── v6 ── v7 ── tag
             │      ├─ part-a  a1 ─ a2 ───┘ merge  │
             │      └─ part-b  b1 ─ b2 ──────────── ┘ merge
             ├─ take-a  t1 ┐
             └─ take-b  t1 ┴ compare ─> promote the better onto trunk
```

- **One version per step.** `world_change {world_id, write, if_version}` answers the next version. A step that fails
  its check is changed again from the last good version, never on top of a bad one.
- **Branch to try.** `world_branch {world_id, name}` answers a new world id (no bytes copied). Edit and render the
  branch by that id.
- **Compare.** Render both takes with one op and one set of params, then `world_render_diff {world_id, version,
  to_world, to_version, frames, idempotency_key}` and the page's Checks. `world_compare {world_id, candidates,
  verifiers}` ranks takes only when each holds its measure reports.
- **Promote** a single winner: `world_promote {world_id, branch, if_head}`. Picking one of N is not a merge.
- **Assemble by merge** when parts were built apart: `world_merge {world_id, theirs: {world: <the part branch's
  world id>}, if_head}` into the trunk's id. `if_head` is the trunk head you read: if another writer moved it, the
  answer is `WORLD_MOVED` with the new head; read it and merge again.

## What merge really does

| Path changed | Result |
| --- | --- |
| On one side only | taken |
| Same bytes on both | taken |
| Text on both sides, hunks apart | merged by lines (`.json`, `.py`, `.md` included, unless typed below) |
| Text on both sides, hunks overlapping or touching | conflict `diff3`, markers in the file |
| A typed file on both sides (`world.types.json` gives its glob a type: `json`, `timeline`, `curves`, `cue`, `panels`, `midi_region`, `mjcf`, `ink`, `pins`) | merged by unit (keys, channels, cues, elements): different units always land; one unit changed differently is conflict `typed`, ours kept at it |
| `.blend`, bake, image, video, audio on both sides | conflict `never_merge`, base bytes left |
| A derived path whose sources changed | left out, conflict `rebuild` |
| Deleted on one side, changed on the other | conflict `delete_modify` |

The answer is `already` (theirs is already in ours: nothing written), `merged` (ours' next version, with two
parents) or `conflicted`: ours' head is unchanged and a merge branch (named by `into`, else
`merge-<theirs' world>-<version>`) holds all that merged, the clashing text with markers, and one
`conflicts/<n>.json` per clash with its `rule`, `suggestion` and `choices`. `world_promote` refuses that branch
(`MERGE_CONFLICTED`) until no `conflicts/` file is left, and refuses with `WORLD_MOVED` if the trunk moved since the
branch forked: then merge the trunk into the merge branch first.

A merge never happens by itself. The session merges, on the procedure's instruction: what to merge, in what order,
and the clash rule. A clash is settled with the closed choices of `render-box-merge` (`take_ours`, `take_theirs`,
`take_both`, `recompute`, `regenerate`, `escalate`), the `conflicts/` files deleted, then `world_promote` the merge
branch. There is no default side.

## Set up parts so they merge clean

```
trunk v2:  world.render.json lists every part ── src/part_a.py (stub) ── src/part_b.py (stub) ── owners.json
part-a  :  writes src/part_a.py only
part-b  :  writes src/part_b.py only            ──> both merges land: no path changed on two sides
```

1. On trunk, write the assembly first: the recipe names every part's file in `sources`, and each part file exists as a
   stub that renders (an empty group, a held frame, a flat tile). Trunk renders before any part is real.
2. Write `owners.json` (`{owners: [{glob, branch}], shared: [glob]}`) with `if_version`: each part branch owns its
   globs; another branch writing them is refused `PATH_NOT_OWNED` and writes its request to `inbox/`.
3. Shared files (the look, the palette, the recipe) are trunk's. A part that needs a change to them asks; trunk
   changes them once, and every part merges trunk in again (`world_merge` with the part branch's id as `world_id` and
   `theirs: {world: <trunk id>}`).
4. Never let two parts write one binary: a `.blend` or a bake is rebuilt from merged scripts, never merged.

## A project world holds sources only

A world with `world.render.json` keeps only `src/`, `assets/` and the recipe, so change the steps above and below so
(the three patterns were run this way on a live engine on 15 December 2026):

- `owners.json`, like any other control file at the root, is refused: name each branch's files in its brief.
- There is no `verdict.json`: a member writes once, when done, and you wait for `state: "changed"`, not `settled`.
- A merge that would clash is refused `BAD_REQUEST` naming `conflicts/1.json` (an engine fault), and the merge branch
  it opened stays empty and keeps its name. Instead read both sides of the file, write ours' exact bytes of it on
  their branch, merge again, then write your decision on trunk as the next version.
- Keep a merge session's records (`merge/`) outside the world.

## Pattern 1: efforts of parallel attempts, merged into one world

Three agents improve one scene at once, each on a different concern.

1. `world_group_open {world_id, name: "polish", members}` with members `light`, `materials`, `camera`, each with a
   brief naming the files it may touch (`src/light.py`, `src/materials.py`, `src/camera.py`).
2. Each member changes and renders its branch, writes `verdict.json` last. `world_wait {world_id, until}` returns when
   all settle.
3. `world_group_close {world_id, group}` records each member's head. Every member wrote its own `verdict.json`, so
   that path clashes on the second merge: delete it on each member branch first, `world_change {world_id: <member
   branch>, delete: ["verdict.json"]}`.
4. Merge in the order of dependency: `camera` first (it frames everything), then `light`, then `materials`. After each,
   render the merged version and run the page's Checks before the next merge.
5. Clash rule: a hunk both touched in a shared script goes `take_both` in the stated order when the two intents are
   separate keys, else `escalate`; never keep both hunks only to clear the markers.

## Pattern 2: terrain or set pieces on separate branches, merged into one scene

1. Trunk v1 holds `src/scene.py` that imports `src/pieces/<name>.py` for each piece, each a stub at its place.
2. `world_branch {world_id, name: "piece-north"}` and one per piece; each writes only its own piece file and renders
   the piece alone with the trunk's camera.
3. Merge pieces from the ground up: the base terrain, then pieces that sit on it, then props and dressing. A seam is
   checked after each merge on the trunk render (edges meet, no gap, no double).
4. Clash rule: a height or a placement both pieces changed is a decision of the trunk's layout file, never of a piece;
   the `.blend` is rebuilt from the merged scripts (`recompute`).

## Pattern 3: animation segments built per branch, merged in order

1. Trunk holds `src/cut.json` (the edit: segment ids, frame ranges, transitions) and one stub per segment
   `src/seg/01.py`, `src/seg/02.py`, ... that renders a held frame of the right length.
2. One branch per segment; each animates its range only, starting from the pose the segment before ends on (written
   in `src/cut.json` by trunk, so both sides agree).
3. Merge in timeline order, 01, 02, 03. With disjoint paths the order changes no bytes; it is the order of checks:
   after each, render across the cut and check the pose and motion match at the boundary frame.
4. Clash rule: frame ranges and handles belong to `src/cut.json` on trunk; a segment that needs more frames asks, trunk
   changes the cut, and later segments merge trunk in before they merge back.

## Finish

Grade and sound go on trunk after the last merge, one version each. `world_tag {world_id, version, name, checks}`
names the delivered version with the checks that passed. Keep the parts' branches until the tag stands.
