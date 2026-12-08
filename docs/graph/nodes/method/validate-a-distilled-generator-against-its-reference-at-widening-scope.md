# Validate a distilled or ported generator against its reference at widening scope

Method · `method:validate-a-distilled-generator-against-its-reference-at-widening-scope`

Freeze a manifest, then compare reference and port step by step from encoded inputs through denoiser outputs to decoded media using the same noise tensors and time grids, before judging seeded side-by-side media.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/fastgen-validate/SKILL.md
- Licence: Apache-2.0
- Also called: distillation validation, numerical parity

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

- alternative to [Match reference preprocessing before comparing model quality](match-reference-preprocessing-before-comparing-model-quality.md) (`method:match-reference-preprocessing-before-comparing-model-quality`): both control inputs before judging a model
- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`)
