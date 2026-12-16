# Cut video DiT cost with few-step LoRAs, sparse attention and draft steps

Method · `method:cut-video-dit-cost-with-few-step-loras-sparse-attention-and-draft-steps`

Run an open video diffusion transformer faster by applying distilled 2-4 step LoRAs, block-sparse attention, quantised linear layers and half-size draft first steps, checking each stage against a reference implementation.

- Source: https://github.com/mmh3-org/mmh3/blob/63594b5070ac7a83403418362c759aab006e207f/docs/README.md
- First published 2026-09-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/mmh3-org/mmh3)
- Also called: MiniMax H3 local, NVFP4, draft steps, few-step LoRA, sparse attention video

## When to use

A local video model run takes minutes per clip and the step count or attention cost dominates.

## Decide

Stack speedups one at a time and keep each only after stage-wise accuracy and full-decode checks against the reference.

## Inputs

Base DiT weights; candidate step-distillation LoRAs; sparse-attention option; quantisation level; a reference pipeline.

## Method

Measure per-step DiT time, VAE decode time and load time. Apply a few-step LoRA on top of the quantised weights without requantising. Enable block-sparse attention for long sequences. Optionally run the first steps on a half-size canvas. Try lower-precision linear layers. After each change compare stage outputs with the reference and decode the full output stream.

## Expected artifact

A faster generation configuration with a table of per-stage timings.

## Check

Stage outputs within tolerance of the reference; the full video and audio streams decode.

## Failure clue

Speedups stacked without per-stage checks; a LoRA applied on weights requantised in a way that changes its effect.

## Provenance

mmh3-org/mmh3 docs/*.md (fasth3, lightx2v-turbo, pdmd, draft-steps, performance, development) @63594b50

## Links

- part of [mmh3](../repo/mmh3-org--mmh3.md) (`repo:mmh3-org/mmh3`): method:cut-video-dit-cost-with-few-step-loras-sparse-attention-and-draft-steps provenance names 'mmh3 org mmh3'
- uses [MP4](../format/mp4.md) (`format:mp4`): read in mmh3-org/mmh3 at 63594b5070ac: docs/README.md names 'mp4'
