# Order a greybox V2V prompt in fixed sections with falsifiable lines

Method · `method:order-greybox-v2v-prompt-sections-with-falsifiable-lines`

Greybox owns position and time; the prompt owns everything else in a fixed order: up to six hard constraints, reference roles, material quality third, then wardrobe, space, light, identity, performance, shot list, sound, grouped negatives.

- Source: https://github.com/7ohnson/VLM-Generation-Harness/blob/2c64ed4ddcbc6f002e3afd15c7c7492ddd0ae0ca/docs/03-prompt-spec.md
- First published 2026-08-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/7ohnson/VLM-Generation-Harness)
- Also called: falsifiable prompt, greybox prompt spec, white model prompt order

## When to use

Writing a generation prompt for a multi-shot greybox reference plus still references (set plates, costume boards, product shots).

## Decide

Keep section order fixed with material quality right after reference roles; write every line so it could be proved false.

## Inputs

Greybox video, scene file with SHOTS table, set plates, costume board, product pictures, script lines.

## Method

1) Hard constraints, at most six, each falsifiable (shot count, cuts, a prop that may move only once, no text). 2) Reference roles in three layers and who wins on conflict: greybox for position and facing, plates for looks and light. 3) Material quality as "what it is plus what it is not" per material. 4) Disambiguate look-alike objects. 5) Wardrobe to falsifiable detail; generate unboarded characters here. 6) Space and light, noting the greybox light is flat and must be ignored. 7) Identity lock with a fixed head count. 8) Performance arc per time span with banned gestures. 9) Shot list copied from the scene file, hard cut count = shots - 1, "same camera" for sub-beats. 10) Dialogue verbatim at no more than about 5 Chinese characters per second; say who never speaks. 11) Negatives grouped by kind. Keep under about 7,000 characters; split at a greybox cut if longer.

## Expected artifact

A prompt the checker passes and a model can follow shot for shot.

## Check

Run the prompt checker against the scene file; read the generated clip against the shot list.

## Failure clue

Skin turns plastic when the quality section drifts late in a long prompt; long shots grow their own cuts; text in references survives any ban.

## Provenance

7ohnson/VLM-Generation-Harness docs/03-prompt-spec.md, examples/boutique/prompt.txt at 2c64ed4d

## Links

- alternative to [Write a clay-bound V2V prompt per video model](clay-previs-to-photoreal-video-prompt.md) (`method:clay-previs-to-photoreal-video-prompt`): adds reference-image roles, speech budgets and a length limit for scripted, dialogued shots
- part of [VLM-Generation-Harness](../repo/7ohnson--vlm-generation-harness.md) (`repo:7ohnson/vlm-generation-harness`): method:order-greybox-v2v-prompt-sections-with-falsifiable-lines provenance names '7ohnson vlm generation harness'

## Linked from

- [Check a greybox prompt against its scene file](../verifier/check-greybox-prompt-against-the-scene-file.md) (`verifier:check-greybox-prompt-against-the-scene-file`) verifies this
