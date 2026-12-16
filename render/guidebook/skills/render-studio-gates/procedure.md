## Procedure in the world tree

For `render-studio-gates`: its page (SKILL.md beside this file) is at the skills' line budget, so its procedure lives here and is indexed with it.

Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Measure the candidates** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: each candidate branch holds its evidence pack · search: "evidence pack", "measure candidates"
2. **Plan the ballots** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: the ballot spec names the gate, candidates by branch, and criteria · search: "ballot spec", "rubric"
3. **Send and reduce** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_compare {world_id, candidates, verifiers}` where each candidate holds its measure reports · check: the median over orders per criterion; a voter passes calibration first · search: "vote reduce", "calibration"
4. **Owner where required** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: at animatic, mix and grade-deliver the record holds the owner's approval · search: "owner approval", "human gate"
5. **Decide and promote** · world `world_promote {world_id, branch, if_head}` the winning candidate branch · check: pass: the driver signs; fail: a fix note and a retry from the last gated version · search: "gate decision", "best of n"
6. **Record and tag** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` writes `pipeline/stages/<id>.json` and `pipeline/gates/<id>.json`, then `world_tag {world_id, version, name, checks}` · check: the tag names the gate's checks · search: "gate record", "tag"
### Assemble by merge
A gate picks among sibling branches and promotes one; it never merges candidates. Per-shot gates run on shot branches before their merge into trunk, so trunk holds only gated work; a gate after a merge reruns the stage's checks on the merged head.
### Branch to compare
Every best-of-n is n sibling branches from one version, rendered with one op and params; `world_compare` ranks when each holds its measure reports; the ballot decides; `world_promote`.
