# Apple app performance profiling by decision tree

Method · `method:performance-profiling`

Pick the profiling workflow by symptom (hangs and CPU, memory, launch, energy, thermal) before changing code, then fix and confirm with real Instruments or MetricKit measurements and signposts.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/performance-profiling/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: Instruments, MetricKit, app hangs, os_signpost

## When to use

iOS or macOS app hangs, leaks, slow launch, battery drain or thermal issues.

## Decide

Choose the reference workflow from the symptom tree first.

## Inputs

App build, symptom, device.

## Method

Classify the symptom; run the matching Instruments template; add signposts around suspect work; apply a targeted fix; measure again with the same template.

## Expected artifact

Before and after traces with the fix.

## Check

Same measurement shows improvement on the same device.

## Failure clue

Fixes without a matching measurement, profiling debug builds only.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/performance-profiling/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:performance-profiling provenance names 'mengto skills'
