# Lock character attributes in a structured JSON image prompt

Method · `method:lock-character-attributes-in-a-structured-json-image-prompt`

Write image prompts as JSON with separate meta (camera, lens, aspect, style) and character_lock blocks so the same identity fields repeat verbatim across shots.

- Also called: JSON prompt, character lock, structured image prompt

## When to use

Several stills or keyframes must show the same person or character under changing scenes.

## Decide

Keep identity fields in a fixed character_lock block reused verbatim; vary only scene and action blocks.

## Inputs

Character description (age, features, wardrobe), camera and lens, aspect ratio, scene per shot.

## Method

Fill a JSON template: meta (quality, camera, lens, aspect, style), character_lock (fixed), scene, pose/action, lighting; change only scene fields per shot; keep one reference image when the model accepts it.

## Expected artifact

A set of stills with consistent identity and declared framing.

## Check

Run face or identity similarity across the set and compare aspect and framing with the declared meta block.

## Failure clue

Face drift between shots, age or wardrobe changes, model ignoring nested fields.

## Provenance

post:2018204485517287451

## Links

- uses [Nano Banana Pro](../model/nano-banana-pro.md) (`model:nano-banana-pro`)
- verifies [video.face_match](../op/video.face_match.md) (`op:video.face_match`)
