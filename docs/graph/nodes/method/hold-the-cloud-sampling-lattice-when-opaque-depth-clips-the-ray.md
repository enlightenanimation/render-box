# Hold the cloud sampling lattice when opaque depth clips the ray

Method · `method:hold-the-cloud-sampling-lattice-when-opaque-depth-clips-the-ray`

A small move in an opaque hit can move every density sample when the marcher divides the shortened ray into a new set of steps.

- Source: docs/methods-compositing-vfx.md#hold-the-cloud-sampling-lattice-when-opaque-depth-clips-the-ray
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-compositing-vfx.md#hold-the-cloud-sampling-lattice-when-opaque-depth-clips-the-ray)

## Decide

First verify that the current depth gives the intended world-ray distance. Keep the ray entry, world density, exposure and sample phase fixed while testing a small movement of its opaque end. Decide whether to keep the existing lattice and shorten the last interval, or to refine a march that redistributes its samples.

## Expected artifact

A moving endpoint can change the visible optical path. A larger discontinuity can come from the sampling positions moving across the density band. Confirm the expected direction and magnitude against a refined integration before changing density, shadow settings or exposure. Retain the measured positions and weights with the current depth readback.

## Check

Use a narrow density band near the end of an oblique camera ray. Move the opaque hit slightly and compare the sample positions, integrated density and transmittance. Include an open ray, a constant-density field and a higher-resolution read. Toggle the ground-shadow term separately from the view integration. Measure: Reopen the current opaque hit on the world ray. Move its endpoint by a small ablation distance and record sample positions, interval widths and accumulated transmittance with both held and recalculated spacing. Compare both with a refined integration. Control: Hold camera, density field, phase and lighting. Compare a constant-density ray and a ray with no opaque hit. Measure any shadow change independent of the view transmittance. Inputs: Bind the ray entry, decoded opaque end, world density, step rule and phase, interval weights, lighting controls and reference integration. | Outcome | Pattern | Next step | | --- | --- | --- | | `held-grid-agrees` | The sample positions before the last interval stay fixed and the measured opacity change agrees with the refined physical path change. | Preserve the march for the current inputs. Reopen the delivered cloud pixels separately if lighting or compositing changes. | | `grid-respacing-changes-opacity` | Redistributed sample positions move across a density feature and the opacity change disagrees with the high-resolution physical path comparison. | Retest with fixed spacing, an explicit final interval or a finer integration. Reopen both the held ray and the changed silhouette before accepting the render. |

## Provenance

[ProceduralTerrains fixed spacing and clipping](https://github.com/ZyFou/ProceduralTerrains/blob/7eb6223a4301aab3342796f53631479d02a9e155/src/engine/sky/realistic/realisticCloudGLSL.js#L571-L610) · [ProceduralPlanets clipped shell](https://github.com/ZyFou/ProceduralPlanets/blob/ee0f50efeb710f6b90e0cb3f3049e4011de30815/src/engine/PlanetPipeline.js#L470-L500) · [Source terms](https://github.com/ZyFou/ProceduralTerrains/blob/7eb6223a4301aab3342796f53631479d02a9e155/LICENSE) (MIT).
