# Stage 6, `sequence`: assemble the scene on the engine's timeline

**For.** Put cameras, cuts, characters, performances, lights and effects on one sequence that plays through, and
join it to gameplay at both ends. **Takes** `cut.json`, performances, lighting masters, picked voice takes.
**Hands to** `render-<shot>`.

**Make.**
- The sequence as engine data written by script: a camera track with cuts on `cut.json`'s frames, each character's
  animation track, light visibility tracks, effect triggers, the voice and music tracks.
- In-engine route: the hand-off in and out of gameplay: the first and last cuts eased from and to the gameplay camera
  (about one second each in the source read), input disabled during the scene and restored after, the game state the
  scene leaves behind.
- Time of day set by the sequence (a track event) for in-engine scenes, so the game's clock is not left changed.

**Operations.** `sandbox.run` runs the engine headless (Godot's `--headless` scripts; a three.js page for
`web.capture`); `interactive.play` (`project`, `input_script`) to play into and out of the scene from gameplay;
`measure.cuts` (`video`, `cuts`, `tolerance_frames`) on a capture against `cut.json`.

**Check.** The scene plays through without error; `measure.cuts` finds every cut within one frame of `cut.json`;
in-engine, the scene starts from its trigger and returns control with the camera eased, in a scripted playthrough.

**The world holds** the scene and sequence sources and the playthrough input script.

**Usual failures.** A character possessed per map, which breaks when the scene moves level; cuts drifting because a
clip was retimed downstream; the game's time of day left changed after the scene.

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I find hard cuts in a capture and compare them to a list?"

**Sources.** Practice: an open Unreal cinematics skill (render each shot through one template; possessable
characters breaking across maps); an open Unreal cutscene toolkit (gameplay blend over the first and last cut); the
O3DE cinematics lighting guide (track event for time of day in real-time scenes). See [../SOURCES.md](../SOURCES.md).
