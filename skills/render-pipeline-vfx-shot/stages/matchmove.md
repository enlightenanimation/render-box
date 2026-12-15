# Stage 5, `matchmove-<shot>`: the plate's camera, and the ground it stands on

**For.** A virtual camera that moves exactly as the filmed one did, plus simple geometry where things touch, so CG
and paint stick to the plate. **Takes** the plate, `lens/<lens>.json`, the `camera` field of `shots.json`.
**Hands to** `prep-<shot>` (tracked shapes), `assets-anim` and `lighting-<shot>`.

**Make** by the camera field:
- `travels`: `video.camera_solve {video, count, hfov_deg, depth_m}`; `hfov_deg` from the lens file, `depth_m` one
  known distance (a solve has no scale of its own); `count` 100 to 120 frames.
- `pan` or a flat surface: `video.planar_track` for one flat surface (sign, wall, screen), `video.point_track` for
  chosen points; never force a solve.
- `locked`: no solve; match focal length and height, with `image.geometry` depth for the ground.
- Proxy geometry: `splat.proxy` from the solve's points and the plate, or boxes placed by script; `real2sim.reconstruct`
  when a room must be matched closely.

**Settings.** `min_solved` and `max_rms_px` keep their defaults unless the brief needs tighter; `max_abs_k1`
compares the solve to the lens file.

**Check.** At least 90 per cent of frames solved and reprojection error under 1.5 px (`out/metrics.json`), and a
test object placed at the near, middle and far distance slides under half a pixel through the shot. A low error
alone proves nothing where no points were tracked.

**The world holds** the solve call, `track/<shot>/camera.json`, the proxy geometry script.

**Usual failures.** A nodal pan or whip refused (correct: switch to 2D); trusting the error number; no scale, so
CG is the wrong size; static tripod shots sent to a solver that needs travel.

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "Which tool follows one flat surface through a clip?" "How do I make ground geometry from a
plate's tracked points?"

**Sources.** Studio: Toronto film office roles (the matchmover matches the filmed camera; others place CG with
it); Netflix (distortion charts help heavy 3D tracking). Practice: an open ingest tool that warns its solver fails on
a static tripod shot; Blender Studio's tracking course on testing at several depths. See [../SOURCES.md](../SOURCES.md).
