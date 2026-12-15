# Compare throwaway fixture-driven prototype variants side by side

Method · `method:compare-throwaway-fixture-driven-prototype-variants-side-by-side`

Answer a feasibility or design question with small disposable prototypes fed by fixtures, run several variants next to each other, and report a verdict instead of shipping code.

- Source: https://github.com/openclaw/openclaw/blob/a3c522651af3e6a1e92916c157bca27931b73d08/.agents/skills/prototype-openclaw-tui/SKILL.md
- First published 2025-11-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/openclaw/openclaw)
- Also called: prototype, spike, variant comparison
- 'prototype' also names, in rank order: `method:one-shot-browser-game-from-a-brief`
- 'spike' also names, in rank order: `method:prove-absence-on-an-external-ui-with-a-positive-dom-and-network-inventory`

## When to use

A design or technical choice is uncertain and building it into the product would be costly.

## Decide

Prototype outside the app on fixture data; compare at least two variants; end with a verdict.

## Inputs

Question, fixture data, two or more candidate approaches.

## Method

Write each variant as a minimal standalone program over the same fixtures; run them side by side (for terminal UIs in tmux panes); capture output; compare against the question's criteria; write the verdict and delete or archive the prototypes.

## Expected artifact

Short verdict with captures of each variant.

## Check

Each variant runs on identical fixtures; verdict names the criterion that decided it.

## Failure clue

Prototype touches live state; comparison on different data; prototype silently becomes product code.

## Provenance

repo:openclaw/openclaw skills/spike/SKILL.md, .agents/skills/prototype-openclaw-tui/SKILL.md

## Links

- part of [OpenClaw](../repo/openclaw--openclaw.md) (`repo:openclaw/openclaw`): method:compare-throwaway-fixture-driven-prototype-variants-side-by-side provenance names 'openclaw openclaw'
