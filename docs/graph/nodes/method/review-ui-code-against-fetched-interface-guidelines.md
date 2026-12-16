# Review UI code against fetched interface guidelines

Method · `method:review-ui-code-against-fetched-interface-guidelines`

Fetch the current guideline document, read the named files, and report each violation as file:line with the rule; the same shape reviews prose against a writing handbook.

- Source: https://github.com/vercel-labs/agent-skills/blob/5a37a6329fbad3666c3207392a6a7c0110e92efb/skills/web-design-guidelines/SKILL.md
- First published 2025-12-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/vercel-labs/agent-skills)
- Also called: ui review, web interface guidelines, writing guidelines review
- 'ui review' also names, in rank order: `method:critique-a-ui-with-isolated-design-review-and-detector-passes`

## When to use

Asked to review UI, accessibility, UX or docs voice.

## Decide

Use the latest fetched rules, not memory; report terse file:line findings.

## Inputs

Files or glob, guideline URL.

## Method

Fetch the rules; read each file; check every rule; output findings grouped by file.

## Expected artifact

A findings list.

## Check

Every finding cites a rule and a line.

## Failure clue

Stale rules from memory.

## Provenance

https://github.com/vercel-labs/agent-skills/blob/5a37a6329fbad3666c3207392a6a7c0110e92efb/skills/web-design-guidelines/SKILL.md; https://github.com/vercel-labs/agent-skills/blob/5a37a6329fbad3666c3207392a6a7c0110e92efb/skills/writing-guidelines/SKILL.md

## Links

- part of [Vercel agent skills](../repo/vercel-labs--agent-skills.md) (`repo:vercel-labs/agent-skills`): method:review-ui-code-against-fetched-interface-guidelines provenance names 'vercel labs agent skills'
