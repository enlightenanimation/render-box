# Chain image references to keep generated characters and props on model

Method · `method:chain-image-references-for-consistent-generated-characters-and-props`

Generate a character sheet with no reference, then the hero prop with the character as reference, then every panel with both; key the prop in a flat pure colour and backgrounds in chroma green.

- Also called: character consistency, chroma key panels, reference chain, style suffix

## When to use

A film or comic draws its characters with an image generator but must keep faces, outfits and props identical across many shots.

## Decide

Order generation by dependency and pass references explicitly; make compositing and recolouring code-friendly through flat key colours.

## Inputs

Character description, prop description, per-shot pose and framing lines, a shared style suffix.

## Method

Draw the character reference first with no reference; draw the prop referencing the character; draw every other image with --ref to the character and, where visible, the prop; repeat the full identity description in each prompt; fill the hero prop with a single flat colour (e.g. pure red) and isolated figures on flat #00FF00; forbid letters on signs; append one shared style suffix file to every prompt; record order and refs in a script.

## Expected artifact

Named image set with a generation script and per-image prompt files.

## Check

Look at every panel next to the character reference: face, hair, outfit, prop shape match; key colour is flat and maskable.

## Failure clue

Faces drift between panels; prop changes shape; green spill on edges; generated text on signs.

## Provenance

lemo-opuscar styles/manga-panels/demo/prompts and tools/gen_all.sh; styles/text-flash-cuts/demo/prompts/prompts.json

## Links

- part of [lemo-opuscar](../repo/lemomo-ai--lemo-opuscar.md) (`repo:lemomo-ai/lemo-opuscar`)
- uses [image.cutout](../op/image.cutout.md) (`op:image.cutout`)

## Linked from

- [Hold one look across generations by climbing the consistency ladder](climb-the-consistency-ladder-from-prompt-baseline-to-trained-model.md) (`method:climb-the-consistency-ladder-from-prompt-baseline-to-trained-model`) uses this
- [Storyboard shot boundaries so each shot ends in the next one's start pose](pin-each-shot-to-end-in-the-next-shots-start-pose.md) (`method:pin-each-shot-to-end-in-the-next-shots-start-pose`) uses this
- [Produce a multi-clip generated film with a locked cast and gated clips](produce-a-multi-clip-generated-film-with-locked-cast-and-gated-clips.md) (`method:produce-a-multi-clip-generated-film-with-locked-cast-and-gated-clips`) uses this
- [Swap a prop across generated panels with two-reference edits](swap-a-prop-across-generated-panels-with-two-reference-edits.md) (`method:swap-a-prop-across-generated-panels-with-two-reference-edits`) uses this
