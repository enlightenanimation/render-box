# Pack a character into one reference file and decode it per model

Method · `method:pack-a-character-into-one-reference-file-for-image-and-video`

Encode face, outfit and body images plus a description into one character file, then load it in image (FLUX.2 Klein reference latents) or video (MiniMax H3 reference-to-video) graphs that decode the matching prompt style.

- Source: https://github.com/omnichar/comfyui-omnichar/blob/b4e66ebbfd3392ac7ea39e834fdc7302054cb7b1/README.md
- First published 2026-10-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/omnichar/ComfyUI-Omnichar)
- Also called: character file comfyui, consistent character reference, h3 reference to video workflow

## When to use

The same character must stay consistent across image and video generations in ComfyUI.

## Decide

One saved character file per identity; ordinal style for FLUX.2 Klein, token style for H3; for H3 snap the frame count to the model's accepted length.

## Inputs

Face, outfit and body photos; short description; ComfyUI with the node pack.

## Method

1) Encode the images and description into a .char file. 2) For images: load the char, add one reference latent per image, decode the ordinal prompt prefix, sample. 3) For video: split the char references, decode the token prefix, compute frames as round(seconds x 24) raised to the next 17k+5 value, run reference-to-video at the chosen resolution.

## Expected artifact

A .char file and image or video outputs of that character.

## Check

Faces and outfits match the references across outputs.

## Failure clue

Frame counts the model rejects; references swapped between roles.

## Provenance

https://github.com/omnichar/comfyui-omnichar (workflows/*.json)

## Links

- part of [ComfyUI Omnichar](../repo/omnichar--comfyui-omnichar.md) (`repo:omnichar/comfyui-omnichar`): method:pack-a-character-into-one-reference-file-for-image-and-video summary names 'character file'
- requires [ComfyUI](../tool/comfyui.md) (`tool:comfyui`): method:pack-a-character-into-one-reference-file-for-image-and-video inputs names 'comfyui'
- uses [FLUX.2](../model/flux-2.md) (`model:flux-2`): method:pack-a-character-into-one-reference-file-for-image-and-video summary names 'flux 2'
- uses [MiniMax H3](../model/minimax-h3.md) (`model:minimax-h3`): method:pack-a-character-into-one-reference-file-for-image-and-video summary names 'minimax h3'
