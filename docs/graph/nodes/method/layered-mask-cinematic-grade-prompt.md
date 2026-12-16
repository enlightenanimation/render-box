# Write image-edit grade prompts as layered masks

Method · `method:layered-mask-cinematic-grade-prompt`

Structure a grading prompt for an image-edit model like a colourist's session: preserve composition and light direction, build shadow and highlight masks per depth layer, then push non-focal areas to a target tone.

- Source: no primary locator meeting the rule for this node type has been verified
- First published: unknown (no locator is recorded for it)
- Also called: ai colour grade prompt, ink teal grade

## When to use

An image-edit model must regrade a photo to a specific cinematic look without changing content.

## Decide

Specify preservation first, then per-layer masks and tone targets, rather than a one-line style name.

## Inputs

Source photo, target palette and exposure, focal subject.

## Method

1. State what to keep (subject, composition, perspective, texture, light direction). 2. Ask for separate masks for foreground, midground, background and focus. 3. Push non-focal midtones toward the target near-black tone with retained shadow texture. 4. Add a soft bottom gradient. 5. Treat sky and walls separately.

## Expected artifact

Regraded photo with unchanged geometry.

## Check

Edge-structure similarity to the source stays high while the luminance histogram shifts to target.

## Failure clue

Objects move or textures repaint: preservation clauses missing.

## Provenance

saved reference

## Links

- uses [image.edit](../op/image.edit.md) (`op:image.edit`): method:layered-mask-cinematic-grade-prompt summary names 'image edit'
