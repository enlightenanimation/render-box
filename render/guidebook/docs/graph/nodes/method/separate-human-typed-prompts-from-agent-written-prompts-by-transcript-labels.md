# Separate human-typed prompts from agent-written prompts by transcript labels

Method · `method:separate-human-typed-prompts-from-agent-written-prompts-by-transcript-labels`

Recover what the owner actually asked by keeping only transcript user turns labelled human from interactive entry points and dropping prompts whose opening text first appears in agent-authored text or that open with a role assignment.

- Source: https://github.com/thedotmack/claude-mem/blob/0714da95abbb43b5158215275f6e5583562152e8/plugin/skills/owner-goals/scripts/export_owner_prompts.py
- First published 2025-08-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/thedotmack/claude-mem)
- Also called: owner prompts, prompt provenance, taste rules from prompts

## When to use

Mining goals, rules or taste from session logs where agents also write prompts to subagents and headless runs.

## Decide

Trust the transcript's own origin labels first, then a provenance check against earlier agent text.

## Inputs

Claude Code and Codex session transcripts for N days.

## Method

1) Keep user messages labelled human from interactive entry points, not sidechain or meta. 2) Drop headless, SDK and subagent sessions. 3) Mark a prompt agent-written if its opening appears earlier in assistant text or tool inputs, or if it opens with a role assignment and runs long. 4) Trim pasted material; write owner prompts oldest first with date, tool and project, plus an excluded list for audit.

## Expected artifact

owner-prompts.md and an excluded-prompts file.

## Check

Spot-check the excluded list: each item should trace to an agent-authored source.

## Failure clue

Delegation briefs counted as the owner's words.

## Provenance

https://github.com/thedotmack/claude-mem/blob/0714da95abbb43b5158215275f6e5583562152e8/plugin/skills/owner-goals/scripts/export_owner_prompts.py ; https://github.com/thedotmack/claude-mem/blob/0714da95abbb43b5158215275f6e5583562152e8/plugin/skills/owner-goals/SKILL.md

## Links

- part of [claude-mem](../repo/thedotmack--claude-mem.md) (`repo:thedotmack/claude-mem`): method:separate-human-typed-prompts-from-agent-written-prompts-by-transcript-labels provenance names 'thedotmack claude mem'
