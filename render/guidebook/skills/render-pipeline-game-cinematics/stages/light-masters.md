# Stage 5, `light-masters`: one approved light per location and time of day

**For.** Light each location once, approve it on its key shots, and light every shot from its master instead of
lighting shot by shot. **Takes** `cut.json`, the style page, the environments. **Hands to** `sequence` and
`render-<shot>`.

**Make.**
- A master per location and time of day: sun or key, sky, fill from an environment probe or cubemap rather than a flat
  ambient light, practicals; written as a script the engine scene loads.
- Shot lights layered on a master only where a shot needs them: a face key, rim and fill placed relative to the
  shot camera, set by the light reaching the face so moving them never changes exposure.
- Lights for a cinematic stay off in gameplay: their visibility is a track on the sequence, on only while the shot
  needs them.

**Operations.** Engine scene scripts run by `sandbox.run` (Godot, three.js) or `blender.preview` for a Blender scene;
`measure.grade` for key-to-fill and exposure numbers on a lit frame; `web.snapshot` for one
lit still of a three.js scene and `web.capture` for a short lit clip.

**Settings.** For real-time point-light shadows keep the projector's field of view as small as covers the shot;
wider softens the shadow but makes the map less accurate.

**Check.** Each master approved on its two or three key shots (a look decision recorded in `look.md`); exposure and
key-to-fill on the face within the master's targets on every shot that uses it.

**The world holds** the master scripts and the shot light offsets.

**Usual failures.** A cinematic light left on in gameplay; an ambient light flattening the shadows; shot lights
moved by eye so exposure drifts across a scene.

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I read a picture's exposure and contrast numbers?" "Godot scene to frames?"

**Sources.** Practice: an open Unreal cinematics skill (light from approved masters); an open Unreal cutscene
toolkit (key, fill and rim set by light at the face); the O3DE cinematics lighting guide (lights off until a shot,
visibility tracks, no ambient lights, cubemap for darkest shadows, shadow projector angle). See
[../SOURCES.md](../SOURCES.md).
