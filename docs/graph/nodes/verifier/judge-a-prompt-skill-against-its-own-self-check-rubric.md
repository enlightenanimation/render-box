# Judge a prompt skill against its own self-check rubric

Verifier · `verifier:judge-a-prompt-skill-against-its-own-self-check-rubric`

For each case, run the real skill headless to produce a prompt, then have an LLM judge score it against the ten-item self-check written in the skill; any case below threshold fails the build.

- Also called: llm judge, prompt quality gate, skill regression eval

## Links

- part of [ai-shortfilm-prompts](../repo/jnmetacode--ai-shortfilm-prompts.md) (`repo:jnmetacode/ai-shortfilm-prompts`)
- verifies [Write AI shortfilm prompts in five stages](../method/write-ai-shortfilm-prompts-in-five-stages.md) (`method:write-ai-shortfilm-prompts-in-five-stages`)
