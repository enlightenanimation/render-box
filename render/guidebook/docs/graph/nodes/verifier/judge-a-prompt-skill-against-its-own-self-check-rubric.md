# Judge a prompt skill against its own self-check rubric

Verifier · `verifier:judge-a-prompt-skill-against-its-own-self-check-rubric`

For each case, run the real skill headless to produce a prompt, then have an LLM judge score it against the ten-item self-check written in the skill; any case below threshold fails the build.

- Source: https://github.com/jnmetacode/ai-shortfilm-prompts/blob/7faf58c7e0bc05887e7db4cf6b24794d7957f13b/evals/README.md
- Also called: llm judge, prompt quality gate, skill regression eval
- 'llm judge' also names, in rank order: `repo:comet-ml/opik`, `verifier:check-a-proposed-memory-against-quoted-source-statements`, `verifier:llm-yes-no-ground-truth-judge`

## Links

- part of [ai-shortfilm-prompts](../repo/jnmetacode--ai-shortfilm-prompts.md) (`repo:jnmetacode/ai-shortfilm-prompts`): read in jnmetacode/ai-shortfilm-prompts at 7faf58c7e0bc: evals/README.md, evals/cases.json, evals/run_evals.py
- verifies [Write AI shortfilm prompts in five stages](../method/write-ai-shortfilm-prompts-in-five-stages.md) (`method:write-ai-shortfilm-prompts-in-five-stages`): read in jnmetacode/ai-shortfilm-prompts at 7faf58c7e0bc: evals/README.md names 'shortfilm prompt'
