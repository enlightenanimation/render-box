# Route media generation: configured API, then local CLI, then code art

Method · `method:route-media-generation-api-then-local-cli-then-code-art`

One routing command resolves which route makes an image or clip (configured API key, else the user's signed-in local tool, else code-drawn art) and prints the route, artifact hash and cost estimate on one line.

- Source: https://github.com/0x0funky/agent-sprite-forge/blob/7c9266a681eb78b0061fe3a497274b4576acf71a/skills/generate2dmedia/SKILL.md
- First published 2026-04-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/0x0funky/agent-sprite-forge)
- Also called: generation router, media route order, spend ledger

## When to use

Several skills need image or video generation and the available keys and tools differ per machine.

## Decide

A configured key counts as consent; code-drawn art is the last resort and must be disclosed.

## Inputs

Kind (image or video), references, provider order preference.

## Method

1) Run a capability doctor once per session listing keys and local tools. 2) Resolve the route by fixed order. 3) Generate through the single route command; record route, sha256 and estimated cost to a spend ledger. 4) Return no-route (distinct exit code) when nothing is available, letting the code-art skill take over.

## Expected artifact

Artifact plus a JSON line with route, hash and cost.

## Check

Doctor output matches routes used; spend ledger totals reconcile.

## Failure clue

Skill calls a provider directly and bypasses the ledger; silent fallback to code art.

## Provenance

https://github.com/0x0funky/agent-sprite-forge/blob/7c9266a681eb78b0061fe3a497274b4576acf71a/skills/generate2dmedia/SKILL.md

## Links

- part of [Agent Sprite Forge](../repo/0x0funky--agent-sprite-forge.md) (`repo:0x0funky/agent-sprite-forge`): method:route-media-generation-api-then-local-cli-then-code-art provenance names '0x0funky agent sprite forge'
