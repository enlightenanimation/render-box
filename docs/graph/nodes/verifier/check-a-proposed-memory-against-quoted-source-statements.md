# Check a proposed memory against quoted source statements

Verifier · `verifier:check-a-proposed-memory-against-quoted-source-statements`

Two-pass faithfulness check: first extract exact-quote statements, qualifications and unknowns from the source without seeing the proposal; then judge each clause of the proposed memory as supported, unsupported or unclear against those quotes.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/docs/research/2026-10-03-memory-source-first/run.mjs
- Also called: llm judge, memory faithfulness, source grounding
- 'llm judge' also names, in rank order: `repo:comet-ml/opik`, `verifier:judge-a-prompt-skill-against-its-own-self-check-rubric`, `verifier:llm-yes-no-ground-truth-judge`

## Links

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): read in autonomous-ai/openharness at 3a347819fc7c: store/agents/memories/eval/.gitignore, store/agents/memories/eval/README.md, store/agents/memories/eval/make-person.mjs and 2 more
- verifies [Distill a working profile from agent memories](../method/distill-a-working-profile-from-agent-memories.md) (`method:distill-a-working-profile-from-agent-memories`): read in autonomous-ai/openharness at 3a347819fc7c: store/agents/memories/eval/README.md names 'about you'
