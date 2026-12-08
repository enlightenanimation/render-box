# Condition anime image-to-video prompts with appended aesthetic and motion scores

Method · `method:condition-anime-i2v-prompts-with-appended-aesthetic-and-motion-scores`

End the caption with the aesthetic and motion score values the model saw during training (plus a style tag such as 2D anime render) so inference asks for a chosen quality and amount of motion.

- Also called: AniSora, aesthetic score, anime video generation, motion score

## When to use

Running a video model trained with score-annotated captions, where plain prompts give too little or too much motion.

## Decide

Append the same score format as training data; raise the motion score for action, lower it for subtle animation.

## Inputs

Image, caption, chosen aesthetic and motion scores.

## Method

Write a descriptive caption of subject, action and environment, add the style tag, then append aesthetic score and motion score values in the training format, and pair it with the first frame. Sweep the motion score on one shot to find the useful range before a batch.

## Expected artifact

Prompt lines with score suffixes and the generated clips.

## Check

Measured motion (optical flow magnitude) rises with the motion score; aesthetics hold.

## Failure clue

Scores outside the trained range produce artefacts; omitted suffix gives near-static clips.

## Provenance

bilibili/index-anisora anisoraV1_infer/prompt_demo.txt; anisoraV2_npu/fastvideo/bili_space/prompt.txt

## Links

- part of [Index-AniSora](../repo/bilibili--index-anisora.md) (`repo:bilibili/index-anisora`)
