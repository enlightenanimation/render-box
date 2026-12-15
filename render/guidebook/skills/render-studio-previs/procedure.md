## Procedure in the world tree

For `render-studio-previs`: its page (SKILL.md beside this file) is at the skills' line budget, so its procedure lives here and is indexed with it.

Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Plan before geometry** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: `previs/shots.json` in metres, Z up, origin at one named landmark · search: "previs plan", "camera plan"
2. **Set on trunk, cameras per shot branch** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_branch {world_id, name}` named `previs-<id>` per moving-camera shot; trunk owns the set builder, each branch `previs/camera/<id>.json` · check: the set builds once on trunk; branches change cameras and marks only · search: "set build", "shot camera"
3. **Build and check before rendering** · ops `human.build`, `blender.preview` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the build check passes: units, scale, marks in frame · search: "build previs", "scale check"
4. **Render clay frames** · ops `previs.render`, `blender.preview` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: one call per shot's clip range; depth written beside the frames · search: "clay render", "previs frames"
5. **Look and adjust** · ops `media.probe` · world `world_change {world_id, write, if_version}` · check: one variable a pass (lens, height, a mark), the old pass kept as a version · search: "lens choice", "camera height"
6. **Assemble by merge** · ops `media.probe` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per shot branch, in film order · check: after each merge the set still builds and every merged camera renders its range · search: "merge cameras", "previs assembly"
7. **Gate and tag** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` writes `pipeline/stages/<id>.json` and `pipeline/gates/<id>.json`, then `world_tag {world_id, version, name, checks}` names the gated version · check: the vote passes per shot · search: "previs gate", "previs vote"
### Assemble by merge
The set is trunk's; each shot's camera and actor marks are built on `previs-<id>` and merged in film order. `previs/previs.blend` never merges: it is rebuilt on trunk from the merged scripts and camera files (`recompute`). Clash rule: a set change a shot needs goes to `inbox/`; trunk changes the set once and every open shot branch merges trunk in.
### Branch to compare
Two lenses or two heights for one shot are sibling branches of `previs-<id>`; render both with one op and params; `world_render_diff`; keep the one the card's intent reads best in; `world_promote`.
