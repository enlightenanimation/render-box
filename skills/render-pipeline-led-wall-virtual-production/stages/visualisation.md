# Stage 4, `visualisation`: virtual scout, previs and techvis

**For.** Plan every setup inside the virtual set, then prove each camera move, position and lens fits the real stage
and stays on the wall. **Takes** the environments, the wall specification, the camera and lens list. **Hands to**
`calibration` (which cameras), `ingest` (shooting order) and `prelight`.

**Make.**
- Scout frames: views from the director's and director of photography's chosen positions, rendered from the
  environment at preview quality.
- Previs as `render-studio-previs` builds it, with the stage itself in the scene: floor, the wall's panels at their
  true size and curvature, the set pieces built physically.
- `techvis/<setup>.json` per setup: camera path, lens, height, the distance to the wall along the path, the inner
  frustum's footprint on the wall each frame, and the safe zone.
- A techvis animatic of all setups for the media server operator and crew; `board.from_previs` for panels.

**Operations.** `previs.render` (`scene`, `frames`) for lit layouts with real lenses; `blender.preview` for the
stage scene; `board.from_previs`; `splat.camera_path` when the environment is a splat; `sandbox.run` for the
frustum footprint arithmetic.

**Check.** For every setup and frame: the inner frustum lies inside the wall (with a margin the supervisor sets),
the camera stays inside the stage's floor and the safe zone, and the lens is on the list. A setup that fails is
changed here, not on the day.

**The world holds** the stage scene, the setups and the animatic's edit; frames as evidence outside it.

**Usual failures.** A wide lens that sees past the wall's edge; a camera path through a set wall; a move that turns
the frustum off the curved section; a pull-back whose footprint grows past the wall's bottom edge at a
low lens height (raise the lens or shorten the move, then rerun the check for every frame).

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I render previs frames with real lenses?" "Storyboard panels from previs?"

**Sources.** Studio: Epic Virtual Production Field Guide (previs, virtual scout, techvis); Netflix virtual production
context (techvis animatic to the media server operator, every shot shown achievable). Practice: an open LED-wall
configurator computing the camera's safe zone from wall geometry; an open nDisplay setup guide for an ICVFX camera
whose inner frustum follows it; an open frustum projection package matching lens field of view and tracker offsets.
See [../SOURCES.md](../SOURCES.md).
