# Stage 7, `render-<shot>`: frames out, with warm-up and the budget held

**For.** Turn each shot into frames: pre-rendered at film quality, or captured from a live playthrough to prove the
in-engine route holds the game's frame rate. **Takes** the sequence. **Hands to** `edit-r<n>`.

**Make.**
- Pre-rendered: one render template for every shot (size, rate, samples, output), so shots match; warm-up frames
  before each shot so temporal effects, cloth and particles have history (cloth idling needs more than 30 warm-up
  frames in the source read), and the shot's animation and camera cut extended before its first frame.
- In-engine: a capture of the scripted playthrough at the game's rate, and a frame-time log.
- A review MP4 per shot.

**Operations.** `sandbox.run` with the Godot recipe in `render-box-game-engines-physics` (Movie Maker frames and a
WAV on the Compatibility renderer); `web.capture` (`fps`, `seconds`) for a three.js scene; `blender.render` for a
Blender scene on Cycles; `media.transcode` (`video_bitrate_k`) for review copies; `video.frames` and `measure.visual`
for first-frame and cut checks; `media.verify`.

**Settings.** Godot's Movie Maker records at the project's viewport size, not `--resolution`: set
`display/window/size/viewport_width` and `viewport_height` in `project.godot` to the delivery size. Fix noise at its source (light, material, sampling of the effect), not by raising samples everywhere.
Review bitrate about frame rate times two thousand kilobits a second (48,000 at 24 fps in the source read).

**Check.** No first-frame pop (frame one against frame two, `measure.visual`, no change beyond the shot's own
motion); no cut flash (the frame after each cut has no exposure jump against the next); in-engine, every frame
within the game's frame budget in the log; then watch with sound.

**The world holds** the render template and per-shot calls; frames and captures stay out of the world.

**Usual failures.** Soft or popping first frames from no warm-up; mismatched shots from per-shot settings; the
end frame off by one; a temporal effect smearing across a cut.

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I capture a three.js page to video?" "How do I compare two frames of a render?"

**Sources.** Practice: an open Unreal cinematics skill (warm-up counts, exclusive end frames, sample rules, noise at
the source, review bitrate, first-frame pop and cut-flash checks before delivery). See [../SOURCES.md](../SOURCES.md).
