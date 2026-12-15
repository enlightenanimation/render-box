# Compare a procedural material across render backends

Method · `method:compare-a-procedural-material-across-render-backends`

Check that a material’s pattern retains its scale and phase when the scene changes rendering paths.

- Source: docs/methods-lighting-shading.md#compare-a-procedural-material-across-render-backends
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-lighting-shading.md#compare-a-procedural-material-across-render-backends)

## Decide

Use a small analytic reference material and pin camera, object transform, exposure and working color space before comparing rendering paths.

## Expected artifact

Check the class at all three probes and the stripe boundary positions within the chosen tolerance. Record compiler and display settings separately from any capability claim.

## Check

Author four numbered stripes on a cube and record three sample positions. Compare the same scene through two renderers or a renderer and a CPU oracle. Feed the second renderer a one-stripe offset for the control.

## Failure clue

Feed the second renderer a one-stripe offset for the control.

## Provenance

[gkjohnson/three-gpu-pathtracer at pinned source](https://github.com/gkjohnson/three-gpu-pathtracer/blob/3af5d79936f6c0edaf86fe36fb9a806362851055/README.md) · [Terms](https://github.com/gkjohnson/three-gpu-pathtracer/blob/3af5d79936f6c0edaf86fe36fb9a806362851055/LICENSE) (MIT).

## Links

- uses [pin](../tool/pin.md) (`tool:pin`): docs/methods-lighting-shading.md#compare-a-procedural-material-across-render-backends names pin
- uses [three-gpu-pathtracer](../tool/three-gpu-pathtracer.md) (`tool:three-gpu-pathtracer`): docs/methods-lighting-shading.md#compare-a-procedural-material-across-render-backends names three-gpu-pathtracer
