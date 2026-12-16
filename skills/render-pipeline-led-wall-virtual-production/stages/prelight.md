# Stage 7, `prelight`: test every setup before the day

**For.** Pre-light stages and tests everything (lighting, content orientation, each setup) so the shoot day spends
no time on discovery. The harness gives a **simulated in-camera test** per setup. **Takes** the manifest, the
techvis, the calibration. **Hands to** `shoot`.

**Make.**
- `ict/<setup>/`: the simulated in-camera test per setup. Render the environment twice from the techvis camera path:
  the inner frustum at full quality where the lens sees the wall, the outer wall at reduced quality as the light
  source; then composite a foreground (a rendered stand-in or a filmed element with its matte) and the wall's
  apparent light on it. It shows the frame the camera would see, and the wall's light on the actors.
- A written list of what may change on the day (agreed by the director and director of photography) and the
  gaffer's notes for the wall as a light source.

**Operations.** `blender.render` from the techvis camera (`resolution_x`, `resolution_y` at camera size);
`blender.preview` for quick looks; `video.segment` and `video.matte_refine` for a filmed foreground; `video.relight`
to add the wall's key on the foreground; `ffmpeg.run` or `sandbox.run` to composite; `measure.visual` to compare a
setup's test with its previs framing.

**Check.** Every setup has a simulated test and the look decision is written.

**The world holds** the simulated tests' scripts and the decisions.

**Usual failures.** Skipping pre-light, so shoot time goes on fixes; a strong lamp hitting the wall makes a hotspot;
banding from low bit depth anywhere in the signal chain.

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I add one directional light to a filmed clip?" "Soft matte for a filmed foreground?"

**Sources.** Studio: Netflix virtual production context (pre-light, who approves, what may change) and common
challenges (banding); Epic Virtual Production Field Guide (tracked lens data, hotspots near the wall). Practice: an
open frustum projection package (tracked camera field of view and offsets) for the simulated test. See
[../SOURCES.md](../SOURCES.md).
