# Draw motion diagrams on the start image

Method · `method:draw-motion-diagrams-on-the-start-image`

Annotate the image-to-video start frame with arrows and short labels for subject and camera motion so the video model follows them.

- Source: no primary locator meeting the rule for this node type has been verified
- First published: unknown (no locator is recorded for it)
- Also called: annotated first frame, diagram to video, motion arrows

## When to use

Image-to-video motion is hard to describe in words, or the model ignores direction and order.

## Decide

Draw the motion on the frame instead of (or besides) describing it.

## Inputs

Start image, intended subject paths, camera move, order of beats.

## Method

Overlay arrows for each subject path and camera move, number them by order, add one-word labels; prompt the model to follow the diagram and remove the drawing.

## Expected artifact

A clip whose motion follows the drawn paths with the drawing gone.

## Check

Track the subject (op:video.pose_track or measure.trajectory) and compare its path with the arrow; inspect early frames for leftover marks.

## Failure clue

Arrows or text remain visible in the first frames, or motion ignores numbered order.

## Provenance

saved reference; saved reference

## Links

- uses [Veo 3](../model/veo-3.md) (`model:veo-3`): model:veo-3 summary names 'motion arrows'
- uses [measure.trajectory](../op/measure.trajectory.md) (`op:measure.trajectory`): method:draw-motion-diagrams-on-the-start-image check names measure.trajectory
- uses [video.pose_track](../op/video.pose_track.md) (`op:video.pose_track`): method:draw-motion-diagrams-on-the-start-image check names video.pose_track
