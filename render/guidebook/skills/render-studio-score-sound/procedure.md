## Procedure in the world tree

For `render-studio-score-sound`: its page (SKILL.md beside this file) is at the skills' line budget, so its procedure lives here and is indexed with it.

Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Theme and tempo on trunk** · ops `sandbox.run` · world `world_change {world_id, write, if_version}` · check: motif, tempo map and pitch-to-hue curve written and checked · search: "theme", "tempo map"
2. **Spot from the picture lock** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: `sound/cues.json` from the R3 tag: every beat says what is heard · search: "spotting", "cue sheet"
3. **One branch per cue** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_branch {world_id, name}` named `cue-<id>`; each owns its `music/<cue>.mid` and `music/<cue>_plan.json` · check: no cue branch writes the tempo map or the cue sheet · search: "music cue", "cue branch"
4. **Compose and check in sections** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the score check passes on the cue's plan and notes · search: "compose cue", "score check"
5. **Render the cue** · ops `sandbox.run`, `score.from_cuts` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the cue's length matches its picture span · search: "render cue", "cue length"
6. **Effects and ambience on their own branch** · ops `ffmpeg.run` · world `world_branch {world_id, name}` named `sfx` · check: each effect has a CC0 source recorded · search: "sound effects", "ambience"
7. **Assemble by merge** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_merge {world_id, theirs, if_head}` cues in film order, then `sfx` · check: after each merge `music/score.mid` is rebuilt on trunk and the stems play against the lock · search: "merge cues", "score timeline"
### Assemble by merge
Cues are composed on their own branches and merged in film order, effects last. Type the cue sheet `cue` and region files `midi_region` in `world.types.json`: different cues and notes merge; new notes from two branches in one bar clash (harmony is not additive). The tempo map is one owner's file typed `merge: false`. Clash rule: a bar both changed goes to the cue that owns the span; stems never merge, rebuild them (`recompute`).
### Branch to compare
Two arrangements of one cue are sibling branches; render both; the vote picks; `world_promote`.
