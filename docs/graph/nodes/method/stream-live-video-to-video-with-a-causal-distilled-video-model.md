# Stream live video-to-video with a causal distilled video model

Method · `method:stream-live-video-to-video-with-a-causal-distilled-video-model`

Restyle a live or recorded video stream by running a causal, few-step distilled video diffusion model over incoming frame chunks with a text prompt, choosing model size and step count for the latency budget.

- Source: https://github.com/chenfengxu714/StreamDiffusionV2/blob/6961a5cf2045d1dda05a04ef229698bdc04e873a/README.md
- First published 2025-07-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/chenfengxu714/StreamDiffusionV2)
- Also called: causal dmd, real-time v2v, streamdiffusion v2

## When to use

A live video feed must be restyled with low latency.

## Decide

Small model and fewer steps for real time; larger model when quality beats latency.

## Inputs

Video stream, prompt, config.

## Method

Load the causal distilled checkpoint; set chunk size, denoising steps and noise strength in the config; feed frame chunks; decode and stream out.

## Expected artifact

Restyled video stream.

## Check

Throughput meets the frame rate; motion follows the source.

## Failure clue

Too few steps or high noise breaks temporal consistency.

## Provenance

https://github.com/chenfengxu714/StreamDiffusionV2/blob/6961a5cf2045d1dda05a04ef229698bdc04e873a/configs/wan_causal_dmd_v2v.yaml; https://github.com/chenfengxu714/StreamDiffusionV2/blob/6961a5cf2045d1dda05a04ef229698bdc04e873a/README.md

## Links

- part of [StreamDiffusionV2](../repo/chenfengxu714--streamdiffusionv2.md) (`repo:chenfengxu714/streamdiffusionv2`): method:stream-live-video-to-video-with-a-causal-distilled-video-model provenance names 'chenfengxu714 streamdiffusionv2'
