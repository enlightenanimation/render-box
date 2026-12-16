# Key a painterly post-pass to the sun height

Method · `method:sun-driven-painterly-post-pass`

Render a code-built 3D world normally, then run one brush-stroke post-pass whose style parameters follow the sun's elevation, so daylight reads as gouache and dusk as oil paint.

- Source: no primary locator meeting the rule for this node type has been verified
- First published: unknown (no locator is recorded for it)
- Also called: brushstroke post process, gouache to oil, painterly shader

## When to use

A procedural three.js or GLSL scene should look painted and the look must change with time of day.

## Decide

Keep geometry and lighting physical; put the paint look in a single screen-space pass driven by a lighting variable rather than separate looks per shot.

## Inputs

Lit frame buffer, depth/normals, sun elevation per frame, stroke parameters (size, direction noise, palette flattening).

## Method

1. Build terrain, path and sea procedurally. 2. Instance vegetation. 3. Apply a stroke-based post-pass (structure-aligned blur plus palette quantisation). 4. Interpolate stroke size, edge darkening and saturation from sun height. 5. Render the walk as one camera path.

## Expected artifact

A frame sequence whose brush character shifts continuously as the sun sets.

## Check

Sample frames at noon, golden hour and dusk: stroke size and saturation should differ measurably while silhouettes stay stable frame to frame.

## Failure clue

Strokes swim or flicker between frames: the stroke field is not anchored to scene structure or seed.

## Provenance

saved reference (Opus + three.js painted world)

## Links

- uses [three](../tool/three.md) (`tool:three`): method:sun-driven-painterly-post-pass trigger names 'three'
