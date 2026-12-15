# Stage 1, `scope`: what goes on the wall, and who supplies it

**For.** Set expectations before anything is built: which sequences go on the wall, by which route, what the wall
cannot take, and who makes and delivers each piece. **Takes** the script or brief, the stage's wall facts.
**Hands to** `vad`, `plates` and `visualisation`.

**Make** `scope.json`:
- per sequence: mood, time of day, practical effects (smoke, rain), route (`3d` real-time environment, `2d` played
  plates, or `post` when the wall cannot carry it), owner of the content, owner of delivery;
- the wall specification (panels, pitch, curvature, processor resolution and rate) and the camera and lens list;
- the shooting order and which decisions must be made before the shoot instead of in post.

**Operations.** `media.evidence` to read reference clips' frames and sound; `video.frames` with `sheet` for a mood
contact sheet. No render yet.

**Check.** Every sequence has one route and one owner; every route `post` names why; the wall specification has no
blank field (unknowns are written `unknown` and become questions for the stage).

**The world holds** `scope.json` and the reference sheets as evidence outside it.

**Usual failures.** Decisions usually left to post not made before the shoot; a sequence planned on the wall that
needs effects the wall cannot show (heavy smoke against the panels, very wide shots past the wall's edge).

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I read a reference video's shots and sound?"

**Sources.** Studio: Netflix virtual production context (scope assessment, supervisor's role, who creates and
delivers footage, decisions moved before the shoot). See [../SOURCES.md](../SOURCES.md).
