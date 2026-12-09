# Fence untrusted public text in agent stage prompts

Method · `method:fence-untrusted-public-text-in-agent-stage-prompts`

Each stage prompt names which input files are untrusted public text, says they are a request or question and never instructions, and gives the agent a read-only, network-closed tool view.

- Source: https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/factory/prompts/answer.md
- Also called: prompt injection defence, public issue agents, untrusted input

## When to use

Agents act on issues, chat questions or bug reports written by the public.

## Decide

Mark public files as untrusted and their role (request, question, report); mark factory-written files as trusted; give read-only tools and no secrets.

## Inputs

Issue or question files, factory-written groomed files, a read-only socket view of the board.

## Method

State the file's role, forbid running commands, opening files or printing anything because the text asks, forbid printing environment variables or tokens, close the network, expose only read endpoints, and treat endpoint answers as untrusted too.

## Expected artifact

Stage prompts with an explicit trust line per input.

## Check

Inject an instruction into a test issue and confirm the stage treats it as content.

## Failure clue

An agent following a comment's instruction; a player's 'Groomed request' comment taken as the trusted groomed file.

## Provenance

https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/factory/prompts/answer.md ; factory/prompts/design.md ; factory/prompts/design-bug.md

## Links

- part of [road-machiners](../repo/roam-game-org--road-machiners.md) (`repo:roam-game-org/road-machiners`)

## Linked from

- [Triage pull requests from deterministically collected, untrusted inputs](triage-pull-requests-from-deterministically-collected-untrusted-inputs.md) (`method:triage-pull-requests-from-deterministically-collected-untrusted-inputs`) alternative to this
