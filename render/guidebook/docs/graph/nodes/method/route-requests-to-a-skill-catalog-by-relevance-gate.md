# Route requests to a skill catalogue by a relevance gate

Method · `method:route-requests-to-a-skill-catalog-by-relevance-gate`

A small always-on finder skill (or prompt hook) detects when a request belongs to a vendor's domain, looks up the live catalogue and recommends the matching skill, staying quiet on generic look-alike words.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/plugins/nvidia-skills/skills/nvidia-skill-finder/SKILL.md
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: catalogue router, prompt hook routing, skill finder, skill router
- 'skill router' also names, in rank order: `method:route-a-pixel-art-brief-to-the-narrowest-skill-and-map-vibes-to-settings`, `method:route-skills-by-work-phase`

## When to use

A large skill catalogue exists but the needed skill is not installed or not named by the user.

## Decide

Activate on domain relevance (product names, distinctive task phrases), not on generic verbs like route, optimize or deploy.

## Inputs

The user prompt, the workspace, the live catalogue.

## Method

Check the prompt for strong domain signals; if none, stay silent. Otherwise query the live catalogue (the source of truth for names) rather than a frozen copy, map ambiguous requests through a stable taxonomy, and recommend the best match. Never install or modify skills without the user's yes; a match is only a recommendation. A prompt-submit hook can run the same router before the agent starts.

## Expected artifact

A recommendation naming one or a few catalogue skills, with install steps awaiting approval.

## Check

Eval cases with positive prompts and look-alike negatives: the finder fires on the first and stays quiet on the second.

## Failure clue

Fires on generic "deploy" or "route" requests; recommends a skill name that is not in the live catalogue.

## Provenance

NVIDIA/skills plugins/nvidia-skills/skills/nvidia-skill-finder/SKILL.md and scripts/lib/compass/entry_prompt.py @27b6f9c

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:route-requests-to-a-skill-catalog-by-relevance-gate method names 'skills'

## Linked from

- [Skill routing and behaviour eval cases](../verifier/skill-routing-eval-cases.md) (`verifier:skill-routing-eval-cases`) verifies this
