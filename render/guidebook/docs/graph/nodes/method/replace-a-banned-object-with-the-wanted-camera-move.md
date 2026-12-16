# Replace a banned object with the wanted camera move

Method · `method:replace-a-banned-object-with-the-wanted-camera-move`

When a generation prompt names an object only to exclude it, rewrite the line as the motion or framing you want, because naming the object makes it appear.

- Source: no primary locator meeting the rule for this node type has been verified
- First published: unknown (no locator is recorded for it)
- Also called: negative prompt backfire, say what you want

## When to use

A generated clip keeps showing a prop that the prompt mentions (e.g. 'rotating tray', 'no turntable').

## Decide

Remove the object's name entirely and describe the camera or subject motion that the object was meant to produce.

## Inputs

Current prompt, the unwanted element, the intended effect.

## Method

Delete every mention of the object; substitute an explicit camera move (e.g. bullet-time 720-degree orbit) and fixed gaze or pose wording; use a pure green background where hair edges must matte.

## Expected artifact

A revised prompt and a clip without the prop.

## Check

Frames sampled with op:video.frames show no such object; matte edge clean on op:image.remove_background.

## Failure clue

The prop returns whenever its word is present in any clause, including negations.

## Provenance

saved reference (SOP article)

## Links

- uses [image.remove_background](../op/image.remove_background.md) (`op:image.remove_background`): method:replace-a-banned-object-with-the-wanted-camera-move check names image.remove_background
- uses [video.frames](../op/video.frames.md) (`op:video.frames`): method:replace-a-banned-object-with-the-wanted-camera-move check names video.frames
