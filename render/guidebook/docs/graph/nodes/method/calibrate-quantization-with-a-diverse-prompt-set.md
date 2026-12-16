# Calibrate quantization with a diverse prompt set

Method · `method:calibrate-quantization-with-a-diverse-prompt-set`

Capture quantisation statistics (Hessians) from a generation model by rendering a fixed set of deliberately diverse prompts covering lighting, texture, typography, motion, dynamic range, speech and effects.

- Source: https://github.com/sfumato-ai/tela/blob/cfbea426bfa9b0b19b799687b8ea09814d37d7fd/docs/calibration/image_prompts.txt
- First published 2026-11-29 (day; repository created on GitHub) · [source](https://api.github.com/repos/sfumato-ai/tela)
- Also called: Hessian capture, int8 calibration prompts

## When to use

Quantising an image, video or audio generation model.

## Decide

Cover the content extremes the model must keep, not average scenes.

## Inputs

Base checkpoint, calibration prompt list.

## Method

Render each prompt with capture on; aggregate statistics; quantise; re-render canonical scenes and compare.

## Expected artifact

Quantised checkpoint and calibration data.

## Check

Canonical calibration scenes compared before and after quantisation.

## Failure clue

Text or highlights degrade because calibration lacked them.

## Provenance

sfumato-ai/tela docs/calibration/image_prompts.txt, video_audio_prompts.txt

## Links

- part of [tela](../repo/sfumato-ai--tela.md) (`repo:sfumato-ai/tela`): method:calibrate-quantization-with-a-diverse-prompt-set provenance names 'sfumato ai tela'
