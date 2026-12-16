# Rewrite short video prompts general to specific with standard camera terms

Method · `method:rewrite-short-video-prompts-general-to-specific-with-standard-camera-terms`

Expand a terse video prompt into an objective description ordered subject and scene first, then details, with camera moves mapped to a fixed vocabulary and none invented.

- Source: https://github.com/tencent-hunyuan/hy-worldplay/blob/033ec318b275c5db8130459a964a1d6206f0bcab/hyvideo/utils/rewrite/t2v_prompt.py
- First published 2025-12-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/Tencent-Hunyuan/HY-WorldPlay)
- Also called: hunyuan video rewriter, prompt expansion video

## When to use

A user gives a one-line idea for a text- or image-to-video model trained on dense captions.

## Decide

Rewrite into the caption style the model was trained on; standardize only camera moves the user named.

## Inputs

User sentence, optional start image, video type (realistic or animated).

## Method

Open with subject and setting, then appearance, action in time order, lighting and style; use objective professional wording; map any stated camera move to the standard set (push in, pull back, pan, follow, orbit, static, handheld); never add a move the user did not ask for; output only the prompt within a word budget.

## Expected artifact

A single dense prompt in the model language.

## Check

Diff camera terms in output against the input; any new move is a failure. Check order runs general to specific.

## Failure clue

Clips with unrequested camera motion or contradictory physics from subjective wording.

## Provenance

repo:tencent-hunyuan/hy-worldplay hyvideo/utils/rewrite/t2v_prompt.py; i2v_prompt.py

## Links

- alternative to [MiniMax-H3 Prompt Rewriter](../model/lightx2v--minimax-h3-prompt-rewriter-qwen3.8-27b-ref2va.md) (`model:lightx2v/minimax-h3-prompt-rewriter-qwen3.8-27b-ref2va`): A system prompt for any LLM instead of a fine-tuned rewriter model
- part of [HY-WorldPlay](../repo/tencent-hunyuan--hy-worldplay.md) (`repo:tencent-hunyuan/hy-worldplay`): method:rewrite-short-video-prompts-general-to-specific-with-standard-camera-terms provenance names 'tencent hunyuan hy worldplay'

## Linked from

- [Direct shots with explicit camera instructions, not adjectives](direct-shots-with-explicit-camera-instructions-not-adjectives.md) (`method:direct-shots-with-explicit-camera-instructions-not-adjectives`) alternative to this
