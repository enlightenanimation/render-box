# Stage 3, `turnover-<shot>`: pull the plate, fix the colour path

**For.** Give every later stage the same plate, in one scene-referred space, with the editorial look kept beside it
rather than inside it. **Takes** `shots.json` and the capture files. **Hands to** `previs-<shot>`,
`matchmove-<shot>` and `prep-<shot>`.

**Make.**
- `plates/<shot>/` the shot's range plus handles as a frame sequence, converted once to the working space
  (scene-linear; ACEScg is the usual choice, written in `colour.json`).
- `colour.json`: source space, working space, the editorial look as a separate transform, and which transform the
  review proxy uses.
- A review proxy of the plate with the editorial look applied, for the round trip.

**Operations.** `media.probe` for the source; `color.ocio_lut` to bake the look or the space change as a `.cube`
(`config`, `transform`); `video.grade` applies that cube to make the review proxy only; `ffmpeg.run` or
`sandbox.run` to write the frame sequence; `media.verify` on every written file.

**Settings.** Width at least the delivery width (UHD when the show finishes in UHD); one working space for the whole
show; the look never baked into the plate.

**Check (round trip).** Plate converted with the look, against the editorial proxy: `measure.visual` with
`expect` match and `max_delta_e` 2 (this skill's starting limit, not a sourced number; the show may set its own) at three frames (first, middle, last): `video.grade` writes a lossy proxy, so `expect` same, which allows no
changed pixel, fails on it. The frame count equals the range plus
handles.

**The world holds** the conversion script and `colour.json`; plates live in storage, named, never in the world.

**Usual failures.** A grade baked into plates; mixed colour spaces nobody tracked ("invalid LUT" errors are the
symptom of a tool not on the show's config); a proxy later used as if it were the plate; a reference proxy at 4:4:4 against a review proxy at 4:2:0,
whose chroma subsampling reads as a colour error (compare at one chroma format).

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I bake an OpenColorIO transform to a LUT?" "How do I compare two clips' colour?"

**Sources.** Studio: Netflix VFX best practices (debayer to one scene-referred space, at least UHD, look as a CDL
sidecar, early round-trip tests, delivery format named). Practice: an open Nuke pipeline that sets the ACES config on
launch and names the wrong-config error. See [../SOURCES.md](../SOURCES.md).
