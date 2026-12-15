# Verify a CLI change in a throwaway home with proof

Method · `method:verify-a-cli-change-in-a-throwaway-home-with-proof`

Prove a command-line change by building once and driving the real binary through a wrapper that isolates HOME, blocks production, and records output, exit codes, state and file hashes.

- Source: https://github.com/agentnativeinc/v2/blob/3db4d922e32390bdc11baaa7ea6baadeb3dd0de0/.claude/skills/verify-v2/SKILL.md
- First published 2026-11-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/agentnativeinc/v2)
- Also called: CLI verification, agent verification skill, sandboxed home

## When to use

An agent must show a CLI change works or reproduce a bug before a pull request.

## Decide

Never use the real HOME or production backend; report network steps as unverified when no test backend is given.

## Inputs

Built binary, a new scratch folder, feature scripts.

## Method

Create a marked scratch folder, run each command through the wrapper, capture transcript, repository state and hashes; run the e2e suite and the release-binary compatibility check.

## Expected artifact

A transcript and hash record as evidence.

## Check

Wrapper refuses production commands; outputs match expectations.

## Failure clue

Tests that touch the user's real login; cleaning folders the script did not create.

## Provenance

agentnativeinc/v2 .claude/skills/verify-v2/SKILL.md

## Links

- part of [v2](../repo/agentnativeinc--v2.md) (`repo:agentnativeinc/v2`): method:verify-a-cli-change-in-a-throwaway-home-with-proof provenance names 'agentnativeinc v2'
