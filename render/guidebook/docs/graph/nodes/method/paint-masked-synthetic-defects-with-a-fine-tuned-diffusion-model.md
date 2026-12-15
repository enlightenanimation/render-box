# Paint masked synthetic defects into clean images with a fine-tuned diffusion model

Method · `method:paint-masked-synthetic-defects-with-a-fine-tuned-diffusion-model`

Place defect masks on clean images, fine-tune an image model to paint a defect inside a mask, generate, evaluate and refine quality, then pseudo-label the results for a detector.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/cdf-anomalygen/SKILL.md
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: AnomalyGen, anomaly generation, defect inpainting, synthetic defect images

## When to use

A detector needs more defect examples than exist, and clean images of the part are plentiful.

## Decide

Pick the mask backend first and resolve every model it needs (generator and judge) before stage 1, not mid-run.

## Inputs

Clean images per texture, defect masks or a defect spec, GPU, model registry entries.

## Method

Preflight the environment and checkpoints and read which group failed. Resolve the mask-placement VLM and judge from one registry file; if missing, ask the user before starting. Then run: mask placement, fine-tune, generate, evaluate, quality refinement, pseudo-labelling, each from the repo root with the chosen mode.

## Expected artifact

Synthetic defect images with masks and pseudo labels in the dataset layout.

## Check

Evaluation stage scores; defects stay inside masks; pseudo labels align with masks.

## Failure clue

Run stops at mask placement because no model resolves; defects bleed outside the mask.

## Provenance

NVIDIA/skills skills/cdf-anomalygen/SKILL.md @27b6f9c

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:paint-masked-synthetic-defects-with-a-fine-tuned-diffusion-model provenance names 'nvidia skills'
