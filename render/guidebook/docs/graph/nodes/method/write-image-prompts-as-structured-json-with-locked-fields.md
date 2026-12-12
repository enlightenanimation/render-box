# Write image prompts as structured JSON with locked fields

Method · `method:write-image-prompts-as-structured-json-with-locked-fields`

Give an image model a JSON prompt whose keys name camera, lens, exposure, composition and which properties must be preserved, instead of free prose.

- Source: known only from saved posts, which the public graph never names; no public page was found
- Status: proposed
- Also called: JSON prompting, camera metadata prompt, shape lock retexture

## When to use

An image model ignores parts of a long prose prompt, or a retexture keeps changing the shape.

## Decide

Use explicit keys for each controllable property and a lock flag for what must not change.

## Inputs

Target style; camera and lens values; source image for edits.

## Method

Write a JSON object with meta (aspect, style), camera (body, lens, aperture, shutter, ISO, composition), subject and, for edits, preserve flags such as silhouette lock; send as the prompt.

## Expected artifact

Image plus the JSON that produced it.

## Check

Silhouette mask of an edited image matches the source; framing matches the stated composition.

## Failure clue

Shape drift in a retexture means the lock was not expressed or the model ignores it.

## Provenance

post:1949499872861700544; post:1944780395373064469
