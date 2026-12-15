# Soft bodies, liquids, granular material, waves and touch

MuJoCo has no garment cloth, no liquid and no sand. Four CPU operations cover them, each with its own measures
and verdict, all reading one `render.media_scene.v1` scene file:

| Medium | Operation | Judge it by |
|---|---|---|
| Cloth sheet or rope (drape, flag, rope swing, a grip dragging a towel) | `cloth.sim` | `strain_max` under `stretch_limit`, `penetration_max_m`, `self_hits` 0, `settled` |
| Water, honey, sand, powder in a 2D container with gates, inflow, drains and floating discs | `particles.cpu` | `mass_balanced`, `density_error_mean` (liquid), `repose_angle_deg` (granular), `front_x`, `outflow` |
| Ripples, sound or light: slits, lenses, barriers | `waves.solve` | `fringe_error` against wavelength x L / d, `arrival_s` at probes, `stable` |
| A fingertip or gripper pad | `tactile.patch` | `force_error_max`, `cop_error_max_m`, `saturated_share` |
| Captured terrain or obstacles (a point cloud) | `points.grid` | `holes_left` 0, `reference_rms_m` on a level patch, `boxes` |

Mechanisms, soft ground and actuators read their own files:

| Question | Operation | Judge it by |
|---|---|---|
| A CAD assembly with closed loops (four-bar, parallel gripper, linkage leg) as MJCF | `assembly.mjcf` | `cad_closure_m`, `max_closure_m` on a `drive` sweep, `mobility` as designed |
| A track or wheel on sand, loam, clay or snow; ruts as terrain | `terrain.track` | `sinkage_m` under `clearance_m`, `peak_pull_n`, `mobile`, `closed_form_error` |
| Actuator delay, gains and friction from several logs; tendon coupling ratios | `fit.actuator` | `train_rms`, `holdout_rms` on logs left out, coupling `rms` |
| Joint references for coupled joints or closed chains | `ik.coupled` | `max_error_m`, `coupling_error` 0, `at_limit_end` |

1. Write the scene by hand: metres, the cloth's pins or the particles' blocks, obstacles, sources.
2. Run one row at default settings and read `failed` in `out/measures.json` before changing anything.
3. A study: `vary` one parameter over `values` (friction, viscosity, compliance, wave speed). A timestep study is
   three calls at `dt`, `dt/2` and `dt/4`.
4. Matching a measurement: `fit` one parameter within `bounds` to a `render.media_target.v1` file
   (`{"measures": {"repose_angle_deg": 31}}`; for `cloth.sim` also captured marker positions,
   `{"points": {"143": [0.1, 0.2, 0.3]}}`); `out/fit.json` lists every value tried.
5. Pictures: `cloth.sim`'s `export_row` writes a mesh and tracks for Blender; `waves.solve`'s `frames` writes
   PNG frames for `media.concat`; `particles.cpu` positions in `out/rows.npz` plot with `sandbox.run`.

Say what each one is not: `particles.cpu` and `waves.solve` are 2D, `cloth.sim` has no seams, `tactile.patch`
senses no shear.
