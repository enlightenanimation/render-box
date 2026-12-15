# Example: one CARLA Leaderboard route as a Render Box environment package (scenario and scorer only)

Source read: `data/routes_devtest.xml` and `leaderboard/utils/statistics_manager.py` (carla-simulator/leaderboard,
MIT). Written, not run. Lines we could not confirm are marked `unverified`. The anatomy's verdict stands:
**needs an engine**.

## Calls, in order (operations that exist today)

1. `world_create {files: [env/env.json, env/route.xml, env/sensors.json, env/task.json, hidden/success.json,
   hidden/eval.json, hidden/score.py]}`: the scenario is stored and versioned like any other world.
2. `sandbox.run`: a script parses `env/route.xml` (xml.etree), checks every scenario's trigger point lies
   within a few metres of the waypoint polyline, and draws the route top-down with matplotlib.
3. `sandbox.run`: `hidden/score.py` on three hand-written event lists (a clean run: 100; one vehicle collision
   at full completion: 58.8; a red light and a stop sign at 80 %: 48.5) to prove the arithmetic.
4. Not possible today: driving the route. It needs a CARLA server (a GPU machine with Unreal Engine and the
   town's content), the leaderboard evaluator and the agent's Docker image.

## Covers

The route file as the benchmark reads it (town, weather keyframes along the route, waypoints, scenario types
with trigger points and parameters), the sensor declaration's shape, and the driving score: route completion
times the infraction penalty with the published penalty values.

## Leaves out

The simulator, the town, traffic and pedestrians, the 38 scenario types' behaviour (ScenarioRunner's
py_trees), the agent interface at run time, the sensor limits check, the map track, and the hidden test routes.

## What this taught the package form

- For engine-bound suites the useful package is **the scenario as data plus the scorer over a recorded log**:
  an agent can author and check routes, and score logs produced elsewhere. `eval.json` gets `needs_engine`.
- CARLA now publishes its own agent skills (`carla-simulator/carla-agentic-tools`: create a route, run the
  evaluator, write and package an agent, read `results.json`): those are the instructions to port the day a
  CARLA machine exists.
- Scores that are a product with a `1 / (1 + sum)` penalty need no new predicate form; they are verifier code.

## Package form

CARLA is not carried, so nothing in this package is stepped. `env/scene.xml` is a stand-in (a plane and a box for the ego vehicle); `env/robot.json`, `env/reset.json` and `env/observe.json` restate the route file and sensor list in the package's words; `hidden/verify.py` turns a recorded event list into the driving score with `hidden/score.py`.
