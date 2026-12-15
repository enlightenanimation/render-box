# Validate a distilled or ported generator against its reference at widening scope

Method · `method:validate-a-distilled-generator-against-its-reference-at-widening-scope`

Freeze a manifest, then compare reference and port step by step from encoded inputs through denoiser outputs to decoded media using the same noise tensors and time grids, before judging seeded side-by-side media.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/fastgen-validate/SKILL.md
- Licence: Apache-2.0
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: distillation validation, numerical parity
- 'numerical parity' also names, in rank order: `method:no-claim-without-measured-parity-for-a-physics-port`

## When to use

Porting or distilling an image/video diffusion model, or adding a network adapter.

## Decide

Fix tolerances and quality criteria before looking; match actual noise and time grids, not seeds.

## Inputs

source and checkpoint revisions, held-out inputs, noise tensors, dtype, schedule, guidance

## Method

Write the manifest; compare normalised inputs, conditioning and latents; same noisy state through the denoiser; converted predictions and sampler steps; decoded outputs; then seeded media side by side and trainability checks.

## Expected artifact

parity report and side-by-side media

## Check

Each stage within tolerance before the next is compared.

## Failure clue

Equal seeds but different random consumption; shared preprocessed inputs hiding a bug.

## Provenance

https://github.com/NVIDIA/skills@27b6f9cdf524 skills/fastgen-validate/SKILL.md

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:validate-a-distilled-generator-against-its-reference-at-widening-scope provenance names 'nvidia skills'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
