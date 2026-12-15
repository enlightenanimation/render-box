# Capture performers in 4DGS and drive previs with a tracked real camera

Method · `method:capture-performers-in-4dgs-and-drive-previs-with-a-tracked-real-camera`

Put a 4D-Gaussian-splat capture of a real actor in Blender and move the camera from a phone so subtle acting and real shake carry into the generated shot.

- Source: no primary locator meeting the rule for this node type has been verified
- First published: unknown (no locator is recorded for it)
- Also called: 4DGS previs, volumetric performer previs

## When to use

A generated shot needs small human acting (touching a cheek, gripping a wrist, drifting gaze) that geometry rigs render poorly.

## Decide

Capture the acting volumetrically and let previs carry timing and camera; let the video model only restyle.

## Inputs

4DGS capture of the performer; Blender scene; phone camera tracker; video model with video reference input.

## Method

Load the splat sequence into Blender, stream handheld camera motion from the phone, keyframe focus pulls and high angles, render the previs clip, feed it as the motion reference to the video model.

## Expected artifact

A generated clip keeping the performer's timing, pauses and the real camera shake.

## Check

Compare pose and camera tracks of the output against the previs (pose tracking, camera solve); timing offsets should stay within a frame or two.

## Failure clue

Video model smooths away micro-acting or invents camera moves not in the previs.

## Provenance

saved reference

## Links

- uses [Gaussian splat PLY](../format/gaussian-ply.md) (`format:gaussian-ply`): method:capture-performers-in-4dgs-and-drive-previs-with-a-tracked-real-camera inputs names '4dgs'
