# Capture engine stills offscreen and verify the PNG before closing

Method · `method:capture-engine-stills-offscreen-and-verify-the-png`

A one-shot capture command launches the game build offscreen, waits for a verified PNG, and closes the process it started; no visible window, no manual shutdown.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/ue-run/SKILL.md
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: Unreal headless capture, offscreen screenshot, ue-run

## When to use

Unattended stills or recordings of an engine level, often on a shared machine.

## Decide

Default to offscreen game mode; keep the process only if the caller explicitly asks.

## Inputs

Built project or binary, level, camera, resolution.

## Method

Preflight the binary, launch offscreen at the baseline resolution, wait until the PNG exists and decodes, then terminate only the process this run started. Compare against the baseline with SSIM at identical dimensions.

## Expected artifact

A decoded PNG at the requested resolution and an SSIM score when a baseline exists.

## Check

PNG decodes at the expected size; no leftover engine process; SSIM computed only for same-size pairs.

## Failure clue

A visible window left running; SSIM reported for mismatched resolutions.

## Provenance

NVIDIA/skills skills/ue-run evals and scripts/tests @27b6f9c

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:capture-engine-stills-offscreen-and-verify-the-png provenance names 'nvidia skills'
- uses [Unreal Engine](../tool/unreal-engine.md) (`tool:unreal-engine`): read in nvidia/skills at 27b6f9cdf524: skills/ue-profile-gpu/evals/evals.json names 'unreal'
- uses [SSIM against a same-size baseline screenshot](../verifier/ssim-matched-resolution-screenshot.md) (`verifier:ssim-matched-resolution-screenshot`): verifier:ssim-matched-resolution-screenshot locator names 'ue run'
