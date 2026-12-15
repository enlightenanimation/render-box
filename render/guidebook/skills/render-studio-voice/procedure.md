## Procedure in the world tree

For `render-studio-voice`: its page (SKILL.md beside this file) is at the skills' line budget, so its procedure lives here and is indexed with it.

Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Cast once per character on trunk** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: `voice/spec/<char>.json` written from the bible, never a real person's voice · search: "voice casting", "voice description"
2. **One branch per character** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_branch {world_id, name}` named `voice-<char>`; it owns `voice/<line>/` for that character's lines · check: no branch writes another character's lines · search: "character voice", "voice branch"
3. **Direct and generate 8 takes** · ops `audio.speak` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: one direction object per line; the words are the script's · search: "voice direction", "takes"
4. **Conform and transcribe** · ops `audio.transcribe` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: each take at 48 kHz mono; each transcript matches the line · search: "conform take", "transcribe"
5. **Measure and draw** · ops `sandbox.run`, `audio.speaker_match` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the take check passes; the speaker matches the cast voice · search: "take check", "speaker match"
6. **Pick and trim** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: `voice/<line>/pick.wav` trimmed at first and last word with its `pick.json` · search: "pick take", "trim"
7. **Assemble by merge** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_merge {world_id, theirs, if_head}` per character branch, in order of first line spoken · check: after each merge every line of the script has at most one pick · search: "merge voices", "line coverage"
### Assemble by merge
Characters are voiced on their own branches and merged into trunk in order of first appearance; each owns its lines' folders, so merges land clean. Audio never merges: one line picked on two branches is an ownership error, `escalate`.
### Branch to compare
Takes are compared within a branch by the ballot, not by merge; the pick is a version.
