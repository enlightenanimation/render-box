# Compose atmospheric transmittance and in-scattered light on a depth matte

Method · `method:compose-atmospheric-transmittance-and-in-scattered-light-on-a-depth-matte`

An atmospheric segment attenuates light from a surface and adds light scattered toward the camera.

- Source: docs/methods-compositing-vfx.md#compose-atmospheric-transmittance-and-in-scattered-light-on-a-depth-matte
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-compositing-vfx.md#compose-atmospheric-transmittance-and-in-scattered-light-on-a-depth-matte)

## Decide

Render or approximate both terms over a declared distance. Use matched bright and dark reference targets before applying a single-color haze treatment.

## Expected artifact

The dark target gains path radiance, the bright target changes by both terms, and the pair contrast follows the segment transmittance.

## Check

Place black and bright cards at one depth and a second pair farther away. Use known transmittance and in-scattered light values in a controlled render. Measure: Read both linear card values at two depths and compute each pair contrast relative to its clean plate. Control: Use the same exposure and source dark/bright patches while testing the two declared optical terms. | Outcome | Pattern | Next step | | --- | --- | --- | | `path-radiance` | The dark card lifts while pair contrast follows the transmittance term. | Preserve separate path radiance and attenuation parameters in the composite. | | `attenuation-only` | The bright card dims and the dark card stays at its attenuated level with no additional offset. | Inspect the missing in-scatter contribution before changing global contrast. |

## Failure clue

Use known transmittance and in-scattered light values in a controlled render.

## Provenance

[Pinned upstream reference](https://github.com/ebruneton/precomputed_atmospheric_scattering/blob/34f14e745cff948f4ca3157d1b62a445ffa7286f/atmosphere/functions.glsl#L1787) · [Upstream terms](https://github.com/ebruneton/precomputed_atmospheric_scattering/blob/34f14e745cff948f4ca3157d1b62a445ffa7286f/LICENSE) (BSD-3-Clause).
