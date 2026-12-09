# Skill trigger evals

Verifier · `verifier:skill-trigger-evals`

A list of user queries labelled should_trigger true or false, scoring whether an agent routes to the skill only when it should; catches over- and under-broad skill descriptions.

- Source: https://github.com/NVIDIA/skills/tree/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/bionemo-boltz2-nim/evals/trigger_evals.json
- Also called: description trigger test, should_trigger, skill routing eval, trigger_evals.json

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`)
- verifies [Agent skill (SKILL.md folder)](../format/skill-md.md) (`format:skill-md`)

## Linked from

- [Measure first-try tool use with a blind agent](../method/measure-first-try-tool-use-with-a-blind-agent.md) (`method:measure-first-try-tool-use-with-a-blind-agent`) alternative to this
- [Route a game request by engine fingerprint to a minimal skill set](../method/route-a-game-request-by-engine-fingerprint-to-a-minimal-skill-set.md) (`method:route-a-game-request-by-engine-fingerprint-to-a-minimal-skill-set`) uses this
- [Route a pixel-art brief to the narrowest skill and map vibes to settings](../method/route-a-pixel-art-brief-to-the-narrowest-skill-and-map-vibes-to-settings.md) (`method:route-a-pixel-art-brief-to-the-narrowest-skill-and-map-vibes-to-settings`) verifies this
- [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`) uses this
