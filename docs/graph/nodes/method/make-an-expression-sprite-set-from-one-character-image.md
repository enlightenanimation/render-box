# Make an expression sprite set from one character image

Method · `method:make-an-expression-sprite-set-from-one-character-image`

Generate a fixed list of emotion sprites (28 classifier labels) for one character by driving a Stable Diffusion WebUI through an app that checks capabilities first, runs the job asynchronously and lets single expressions be regenerated.

- Source: https://github.com/deepratna-awale/emotica/blob/HEAD/skills/emotica/SKILL.md
- Also called: character emotions set, expression sprites, sillytavern expressions, visual novel sprites

## When to use

A character needs a consistent set of expression images (chat avatars, VN sprites) and optionally poses, loops or a Live2D kit.

## Decide

Pick the prompt style by checkpoint family (tag style for anime SD1.5, natural language for newer models); never assume the GPU WebUI is local.

## Inputs

One character image, the WebUI address, checkpoint and prompt style.

## Method

Check app health and which WebUI is connected; run the capability check and follow its listed fixes until the feature reports ready. Choose checkpoint and prompt style. Start generation without waiting, poll the job, review results, regenerate bad expressions with a new seed, then save the set.

## Expected artifact

28 named expression images (plus optional extras) for one character.

## Check

Every label has an image; identity is consistent across the set; rejected ones were regenerated.

## Failure clue

Job started before the capability check passed, or wrong prompt style produces off-model faces.

## Provenance

deepratna-awale/emotica skills/emotica/SKILL.md; docs/prompt-styles.md

## Links

- part of [Emotica](../repo/deepratna-awale--emotica.md) (`repo:deepratna-awale/emotica`)
- uses [ComfyUI](../tool/comfyui.md) (`tool:comfyui`)
