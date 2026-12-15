# Keep a capped incident log that agents probe for repeats

Method · `method:keep-a-capped-incident-log-that-agents-probe-for-repeats`

A short log of costly incident kinds (what went wrong, what it cost) that design, test and hardening agents read and try to reproduce against each change.

- Source: https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/factory/prompts/harden.md
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/ROAM-game-org/road-machiners)
- Also called: incident log, lessons learned for agents, postmortem memory, regression probes

## When to use

Agents keep repeating the same class of mistake across changes, and a long postmortem archive goes unread.

## Decide

One entry per kind of incident, three fixed lines (ID, what, cost); a repeat updates its entry instead of adding one; only incidents that cost rounds, players, saves or much work get an entry; cap the log length.

## Inputs

Returned, denied or hotfixed issues with their comments; the fix commit and git blame of the lines it changed.

## Method

An incident stage reads each batch issue, finds the cause feature via the fix diff and blame, and writes or updates entries without issue numbers, hashes or dates. The hardening stage reads the log, tries to prove each plausible repeat with a probe, and fixes proven repeats before code review.

## Expected artifact

docs/incident-log.md with short generic entries; hardening reports naming probes per incident.

## Check

Every entry has exactly the three lines; a hardening run lists which incidents it probed and the result.

## Failure clue

Entries naming specific issues or dates that a fresh agent cannot generalise from; duplicate entries for one kind; invented costs.

## Provenance

https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/factory/prompts/incident.md ; factory/prompts/harden.md ; docs/incident-log.md

## Links

- part of [road-machiners](../repo/roam-game-org--road-machiners.md) (`repo:roam-game-org/road-machiners`): method:keep-a-capped-incident-log-that-agents-probe-for-repeats provenance names 'roam game org road machiners'
