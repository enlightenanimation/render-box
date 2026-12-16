# Store a clip as diffusion noise-codebook indices (DDCM)

Method · `method:compress-video-as-diffusion-noise-indices`

Use a frozen text-to-video model as decoder: at each denoising step pick the codebook noise closest to the target, store only the indices and the caption, and regenerate the clip at playback.

- Source: https://wenhaochai.com/blogs/ddcm-video.html
- First published 2026-12-03 (day; publication date the page declares) · [source](https://wenhaochai.com/blogs/ddcm-video.html)
- Also called: denoising diffusion codebook models, generative video compression, turbo-ddcm

## When to use

A clip must be stored or sent at extreme compression and a shared generative model is available at both ends.

## Decide

Encode as noise indices against a fixed, seeded codebook rather than as pixels; keep the caption as side conditioning.

## Inputs

Source clip, its caption, a frozen video diffusion model, a seeded noise codebook per step.

## Method

Run the reverse diffusion with the caption; at each of most steps choose the codebook entry that moves the latent toward the source and record its index; decoding replays the same steps from the indices.

## Expected artifact

A few-kilobyte index file that regenerates an approximation of the clip.

## Check

Decode and compare with the source by PSNR, LPIPS or VMAF against an H.264 encode at equal or larger size.

## Failure clue

Different model build, seed or scheduler at the decoder produces a different clip; fine text and fast motion degrade first.

## Provenance

https://wenhaochai.com/blogs/ddcm-video.html; saved reference

## Links

- uses [MiniMax H3](../model/minimax-h3.md) (`model:minimax-h3`): read in fuyi25/minimax-h3-tiny at 408d92a0e861: README.md names 'minimax h3'

## Linked from

- [Vision Generators Are Super Compressors (blog)](../project/vision-generators-are-super-compressors.md) (`project:vision-generators-are-super-compressors`) implements this
