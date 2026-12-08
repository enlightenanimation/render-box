# Write host-neutral agent skills

Method · `method:write-host-neutral-agent-skills`

Rules for skills that Claude Code, Codex and Antigravity share: name and description frontmatter only, no host-specific fields, relative paths inside the skill, setup that resolves current versions at install, and no obvious guidance.

- Source: https://github.com/htdt/godogen
- Also called: agent skills format, portable skills, skill authoring

## When to use

Publishing agent skills meant for several agent hosts.

## Decide

Keep only what the model cannot infer or discover fast; never pin versions from memory; describe the current design as if it always was.

## Inputs

A skills/ directory, one folder per skill.

## Method

Frontmatter name equals the folder name plus a description; reference sibling files by relative path; put user-only needs (keys, hardware) in the README; link external tool docs with a short summary instead of copying them.

## Expected artifact

Portable SKILL.md folders installable with a skills CLI.

## Check

Install the same skill on each host and confirm it loads and triggers.

## Failure clue

Host variables or Codex-only metadata in a shared skill; stale pinned versions.

## Provenance

https://github.com/htdt/godogen (AGENTS.md)

## Links

- part of [godogen](../repo/htdt--godogen.md) (`repo:htdt/godogen`)
