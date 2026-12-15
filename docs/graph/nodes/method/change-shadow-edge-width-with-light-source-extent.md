# Change shadow edge width with light source extent

Method · `method:change-shadow-edge-width-with-light-source-extent`

Test a softer shadow by changing the light’s extent while keeping the set fixed.

- Source: docs/methods-lighting-shading.md#change-shadow-edge-width-with-light-source-extent
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-lighting-shading.md#change-shadow-edge-width-with-light-source-extent)

## Decide

Keep the occluder, receiver and source center fixed. Choose a reference illumination patch when comparing the effect of source extent on edge softness.

## Expected artifact

The larger source produces a wider edge transition at the fixed measurement line. Read the receiver samples at matched unshadowed level and keep the emitter dimensions editable.

## Check

Render a toy square caster under two emitter sizes. Record a shadow edge line and an unshadowed reference patch. Compare with adjusting contrast on the same hard-shadow render. Measure: Measure the 10–90% edge width and both plateau values on near and far receiver strips. Control: Pin exposure, emitter position, blocker and camera. Compare a light-size perturbation on the same scene. | Outcome | Pattern | Next step | | --- | --- | --- | | `emitter-extent` | The widths respond to light size while the normalized plateaus stay fixed, with different near and far widths. | Adjust source extent and verify both receivers. | | `image-blur` | Both receivers gain the same image-space softness without the predicted relative geometry change. | Inspect post blur or filtering before changing the emitter. |

## Provenance

[mmp/pbrt-v4 at pinned source](https://github.com/mmp/pbrt-v4/blob/20e41fd83789f12550e2c31b2047898c9e20e46c/src/pbrt/lights.cpp) · [Terms](https://github.com/mmp/pbrt-v4/blob/20e41fd83789f12550e2c31b2047898c9e20e46c/LICENSE.txt) (Apache-2.0).

## Links

- uses [pin](../tool/pin.md) (`tool:pin`): docs/methods-lighting-shading.md#change-shadow-edge-width-with-light-source-extent names pin
