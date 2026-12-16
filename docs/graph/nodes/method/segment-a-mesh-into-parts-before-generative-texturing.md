# Segment a mesh into parts before generative texturing

Method · `method:segment-a-mesh-into-parts-before-generative-texturing`

Split a mesh into semantic parts and texture each part separately so generated textures do not bleed across part borders.

- Source: no primary locator meeting the rule for this node type has been verified
- First published: unknown (no locator is recorded for it)
- Also called: mesh segmentation texture, part-wise texturing

## When to use

Generated textures on a whole mesh smear across seams, mix materials or misplace details.

## Decide

Texture per segment with its own prompt or reference rather than one pass over the whole mesh.

## Inputs

Mesh; a part segmentation (by connectivity, material slots or a part model); per-part prompts.

## Method

Segment the mesh, unwrap each part, run the texture model per part, reassemble, then blend at seams.

## Expected artifact

A textured mesh with clean material borders matching part boundaries.

## Check

Render material-ID and texture passes; texture colour changes should coincide with segment borders.

## Failure clue

Texture details crossing part borders; one part's material on another.

## Provenance

saved reference (claim only, no repo)
