## Procedure in the world tree

For `render-studio-shots`: its page (SKILL.md beside this file) is at the skills' line budget, so its procedure lives here and is indexed with it.

Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Plan the takes on the shot branch** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_branch {world_id, name}` named `shots-<id>` · check: two takes a shot, three for performance; each asks for 1 to 2 s more than the cut · search: "plan takes", "shot route"
2. **Takes as branches** · ops `blender.preview` · world `world_branch {world_id, name}` per take, then `world_call {world_id, schema, op, op_version, params, idempotency_key}` for the draft · check: each draft renders on its route's draft tier · search: "draft take", "route A B C"
3. **Conform** · ops `ffmpeg.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: 24 fps, the cut's frame count, no audio · search: "conform take", "frame count"
4. **Measure** · ops `video.frames`, `measure.visual`, `audio.transcribe` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: first and last frames match the anchors; the shot checks pass · search: "shot check", "anchor match"
5. **Compare and pick** · ops `measure.visual` · world `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` between takes, then `world_promote {world_id, branch, if_head}` · check: the vote picks; at most two adjust rounds a take · search: "take vote", "compare takes"
6. **Final** · ops `blender.render`, `media.verify` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the winner regenerated at the final tier with its provenance receipt · search: "final render", "provenance"
7. **Assemble by merge** · ops `media.verify` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per shot branch into trunk, in the cut order of `animatic/cuts.json` · check: after each merge the edit proxy plays across the new cut · search: "merge shots", "cut order"
### Assemble by merge
Each shot is made on `shots-<id>` and merged into trunk in cut order; each owns `shots/<id>/`. Video never merges: a clash is an ownership error, `escalate`. When many shots are ready at once the session merges them one by one in cut order and checks each cut before the next.
### Branch to compare
Takes are sibling branches of the shot branch rendered with one route and params; `world_render_diff` beside the ballot; `world_promote` the pick.
