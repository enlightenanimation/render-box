# plan.motion

`plan.motion` plans and checks in one call, NumPy only, from a `render.plan.v1` problem:

- `grid`: A* for a wheeled robot, a vessel or an agent around box and circle obstacles inflated by its radius;
  `flow` makes the cost time through a current or wind (a current-aware route); several robots get prioritised
  space-time A* (multi-robot paths: no shared cell, no swap; `conflicts` is the check).
- `rrt_connect`: joint-space paths for an arm, two arms on one base (14 joints and more) or a `free` joint (an
  SE(3) body, the piano mover's case), collision-free at `resolution` with `clearance_min_m`; `goal_site` solves
  the goal by IK; `retime` times the path.
- `ik`: one pose, several sites at once, or `frames` of marker targets solved in turn (marker-to-skeleton IK and
  retargeting a captured motion onto a robot with `scale`); `workspace_samples` reports reach and singular share.
- `min_snap`: a flight through waypoints with thrust and tilt checks; `vehicle.run` flies the result as
  `trajectory`.
- `retime`: a shared trapezoid a segment within `vel_max` and `acc_max`; joints in one vector stay synchronised.

The robot is a chain of joints with spheres on each link. Cover thin parts with enough spheres, and check a
planned path in the real model with `physics.run` before trusting contact.

- `constraints` (with `ik` and `rrt_connect`): `hold` (two sites keep their start offset: two hands on one object, a
  closed loop), `coincide`, `on_circle` (a door handle about its hinge) and `on_line` (a drawer). Every node and edge
  is projected back with damped least squares; `constraint_error_max` is checked against `constraint_tol` (1e-4).
- `gait`: footsteps from a velocity command or a body path for a `biped` or `quadruped` (trot), footholds searched on
  a `terrain` heightmap within slope and step limits, and a centre-of-mass path from ZMP preview control (Kajita
  2003). Checks: ZMP margin inside the support polygon, ZMP error, step height. With `chain` and `feet_sites` it
  solves leg IK each tick and writes `out/policy.json` (`pd_targets`) for `physics.run` to track.
- `pattern`: a central pattern generator, coupled phase oscillators that lock to declared offsets from any start
  (trot, pace, a soft crawler's chamber wave, muscle excitations); the output is `out/policy.json`. It is open loop:
  a reflex that reacts to the ground needs a trained policy.
- `excavate`: bucket passes over a heightmap down to a target level, each at the depth that fills the bucket, with
  walls slumping to the angle of repose; check the passes in granular physics before trusting the fill.
- Mapping, localisation and lane extraction are `nav.map`; walls, doors, density and flow for crowds are `crowd.flow`.
