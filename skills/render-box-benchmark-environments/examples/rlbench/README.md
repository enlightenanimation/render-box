# RLBench `open_drawer`, rebuilt on MuJoCo (written, not run)

RLBench's native form is closed: the scene is a binary CoppeliaSim `.ttm`, and both CoppeliaSim and RLBench's code are
non-commercial. So this is an *equivalent task*, specified from `rlbench/tasks/open_drawer.py` alone.

Calls, in order:
1. `cad.build` is optional here: the cabinet is boxes and capsules written straight into `env/scene.xml`. For a nicer
   handle, build it, run `mesh.collision`, and replace the capsule geoms with its hulls.
2. Stage `env/scene.xml` and a Menagerie Panda as `robot.xml` with its meshes.
3. `physics.run` with the three drawer joints started at 0 and at 0.22: `measures` penetration and limits; a drawer
   must stay shut under gravity (it does: slide axis is horizontal, with friction loss).
4. `physics.run` with 25 rows drawn from `env/reset.json` (by a short `sandbox.run` script, until the reset sampler
   exists) and 200 settle steps; keep `rows.npz` as `hidden/episodes.json`.
5. Expert: `physics.control` session, joint targets from inverse kinematics to the three waypoints in `task.json`.
   `# unverified:` no IK operation exists today; the script does damped least squares on `mj_jacSite` in `sandbox.run`,
   or waits for the controller layer.
6. `render ale export` with `hidden/success.json` and `hidden/verify.py`.

Covers: three variations, their nine instructions, the joint-threshold success condition (0.15 m), base rotation
bounds, four fixed cameras.
Leaves out: the exact cabinet dimensions and look, the spawn boundary's real size, the wrist camera, masks, the
motion-planned demonstration generator, and RLBench's action modes.

## Package form

`env/env.json`, `env/robot.json` and `env/observe.json` were added to complete the package: the arm is an input file, the controller is inverse kinematics in a script, and the observation keys follow RLBench's low-dimensional observation by name, with dimensions unverified.
