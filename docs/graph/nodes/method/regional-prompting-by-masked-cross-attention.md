# Regional prompting by masked cross-attention

Method · `method:regional-prompting-by-masked-cross-attention`

Give separate prompts to image regions by encoding each prompt, concatenating them, and masking attention so each region reads only its own tokens.

- Source: https://github.com/invoke-ai/invokeai/blob/254193564d7f51809c57b3a46e512a1a39f08d07/Stable_Diffusion_v1_Model_Card.md
- First published 2022-08-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/invoke-ai/InvokeAI)
- Also called: attention mask, region conditioning, regional prompt

## When to use

Different parts of one image need different content descriptions.

## Decide

Mask cross-attention (or the image-text block of a joint sequence) per region; alternate masked and full attention across blocks to keep global coherence.

## Inputs

Region masks at latent resolution; one prompt per region plus a global prompt.

## Method

Encode each regional prompt, concatenate contexts, build a boolean mask from image tokens to their region's context tokens, patch the transformer's attention to apply it on chosen blocks.

## Expected artifact

One image whose regions follow their own prompts without seams.

## Check

Run a region-wise classifier or caption on crops and compare with each regional prompt.

## Failure clue

Hard seams when every block is masked; prompts bleeding across regions when masks are too soft.

## Provenance

invoke-ai/invokeai backend/anima/regional_prompting.py and flux, flux2, krea2, z_image extensions

## Links

- part of [invokeai](../repo/invoke-ai--invokeai.md) (`repo:invoke-ai/invokeai`): method:regional-prompting-by-masked-cross-attention provenance names 'invoke ai invokeai'
