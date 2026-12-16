# Stage 4, `performance-<shot>`: body and face, fitted to the locked timing

**For.** Give every character its body motion and its face for each shot, within the frames previs locked.
**Takes** `cut.json`, the previs cameras, the picked voice takes. **Hands to** `sequence`.

**Make.**
- Body: captured motion from a filmed performance (`video.mocap`) or a mocap file, retargeted onto the game's figure
  (`motion.retarget`); library clips joined along a path (`motion.match`); hand keys by script where needed
  (`render-studio-animation` holds the method).
- Figures: the game's own rigged characters, or `human.build` and `rig.auto` for stand-ins.
- Face: curves from each spoken line (`face.from_audio`, 52 shape keys) on a face that has them; 2D characters use
  `face.visemes`.
- Each clip's root motion carried across clip boundaries into scene space, so a character never snaps back.

**Operations.** `video.mocap` (`video`, `figure`); `motion.retarget` (`figure`, `source`); `motion.match`;
`face.from_audio` (`audio`, `fps`); `face.visemes`; `measure.motion` (`max_skate`, `max_jerk`, `max_penetration`);
`face.readback` to check a rendered face moves with its line.

**Settings.** Animation at the cut's frame rate; pre-roll of 24 to 48 frames before the shot's first frame for
anything moving at frame one (cloth, hair, particles), so it settles before the camera sees it.

**Check.** `measure.motion` within the limits written in `look.md` for skate, jerk and penetration; every shot's
motion fits its locked range; `face.readback` passes on the shot's lines.

**The world holds** the retarget and face calls and the motion files' sources.

**Usual failures.** Lips sealing when a performer rests with lips together (lower the closure assistance or raise
the silence gate); a root that resets at a clip boundary; cloth starting still on frame one.

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I put my mocap on a figure and clean it?" "Face curves from a spoken line?"

**Sources.** Practice: an open Unreal cinematics skill (pre-roll 24 to 48 frames on cloth, hair and particles); an
open Unreal cutscene toolkit (face node placement, lip closure failure and its fix). See [../SOURCES.md](../SOURCES.md).
