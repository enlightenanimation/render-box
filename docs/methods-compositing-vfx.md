# Verified Methods: Compositing, Depth & Atmospherics

Ten meaning-checked, permissively licensed methods for depth mattes, fog/scattering, stereo cleaning, projection blending, and subtitle compositing.

Every method below was read in full, checked for meaning and test/verify consistency, and linked to a pinned permissive upstream source.

## Carry far-depth uncertainty from a disparity quantizer

A fixed disparity step represents wider metric uncertainty as depth grows.

### Choose

Compute near and far bounds from focal length, baseline and neighboring disparity values. Treat invalid or nonpositive denominator as unavailable under the chosen camera model.

### Test

With focal-baseline product 80, compare disparities 20 and 4 with the same positive half-pixel error.

### Verify

Both recover their nominal depths and the far interval is wider. The error reaches an unbounded far side when the denominator can reach zero.

[Pinned upstream reference](https://github.com/ros2/common_interfaces/blob/7d534f0f041c9ff108033e05790b27c48c68126a/stereo_msgs/msg/DisparityImage.msg#L10) · [Upstream terms](https://github.com/ros2/common_interfaces/blob/7d534f0f041c9ff108033e05790b27c48c68126a/stereo_msgs/package.xml) (Apache-2.0 (stereo_msgs package declaration)).

### Execution options

| Requires | Approach | Saved artifact | Check |
| --- | --- | --- | --- |
| `sandbox.run` | Given stereo calibration and a disparity map, propagate the disparity quantum into a depth interval. | Calibration, per-point interval and validity data. | Perturb disparity by one bin and compare near/far interval widths. |
| `svg.render` | For a report, draw the uncertainty on supplied interval data with a shared depth axis. | Editable interval diagram and authored numeric source. | Compare both endpoints with the calibrated measurements and mark invalid observations. |
| Hold | Retain the stereo inputs and record the missing baseline, focal calibration or disparity scale. | Original pair and versioned list of missing calibration or scale observations. | Ensure the saved record makes no metric-distance claim without those observations. |

## Compose atmospheric transmittance and in-scattered light on a depth matte

An atmospheric segment attenuates light from a surface and adds light scattered toward the camera.

### Choose

Render or approximate both terms over a declared distance. Use matched bright and dark reference targets before applying a single-color haze treatment.

### Test

Place black and bright cards at one depth and a second pair farther away. Use known transmittance and in-scattered light values in a controlled render.

### Verify

The dark target gains path radiance, the bright target changes by both terms, and the pair contrast follows the segment transmittance.

[Pinned upstream reference](https://github.com/ebruneton/precomputed_atmospheric_scattering/blob/34f14e745cff948f4ca3157d1b62a445ffa7286f/atmosphere/functions.glsl#L1787) · [Upstream terms](https://github.com/ebruneton/precomputed_atmospheric_scattering/blob/34f14e745cff948f4ca3157d1b62a445ffa7286f/LICENSE) (BSD-3-Clause).

### Execution options

| Requires | Approach | Saved artifact | Check |
| --- | --- | --- | --- |
| `blender.render` | With supplied depth and optical terms, render controlled target pairs at both planes. | Clean camera and cards, authored optical values and calibrated render. | Read dark-card lift and near/far contrast against the declared transmittance. |
| `local:python3`, `local:pillow`, `local:numpy` | Apply declared transmittance and path radiance to the two linear image regions. Save the depth matte separately. | Clean linear plate, editable depth layers and approximation with parameters. | Compare black-card lift and contrast of each pair with the analytic values. |
| `video.depth`, `glsl.render` | For an uncalibrated plate use the relative depth layer for isolation, then assign optical distances from authored evidence. | Ungraded plate, relative matte and declared distance model. | Check both target pairs and qualify the distance assumption. |

### Distinguishing check

Measure: Read both linear card values at two depths and compute each pair contrast relative to its clean plate.
Control: Use the same exposure and source dark/bright patches while testing the two declared optical terms.

| Outcome | Pattern | Next step |
| --- | --- | --- |
| `path-radiance` | The dark card lifts while pair contrast follows the transmittance term. | Preserve separate path radiance and attenuation parameters in the composite. |
| `attenuation-only` | The bright card dims and the dark card stays at its attenuated level with no additional offset. | Inspect the missing in-scatter contribution before changing global contrast. |

## Distinguish pixel axis depth from ray distance

Select the correct distance measure when reading a rendered pixel as geometry.

### Choose

Declare whether a depth image stores camera-axis distance or the length of each viewing ray. Use the calibrated pixel direction when converting between them.

### Test

Use a front-facing plane at axial depth 3. Choose a center ray and an off-axis ray with unit-direction forward component 0.8. Compare showing the measured values directly with converting to true ray range.

### Verify

The axial samples both read 3. Ray distances are 3 and 3.75. Save camera settings and source depth values and check whether the actual reader’s units match the assumed convention.

[mmatl/pyrender at pinned source](https://github.com/mmatl/pyrender/blob/a59963ef890891656fd17c90e12d663233dcaa99/pyrender/renderer.py) · [Terms](https://github.com/mmatl/pyrender/blob/a59963ef890891656fd17c90e12d663233dcaa99/LICENSE) (MIT).

### Distinguishing check

Measure: Read one center and one calibrated off-axis sample from a surveyed front-facing plane. Compare both with the plane depth and the off-axis value times ray cosine.
Control: Use the same camera projection, depth decode, units and plane pose for both samples.
Inputs: Bind camera calibration, depth file and encoding, surveyed plane and sampled pixel positions.
Hold: Retain the raw depth field and camera metadata. Recover the off-axis ray angle and a measured plane reference.
Coverage: axis-depth = depth camera pixel wall plane edge | straight ahead axis axial forward
Coverage: ray-distance = depth camera pixel wall plane edge | slanted distance ray offaxis oblique

| Outcome | Pattern | Next step |
| --- | --- | --- |
| `axis-depth` | The center and off-axis values both equal the depth along the camera axis within tolerance. | Label the field as axis depth and keep that convention on export. |
| `ray-distance` | The off-axis value is larger and multiplying it by ray cosine recovers the same plane depth. | Label the original ray distance. Save any converted axis-depth field separately. |

## Gate fog returns by round-trip path

A pulse measured back at its source has traveled to the scattering point and back.

### Choose

Keep scene depth as one-way ray distance. For a colocated emitter and sensor, use twice that distance when comparing a return to a gate expressed in path-length units. Gate the target return and fog contributions with the same convention.

### Test

Place unobstructed targets at distances 2 and 4 on separate rays. Sweep a narrow gate through path lengths 4 and 8 with geometry, density and exposure held fixed. Repeat with one-way distances incorrectly used in the gate.

### Verify

The targets peak at 4 and 8 respectively. On the far ray a peak at 4 exposes the one-way error. Check the saved intensity sweep before attributing a displaced feature to fog density.

[Pinned range-gated fog study](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/volumes/lib/23_range_gated_fog.glsl#L4-L24) · [Upstream license](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/LICENSE) (MIT).

## Generate a depth-only index from the attributes that affect depth

Two render vertices can share their rest position while producing different positions or coverage in a shadow pass.

### Choose

Build a separate depth index only over attributes that leave generated depth and coverage equal. Retain skin weights and cutout inputs when those affect either.

### Test

Use a textured toy ribbon with a UV seam and another with two differently skinned vertices sharing a rest position. Compare full indexing with rest-position-only reuse in two bent poses.

### Verify

The opaque unskinned seam can share its depth vertex. The bent control must preserve both deformed edges. Compare decoded coverage and depth independently.

[zeux/meshoptimizer at pinned source](https://github.com/zeux/meshoptimizer/blob/1d4aaa284a6c99f9df672cb4f1883df59d95c0cc/README.md) · [Terms](https://github.com/zeux/meshoptimizer/blob/1d4aaa284a6c99f9df672cb4f1883df59d95c0cc/LICENSE.md) (MIT).

## Hold a stereo depth-edge uncertainty band through cleaning

Edge-aware filtering can make a smooth sample where only part of the matching window has coverage.

### Choose

Keep matcher confidence and the chosen filter's discontinuity neighborhood alongside smoothed disparity. Fence uncertain pixels out of any depth-based edit until observed.

### Test

Draw a near plane ending in front of a far plane. Run a narrow and wide edge-confidence band against the same clean left image and two disparities.

### Verify

The boundary halo grows as expected. The far and near interior values agree between both versions and the uncertain border never occludes a composited badge as trusted depth.

[Pinned upstream reference](https://github.com/opencv/opencv_contrib/blob/0a2b6ca6e8a1f8a40a6a6af0387635bb8e03c4e5/modules/ximgproc/include/opencv2/ximgproc/disparity_filter.hpp#L113) · [Upstream terms](https://github.com/opencv/opencv_contrib/blob/0a2b6ca6e8a1f8a40a6a6af0387635bb8e03c4e5/LICENSE) (Apache-2.0).

## Hold the cloud sampling lattice when opaque depth clips the ray

A small move in an opaque hit can move every density sample when the marcher divides the shortened ray into a new set of steps.

### Choose

First verify that the current depth gives the intended world-ray distance. Keep the ray entry, world density, exposure and sample phase fixed while testing a small movement of its opaque end. Decide whether to keep the existing lattice and shorten the last interval, or to refine a march that redistributes its samples.

### Test

Use a narrow density band near the end of an oblique camera ray. Move the opaque hit slightly and compare the sample positions, integrated density and transmittance. Include an open ray, a constant-density field and a higher-resolution read. Toggle the ground-shadow term separately from the view integration.

### Verify

A moving endpoint can change the visible optical path. A larger discontinuity can come from the sampling positions moving across the density band. Confirm the expected direction and magnitude against a refined integration before changing density, shadow settings or exposure. Retain the measured positions and weights with the current depth readback.

[ProceduralTerrains fixed spacing and clipping](https://github.com/ZyFou/ProceduralTerrains/blob/7eb6223a4301aab3342796f53631479d02a9e155/src/engine/sky/realistic/realisticCloudGLSL.js#L571-L610) · [ProceduralPlanets clipped shell](https://github.com/ZyFou/ProceduralPlanets/blob/ee0f50efeb710f6b90e0cb3f3049e4011de30815/src/engine/PlanetPipeline.js#L470-L500) · [Source terms](https://github.com/ZyFou/ProceduralTerrains/blob/7eb6223a4301aab3342796f53631479d02a9e155/LICENSE) (MIT).

### Distinguishing check

Measure: Reopen the current opaque hit on the world ray. Move its endpoint by a small ablation distance and record sample positions, interval widths and accumulated transmittance with both held and recalculated spacing. Compare both with a refined integration.
Control: Hold camera, density field, phase and lighting. Compare a constant-density ray and a ray with no opaque hit. Measure any shadow change independent of the view transmittance.
Inputs: Bind the ray entry, decoded opaque end, world density, step rule and phase, interval weights, lighting controls and reference integration.
Coverage: held-grid-agrees = ray stretch cloud mist segment path interval | short shorter less physical distance length depth
Coverage: grid-respacing-changes-opacity = sample samples places density ray cloud lattice | shift redistribute respace phase interval position grid

| Outcome | Pattern | Next step |
| --- | --- | --- |
| `held-grid-agrees` | The sample positions before the last interval stay fixed and the measured opacity change agrees with the refined physical path change. | Preserve the march for the current inputs. Reopen the delivered cloud pixels separately if lighting or compositing changes. |
| `grid-respacing-changes-opacity` | Redistributed sample positions move across a density feature and the opacity change disagrees with the high-resolution physical path comparison. | Retest with fixed spacing, an explicit final interval or a finer integration. Reopen both the held ray and the changed silhouette before accepting the render. |

## Keep subtitle mask order and offsets when reusing bitmap pixels

A position-only update can reuse subtitle masks, while a content update needs new masks.

### Choose

Use the renderer’s change flag to distinguish placement from content. Apply the current offsets and return order to cached or newly rendered masks. Restrict each row to visible width and advance by its stride.

### Test

Use overlapping fill and outline masks with row padding. Move the same ordered masks, then change one mask. Compare stale offsets, reversed order and reading padding as pixels.

### Verify

The first move reuses mask bytes and clears the old location. The content change updates the mask bytes. The shared patch agrees with source-over in return order, and exclusive patches include no padding.

[libass/libass at pinned source](https://github.com/libass/libass/blob/841c52561c39df6767e3948efa8e5307efb11f1f/libass/ass.h) · [Terms](https://github.com/libass/libass/blob/841c52561c39df6767e3948efa8e5307efb11f1f/COPYING) (ISC for the cited files).

## Normalize overlap contributions in a two-projector blend

Balance overlapping projection channels on a linear brightness scale before judging the seam.

### Choose

Keep each projector’s blend mask editable and compare the overlapping contributions in a declared linear brightness space. Set the intended combined reference before grading.

### Test

Project an original constant-value tile through two synthetic channels. At one overlap point use weights 0.4 and 0.6. Compare with giving each channel weight 1 at that point.

### Verify

Expected combined linear contribution is 1 in the normalized case and 2 in the control before clipping. Read one overlap probe and one unaffected probe, and check the displayed seam under the same transform.

[openFrameworks/openFrameworks at pinned source](https://github.com/openFrameworks/openFrameworks/blob/7d52b4efb101d23b882ae3ed89d94df7d9f5b06d/libs/openFrameworks/gl/ofFbo.cpp) · [Terms](https://github.com/openFrameworks/openFrameworks/blob/7d52b4efb101d23b882ae3ed89d94df7d9f5b06d/LICENSE.md) (MIT core; dependencies retain independent notices).

## Preserve extinction when subdividing a deep fog sample

Opacity is cumulative along a ray. Subdividing a homogeneous volume requires proportional optical depth.

### Choose

Allocate transmittance by fractional path length. Carry premultiplied color under the same homogeneous-density assumption and partition when that assumption fails.

### Test

Split a sample with alpha 0.75 at its midpoint. Compare the composed halves with a simple division of alpha.

### Verify

Recomposition recovers 0.75. Print the naive result beside it so that matching visible depth endpoints alone cannot pass.

[Pinned upstream reference](https://github.com/AcademySoftwareFoundation/OpenEXR/blob/56ad82230525d0e47ba4e89ac1ec9864359c620f/website/InterpretingDeepPixels.rst#L424) · [Upstream terms](https://github.com/AcademySoftwareFoundation/OpenEXR/blob/56ad82230525d0e47ba4e89ac1ec9864359c620f/LICENSE.md) (BSD-3-Clause).
