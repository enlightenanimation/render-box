## Procedure in the world tree

For `render-studio-grade-deliver`: its page (SKILL.md beside this file) is at the skills' line budget, so its procedure lives here and is indexed with it.

Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Tone-map once per source** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every route's frames are display-referred · search: "tone map", "AgX"
2. **One branch per scene** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_branch {world_id, name}` named `grade-<scene>`; it owns that scene's grade files · check: one reference frame per scene and light state · search: "scene grade", "reference frame"
3. **Fit and bake the match** · ops `sandbox.run`, `video.grade_match` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the fit converges; the cube is written · search: "grade match", "LUT bake"
4. **Apply and conform** · ops `sandbox.run`, `video.grade` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the master conforms to the lock's frame count · search: "apply grade", "conform"
5. **Merge the scenes in film order** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_merge {world_id, theirs, if_head}` · check: after each merge the grade check runs across the new scene cut · search: "merge grade", "scene cut"
6. **Measure and encode** · ops `video.frames`, `measure.grade` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the grade check passes on graded frames · search: "grade check", "encode"
7. **Gate on the delivered bytes** · ops `media.verify`, `media.probe` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every delivery check passes on `deliver/final.webm` · search: "delivery checks", "qc report"
8. **Lock and tag** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` writes `pipeline/stages/<id>.json` and `pipeline/gates/<id>.json`, then `world_tag {world_id, version, name, checks}` names the gated version · check: the owner approves; the tag is the film · search: "deliver lock", "final tag"
### Assemble by merge
Scenes are graded on their own branches and merged in film order; each owns its grade files, so merges land clean. Graded video never merges: rebuild the master on trunk after the last merge (`recompute`). Clash rule: the look file is trunk's; a scene that needs it changed asks in `inbox/`.
### Branch to compare
Two grades of one scene are sibling branches; `world_render_diff` on the same frames; the owner picks; `world_promote`.
