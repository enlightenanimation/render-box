# Search for a capability before declaring it absent

Method · `method:search-for-a-capability-before-declaring-it-absent`

Before an agent says a feature is missing or builds a replacement, it searches the current checkout with several vocabularies (user phrase, architecture noun, owning crate or schema, command name), reads the routed skills and ownership docs, traces registrations and callers, and reports one of five verdicts.

- Source: https://github.com/LunCoSim/lunco-sim/blob/640896eb14dd3d3fa05a08bbbdb142a4c45cd1c7/skills/capability-discovery/SKILL.md
- First published 2022-05-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/LunCoSim/lunco-sim)
- Also called: capability discovery, evidence of absence, not implemented check, search before building

## When to use

A request sounds like a gap, a symbol or UI action cannot be found, or an agent is about to propose a new mechanism or fallback.

## Decide

Treat one empty search, a stale report or a failed build as a lead, not proof; reserve 'impossible' for a demonstrated contract, dependency, platform or permission limit.

## Inputs

Current worktree, request text, skill index, docs map, crate ownership index, live API if relevant.

## Method

Confirm the worktree, branch and dirty state. Translate the request into several search terms and grep skills, docs, specs, source and assets while excluding build output. Read the skill router, docs map, crate index and the relevant architecture page. If empty, retry with synonyms, standard schema property names and likely command, query, observer or tool names. Trace registrations and callers, check maintained dependencies and the live API. Report found, implemented-but-unwired, present on another branch or version, not found in the searched scope, or externally blocked.

## Expected artifact

A short capability report naming the verdict and the files or endpoints that prove it.

## Check

Another reader can follow the cited paths and reach the same verdict.

## Failure clue

An agent adds a parallel mechanism that duplicates an existing registration.

## Provenance

https://github.com/LunCoSim/lunco-sim/blob/640896eb14dd3d3fa05a08bbbdb142a4c45cd1c7/skills/capability-discovery/SKILL.md; https://github.com/LunCoSim/lunco-sim/blob/640896eb14dd3d3fa05a08bbbdb142a4c45cd1c7/AGENTS.md

## Links

- part of [LunCoSim](../repo/luncosim--lunco-sim.md) (`repo:luncosim/lunco-sim`): method:search-for-a-capability-before-declaring-it-absent provenance names 'luncosim lunco sim'
