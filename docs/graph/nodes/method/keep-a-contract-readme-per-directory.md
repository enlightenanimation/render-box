# Keep a contract README per directory: interface, invariants, side effects

Method · `method:keep-a-contract-readme-per-directory`

Every leaf directory gets a README contract (interface, invariants, side effects) and every parent an index; a bootstrap pass writes and verifies them so fresh-context agents can work from contracts.

- Source: https://github.com/google/elephant-goldfish-model/blob/5c230f522a840bbdfdf4efdaa1bdfc5cb4cef803/skills/egm-bootstrap/SKILL.md
- First published 2026-09-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/google/elephant-goldfish-model)
- Also called: directory contracts, egm bootstrap, peanuts and hay, readme contracts

## When to use

A codebase is worked on by agents that start with no memory of it.

## Decide

Put the contract next to the code it describes and check it against the code.

## Inputs

A directory tree; optional alternate filename when human READMEs must be kept.

## Method

Partition the tree; for each leaf read code and write the three-section contract; for each parent write the index; verify contracts against code; report drift.

## Expected artifact

README (or EGM.md) contracts in every directory.

## Check

Drift report finds no contract statement contradicted by code.

## Failure clue

Contracts restating code instead of invariants; overwriting human-written READMEs.

## Provenance

google/elephant-goldfish-model skills/egm-bootstrap/SKILL.md, skills/egm-drift-report/SKILL.md

## Links

- part of [Elephant-Goldfish Model](../repo/google--elephant-goldfish-model.md) (`repo:google/elephant-goldfish-model`): method:keep-a-contract-readme-per-directory provenance names 'google elephant goldfish model'
