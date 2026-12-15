# Stage 1, `plan`: the cut as data, before anything is built

**For.** Decide every shot before building: its route (in-engine or pre-rendered), its frames, what it shows and
what gameplay event opens and closes the scene. **Takes** the script or story beats (`render-studio-script`), the
game's design notes. **Hands to** `previs-<shot>` and `voice`.

**Make** `cut.json`:
- scene: engine (`godot`, `threejs`, `blender`), route, the gameplay event that starts it and the state it returns
  to, letterbox or not (one method only);
- per shot: id, first and last frame (end exclusive), camera and lens, characters (one binding each per scene),
  location, lighting master, effects, the line or lines spoken, and the side of the action the camera keeps;
- the frame rate of the game (in-engine) or the film (pre-rendered).

**Operations.** `story.compile` when the scene is a branching story source (its inputs become shot data);
`sandbox.run` to lint `cut.json` (ranges contiguous, every shot has a master, sides consistent); `interactive.play`
(`project`, `engine`) to confirm the gameplay trigger fires in the game's own build.

**Check.** Every shot has a route, a range and an owner; ranges are contiguous and end-exclusive; every character is
bound once per scene; the trigger plays in the game.

**The world holds** `cut.json` and its lint script.

**Usual failures.** Building before the cut is settled; two letterbox methods at once (bars appear abruptly); a
character bound per shot, so it swaps between cuts; the camera crossing the line between shots of one scene.

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I play a game headless with a scripted input?" "How do I compile a story source?"

**Sources.** Practice: an open Unreal cinematics skill (MIT) that plans the cut as data first and treats end
frames as exclusive; an open Unreal cutscene toolkit keeping one side of the action per scene and one letterbox
method. See [../SOURCES.md](../SOURCES.md).
