# Hold out a view when fitting a sculpt to one image

Method · `method:hold-out-a-view-when-fitting-a-sculpt-to-one-image`

When an agent fits a 3D sculpt to one picture plus generated views, register each generated view's camera, reject inconsistent ones, check several image cues, and score a held-out view that never shapes the surface.

- Source: https://github.com/gokayfem/image-to-sculpt/blob/0fc2e072d9dd7023e0827630adf498ff605cfc16/README.md
- First published 2026-11-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/gokayfem/image-to-sculpt)

## When to use

Building a 3D model from a single reference image with generated extra views.

## Decide

Trust only views whose searched camera agrees with the reference; keep one view out of fitting.

## Inputs

Reference image (padded, not cropped), depth and focal estimate (e.g. MoGe), normals (e.g. Marigold), generated views.

## Method

Search a camera for each generated view; drop views that disagree and record why; fit the sculpt against silhouette, outline, normal, roughness and depth; report the held-out view separately.

## Expected artifact

Sculpt mesh, per-view acceptance log, held-out score.

## Check

Held-out view silhouette and normal error reported apart from fitting losses.

## Failure clue

Good fitting loss but poor held-out score means the surface overfits generated views.

## Provenance

repo:gokayfem/image-to-sculpt; saved reference; saved reference

## Links

- uses [image-to-sculpt](../repo/gokayfem--image-to-sculpt.md) (`repo:gokayfem/image-to-sculpt`): method:hold-out-a-view-when-fitting-a-sculpt-to-one-image provenance names 'gokayfem image to sculpt'
