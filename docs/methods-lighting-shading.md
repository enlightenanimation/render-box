# Verified Methods: Lighting, Shadows & Shading

Twelve meaning-checked, permissively licensed methods for shadows, reflections, materials, normal maps, and light falloff.

Every method below was read in full, checked for meaning and test/verify consistency, and linked to a pinned permissive upstream source.

## Change shadow edge width with light source extent

Test a softer shadow by changing the light’s extent while keeping the set fixed.

### Choose

Keep the occluder, receiver and source center fixed. Choose a reference illumination patch when comparing the effect of source extent on edge softness.

### Test

Render a toy square caster under two emitter sizes. Record a shadow edge line and an unshadowed reference patch. Compare with adjusting contrast on the same hard-shadow render.

### Verify

The larger source produces a wider edge transition at the fixed measurement line. Read the receiver samples at matched unshadowed level and keep the emitter dimensions editable.

[mmp/pbrt-v4 at pinned source](https://github.com/mmp/pbrt-v4/blob/20e41fd83789f12550e2c31b2047898c9e20e46c/src/pbrt/lights.cpp) · [Terms](https://github.com/mmp/pbrt-v4/blob/20e41fd83789f12550e2c31b2047898c9e20e46c/LICENSE.txt) (Apache-2.0).

### Execution options

| Requires | Approach | Saved artifact | Check |
| --- | --- | --- | --- |
| `blender.render` | Change emitter extent on a duplicate shot with camera and receiver fixed. | Editable scene and matching two-light-size renders. | Measure the 10–90% receiver edge width at each distance. |
| `svg.render` | For look development, draw an annotated receiver strip with authored edge widths. | Editable SVG schematic and rendered control strip. | Probe widths and label the schematic as an illustration of the shape, with no claim about the scene light. |
| Hold | Save the typed light and receiver parameters until a scene render can measure them. | Native scene and unchanged-frame references. | Check both versions use equivalent light position, receiver and exposure. |

### Distinguishing check

Measure: Measure the 10–90% edge width and both plateau values on near and far receiver strips.
Control: Pin exposure, emitter position, blocker and camera. Compare a light-size perturbation on the same scene.

| Outcome | Pattern | Next step |
| --- | --- | --- |
| `emitter-extent` | The widths respond to light size while the normalized plateaus stay fixed, with different near and far widths. | Adjust source extent and verify both receivers. |
| `image-blur` | Both receivers gain the same image-space softness without the predicted relative geometry change. | Inspect post blur or filtering before changing the emitter. |

## Compare a procedural material across render backends

Check that a material’s pattern retains its scale and phase when the scene changes rendering paths.

### Choose

Use a small analytic reference material and pin camera, object transform, exposure and working color space before comparing rendering paths.

### Test

Author four numbered stripes on a cube and record three sample positions. Compare the same scene through two renderers or a renderer and a CPU oracle. Feed the second renderer a one-stripe offset for the control.

### Verify

Check the class at all three probes and the stripe boundary positions within the chosen tolerance. Record compiler and display settings separately from any capability claim.

[gkjohnson/three-gpu-pathtracer at pinned source](https://github.com/gkjohnson/three-gpu-pathtracer/blob/3af5d79936f6c0edaf86fe36fb9a806362851055/README.md) · [Terms](https://github.com/gkjohnson/three-gpu-pathtracer/blob/3af5d79936f6c0edaf86fe36fb9a806362851055/LICENSE) (MIT).

## Compare reflection mip blur only on the roughness witness

A noisy or incomplete reflection and a deliberately blurred rough reflection can look similar at one scale.

### Choose

Stage a mirror patch and a rough patch receiving the same structured reflected light. Compare the color-buffer mip route on both.

### Test

Use a two-stripe reflected placard and measure stripe contrast in the mirror and rough patches.

### Verify

The rough patch loses high-frequency contrast as intended. The mirror stays readable, and support does not vanish during the check.

[Pinned upstream reference](https://github.com/stride3d/stride-docs/blob/1093e4487afb8c12bd24a004dac818fd3325109c/en/manual/graphics/post-effects/local-reflections.md#L142) · [Upstream terms](https://github.com/stride3d/stride-docs/blob/1093e4487afb8c12bd24a004dac818fd3325109c/LICENSE.md) (MIT).

## Gate a stylized reflection through its receiving surface

A dramatic polished floor can use an intentionally simple reflected scene. Without receiver coverage, mirrored props can extend across its edge or onto the wall.

### Choose

Render a receiver mask or stencil before the reflected pass. Draw the scene with that gate and handle the receiving surface blend separately.

### Test

Place a bright reflected prop so its projection crosses a black and white tiled floor edge. Sample both sides at matched depth.

### Verify

The reflection appears over the intended receiver and leaves exterior tiles untouched. An ungated pass paints at least one exterior sample.

[Pinned upstream reference](https://github.com/bkaradzic/bgfx/blob/9e22a8cde43bbb35a185491aac090dcee6c216ab/examples/13-stencil/stencil.cpp#L414) · [Upstream terms](https://github.com/bkaradzic/bgfx/blob/9e22a8cde43bbb35a185491aac090dcee6c216ab/LICENSE#L3) (BSD-2-Clause).

## Hold display grading fixed across a light change

Keep display grading fixed when a shot comparison needs to reveal a real light change.

### Choose

When a story beat depends on a deliberate light change, compare shots with a common scene-linear reference and display transform. Use a reference patch to diagnose a transfer error separately from the intended new lighting.

### Test

Make two shots of the same toy set. Keep a calibrated gray swatch in both and double only one illuminated patch’s scene-linear value. Compare a common transform with per-shot automatic exposure fit.

### Verify

Measure the before-display patch ratio and inspect decoded cut frames. The intended patch changes by the declared factor while the neutral swatch remains consistent. Save the linear samples and grading configuration, and document any clipping at the delivery transform.

[AcademySoftwareFoundation/OpenColorIO at pinned source](https://github.com/AcademySoftwareFoundation/OpenColorIO/blob/22dd9c4faa0d1b7cfb3d64d1a6e9cb454acc6cfd/src/OpenColorIO/ops/exposurecontrast/ExposureContrastOpCPU.cpp) · [Terms](https://github.com/AcademySoftwareFoundation/OpenColorIO/blob/22dd9c4faa0d1b7cfb3d64d1a6e9cb454acc6cfd/LICENSE) (BSD-3-Clause).

## Hold the base material fixed while testing a thin optical coat

Check that an angle-dependent coating effect belongs to the coat rather than a painted texture.

### Choose

Keep the base material and illumination unchanged while varying the optical coat parameters. Use one measurement sweep for each variant.

### Test

Make a synthetic coated swatch with two named coat settings and compare two viewing angles. Paint a fixed highlight hue into the base texture for the wrong control.

### Verify

The authored base texture checksum remains equal. The reflected color can change with the coat and angle, unlike a fixed painted hue read as base color. Retain linear probes and the coating recipe.

[AcademySoftwareFoundation/OpenPBR at pinned source](https://github.com/AcademySoftwareFoundation/OpenPBR/blob/51b14a8afa42441881254d22a5fe807a95f35591/index.html) · [Terms](https://github.com/AcademySoftwareFoundation/OpenPBR/blob/51b14a8afa42441881254d22a5fe807a95f35591/LICENSE) (Apache-2.0).

## Keep direct light behind a surface from becoming negative brightness

A signed incidence cosine describes orientation and becomes negative on the back side. Direct incident power on one face is nonnegative.

### Choose

Retain signed orientation as geometry and clamp only the one-sided direct beam. Keep diffuse sky input separate.

### Test

Turn a panel from 55° to 110° incidence with the same direct beam and a fixed authored diffuse amount.

### Verify

The front direct term reaches zero on the back side. The signed geometry still shows the flip and diffuse light persists according to its own model.

[Pinned upstream reference](https://github.com/pvlib/pvlib-python/blob/35f601ff86eb0ccb102e06e38600c5e6c6a8678d/pvlib/irradiance.py#L248) · [Upstream terms](https://github.com/pvlib/pvlib-python/blob/35f601ff86eb0ccb102e06e38600c5e6c6a8678d/LICENSE) (BSD-3-Clause).

## Measure a cast shadow on an editable receiver layer

A shadow should travel with its caster while the plate underneath remains reusable.

### Choose

Keep the shadow receiver, caster and backing plate separate. Measure the shadow contribution by comparing receiver samples with and without the caster at fixed lighting.

### Test

Place an inert toy block above a flat receiver. Move the caster sideways while keeping the receiver plate and exposure fixed. Compare a reusable receiver layer with a baked dark patch in the plate.

### Verify

The darkened region moves only in the shadow result. Read probes before and after the change and verify untouched regions and the input plate retain their original values.

[LuxCoreRender/LuxCore at pinned source](https://github.com/LuxCoreRender/LuxCore/blob/4af33377a9c5fa7fefee8304dcda6193e511a1e8/include/slg/film/film.h) · [Terms](https://github.com/LuxCoreRender/LuxCore/blob/4af33377a9c5fa7fefee8304dcda6193e511a1e8/COPYING.txt) (Apache-2.0 for the cited core file).

## Probe reflection ray bias with a contact and a thin distant object

A small ray start bias can show self-intersection. An overly large bias can skip near-contact detail.

### Choose

Compare two known reflection features while adjusting only start bias. Choose the smallest stable setting that retains contact cues.

### Test

Reflect a card touching the floor and a thin rod nearby. Inspect three bias values on the same camera frame.

### Verify

The selected bias clears self-hits without opening an incorrect gap at the card or losing the thin rod.

[Pinned upstream reference](https://github.com/stride3d/stride-docs/blob/1093e4487afb8c12bd24a004dac818fd3325109c/en/manual/graphics/post-effects/local-reflections.md#L105) · [Upstream terms](https://github.com/stride3d/stride-docs/blob/1093e4487afb8c12bd24a004dac818fd3325109c/LICENSE.md) (MIT).

## Read back a compressed tangent-space normal map

Use this when a material hand-off stores two normal components and the direction of its relief must survive decoding.

### Choose

Record the tangent basis convention, channel order and sample type before conversion. Keep the uncompressed linear vector field as the editable reference. For BC5_UNORM, decode the stored channels as signed X and Y using `2v - 1`, then reconstruct Z as `sqrt(max(0, 1 - X² - Y²))`. Count samples where quantization pushes X² + Y² above one and normalize the reconstructed vectors. Use the convention of the receiving renderer when deciding whether to invert Y.

### Test

Author three block-aligned swatches with normals `(0, 0, 1)`, `(0, 0.6, 0.8)` and `(0, -0.6, 0.8)`. Round-trip them through the target encoder and reader. Sample inside each swatch away from filtering boundaries. Calculate the angle from the clamped dot product of reference and decoded unit normals. Set a tolerance before the test and repeat with an intentional Y inversion. Under one grazing light pointing toward positive tangent Y, the two slopes should swap brightness in the inverted control.

### Verify

Save the source and delivered maps, decoded normals, convention, tool version and per-swatch angular errors. Lookup and reconstruction can be checked using plain Python. Claim codec or renderer interoperability only after decoding the actual delivered texture in the named reader. If that reader is unavailable, hand off the editable uncompressed reference and mark the delivery round-trip pending.

[DirectXTex format and normal options](https://github.com/microsoft/DirectXTex/blob/368b2d89c2278fd59bec49b04abb1159183ce1ab/skills/texture-converter/reference/options.md) · [MIT notice](https://github.com/microsoft/DirectXTex/blob/368b2d89c2278fd59bec49b04abb1159183ce1ab/LICENSE)

## Separate angle of incidence from material color in a lighting test

Rotating a probe can change its brightness even when the surface material is unchanged.

### Choose

Keep light direction, base material and camera exposure fixed. Rotate the probe normal independently when examining the incidence-angle effect.

### Test

Use ideal diffuse probes at 0° and 60° to a collimated direction. Compare linear values with a control that changes the material tint to imitate dimming.

### Verify

The expected normal-incidence relative response is 1 and the 60° response is 0.5. Check that the material inputs and geometric normals match the intended intervention.

[AcademySoftwareFoundation/OpenShadingLanguage at pinned source](https://github.com/AcademySoftwareFoundation/OpenShadingLanguage/blob/f4457601324f05eeb83890a6f23674696649923b/src/shaders/stdosl.h) · [Terms](https://github.com/AcademySoftwareFoundation/OpenShadingLanguage/blob/f4457601324f05eeb83890a6f23674696649923b/LICENSE.md) (BSD-3-Clause).

## Verify distance falloff with a fixed point light

A light’s distance test needs fixed emission, orientation, and exposure.

### Choose

Use a point-light model and hold its output, surface orientation, and camera exposure constant during the check. Sample linear values before the display transform.

### Test

Set equal test patches facing the light at idealized distances 1 and 2. Compare the physically modeled samples with a display that normalizes each patch separately.

### Verify

The intended irradiance ratio is 4:1 under the toy inverse-square model. Report patch distance and linear readings, then inspect the held display mapping.

[mmp/pbrt-v4 at pinned source](https://github.com/mmp/pbrt-v4/blob/20e41fd83789f12550e2c31b2047898c9e20e46c/src/pbrt/lights.h) · [Terms](https://github.com/mmp/pbrt-v4/blob/20e41fd83789f12550e2c31b2047898c9e20e46c/LICENSE.txt) (Apache-2.0).
