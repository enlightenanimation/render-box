# Choose between clone, previs-plus-V2V and pure 3D render

Method · `method:choose-3d-film-route-clone-vs-previs-v2v-vs-pure-render`

Three routes to AI 3D film differ in control: a video model cloning a source looks best but cannot change camera or story; Blender previs restyled by V2V holds camera but drifts on fast moves; full 3D render holds everything.

- Source: no primary locator meeting the rule for this node type has been verified
- First published: unknown (no locator is recorded for it)
- Also called: ai 3d film tiers, v2v restyle previs

## When to use

Planning a 3D-looking shot with generated video involved.

## Decide

Pick pure render when new camera moves or story must be exact; previs plus V2V when look matters more and moves are slow; never rely on clone for new content.

## Inputs

Shot needs: camera move speed, story novelty, look target.

## Method

1. Block the shot in grey clay with locked camera. 2. If moves are fast or novel, render fully in 3D. 3. Else pass clay frames to a V2V model for texture and light. 4. Compare framing to previs.

## Expected artifact

Shot whose camera path matches previs.

## Check

Overlay previs and final: camera path and key silhouettes align; flag frames that deviate.

## Failure clue

Restyled shot drifts during fast pans: move that shot to pure render.

## Provenance

saved reference
