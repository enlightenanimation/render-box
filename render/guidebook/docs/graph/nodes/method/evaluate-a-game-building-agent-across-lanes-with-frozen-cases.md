# Evaluate a game-building agent across lanes with frozen cases

Method · `method:evaluate-a-game-building-agent-across-lanes-with-frozen-cases`

Offline eval: each frozen public case (versioned by hash) runs on lanes (agent with and without the product plugin, raw CLIs), a prober plays the result and captures frames, graders score pairwise and by checklist.

- Source: https://github.com/genex-games/genex-desktop/blob/f33e5bc13337ac0c086447a86b00eec00d6d9e66/evals/cases.md
- First published 2026-10-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/genex-games/genex-desktop)
- Also called: agent eval lanes, game agent benchmark, holdout cases
- 'game agent benchmark' also names, in rank order: `paper:arxiv:2506.03610`

## When to use

You need to know whether an agent harness change makes better games than raw CLIs or the previous version.

## Decide

Keep holdout cases private and fail if case words leak into what the agent or graders read; report unknown model prices as unavailable, never guessed.

## Inputs

Lane registry, frozen cases, eval homes signed in by the operator, prices table.

## Method

Register lanes with a pinned argv digest; run each case per lane in an isolated workspace; probe the built game (boot, canvas capture, input); grade with side-swapped pairwise and checklist prompts; compare against promoted baselines; export guard-checked ledgers per release.

## Expected artifact

Ledger rows per run, pairwise verdicts, evidence folders, baseline JSON per case and lane.

## Check

Isolation check passes; lanes drift-checked by digest; pairwise verdicts agree after side swap.

## Failure clue

Case text leaking into prompts; comparing lanes with different flags.

## Provenance

genex-games/genex-desktop evals/README.md, scripts/evals/*

## Links

- part of [Genex Desktop](../repo/genex-games--genex-desktop.md) (`repo:genex-games/genex-desktop`): method:evaluate-a-game-building-agent-across-lanes-with-frozen-cases provenance names 'genex games genex desktop'

## Linked from

- [Side-swapped pairwise judge of recorded play sessions](../verifier/side-swapped-pairwise-judge-of-recorded-play-sessions.md) (`verifier:side-swapped-pairwise-judge-of-recorded-play-sessions`) verifies this
