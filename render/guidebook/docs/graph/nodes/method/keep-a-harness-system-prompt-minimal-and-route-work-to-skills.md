# Keep a harness system prompt minimal and route work to skills

Method · `method:keep-a-harness-system-prompt-minimal-and-route-work-to-skills`

The agent's system prompt only says where it is, how to be with the person and that skills say how each kind of work is done; every domain rule lives in a skill read on demand, and a test caps the prompt's word count.

- Source: https://github.com/openfilm/openfilm/blob/c856eb855f1bf31e8184e32a2bbcd857985f645a/CONTRIBUTING.md
- First published 2026-10-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/openfilm/openfilm)
- Also called: agent harness prompt, skill routing, system prompt
- 'skill routing' also names, in rank order: `method:route-each-specialist-result-through-one-skill-and-one-output-schema`

## When to use

A creative tool exposes one agent prompt to many agents (terminal and in-app).

## Decide

Anything specific to one kind of work goes into its skill; the prompt varies only by where the agent runs.

## Inputs

Base prompt, list of skills with one-line descriptions.

## Method

Write the base prompt; generate the skill list after it; test that the prompt stays under a word budget and names every installed skill.

## Expected artifact

A short system prompt and a set of skills.

## Check

Word-count test and skill-list test pass.

## Failure clue

Domain rules creeping into the base prompt.

## Provenance

openfilm/openfilm packages/openfilm/SYSTEM_PROMPT.md, src/system-prompt.mjs, src/system-prompt.test.mjs, skills/openfilm/SKILL.md

## Links

- part of [OpenFilm](../repo/openfilm--openfilm.md) (`repo:openfilm/openfilm`): method:keep-a-harness-system-prompt-minimal-and-route-work-to-skills provenance names 'openfilm openfilm'
