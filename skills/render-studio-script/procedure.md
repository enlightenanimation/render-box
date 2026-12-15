## Procedure in the world tree

For `render-studio-script`: its page (SKILL.md beside this file) is at the skills' line budget, so its procedure lives here and is indexed with it.

Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Load the type and beat sheet on trunk** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: the sidecar's beats run contiguous from 0 to the runtime · search: "script type", "beat sheet"
2. **Three drafts as branches** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_branch {world_id, name}` three times, `draft-a` to `draft-c`; each writes `script/script.fountain` and `script/script.json` · check: no draft saw another · search: "three drafts", "fountain script"
3. **Role-play and cut on each branch** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: every spoken line the picture or sound already shows is deleted; the word budget holds · search: "role-play pass", "cut pass"
4. **Check the numbers** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: no blocker in the script check on the branch · search: "script check", "word budget"
5. **Table read** · ops `audio.speak`, `audio.transcribe` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: each line's take is written under `script/table_read/` and its transcript matches the line · search: "table read", "line timing"
6. **Lock and promote** · world `world_diff {world_id, version, to_world, to_version}` between drafts, then `world_promote {world_id, branch, if_head}` with the survivor · check: the lock vote passes on the promoted draft · search: "script lock", "lock vote"
7. **Gate and tag** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` writes `pipeline/stages/<id>.json` and `pipeline/gates/<id>.json`, then `world_tag {world_id, version, name, checks}` names the gated version · check: the lock record names the draft · search: "script gate", "lock"
### Assemble by merge
Drafts are compared and one is promoted, never merged: two scripts' lines interleaved by a merge are no script. Revision rounds after the pick are versions on trunk, one note a version, so each round can be reverted alone.
### Branch to compare
Branch three drafts from the beat sheet's version; `world_diff` with `hunks` shows them line by line; the lock picks; `world_promote`.
