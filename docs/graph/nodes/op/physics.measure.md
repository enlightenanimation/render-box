# physics.measure

Render Box operation · `op:physics.measure`

Measures a physics.batch or physics.run result again (its out/rows.npz as trace, with the same model) without stepping it: other measures, or another body.

- Source: ops.py (OPS['physics.measure'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: physics checks, physics.measure, simulation stability, 物理验证

## Guidance

Measures a physics.batch or physics.run result again (its out/rows.npz as trace, with the same model) without stepping it: other measures, or another body. Each sampled state is replayed in MuJoCo C. measures: upright (start, final and lowest centre-of-mass height, final tilt, fallen, upright), displacement (end minus start, horizontal distance, path length), energy (potential plus kinetic, drift and largest deviation as a share of the start), penetration (deepest contact and its time), contacts (one event a contact pair begins: time, the two bodies and geoms, normal force, impulse over one step, point; at most 64 a row; for sound, sample with stride 1), strain (a flex model's cloth or rope: each edge's length over its rest length, largest and 95th percentile), limits and speed (physics.run's). report.json's stability judges every row against the measures asked, and frames, frame_row, cameras, frame_size and frame_renderer render verification frames into out/frames/, all as physics.run does, as does export_row with its caches. Writes out/measures.json and out/report.json. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. Best for re-measuring a run without stepping. Not for stepping a model: use physics.run.

## Choice

- Best for: re-measuring a run without stepping
- Not for: stepping a model
- Instead: `physics.run`
- Costs: cpu on cpu, start 45.0 s, 5.0 s per call (estimate)
- Limits: at most 64 a row; wall 900 s
- Evidence (best_for, row): ops.py OPS['physics.measure'] guidance
- Evidence (costs, estimate): design estimate: MuJoCo C's kinematics, or its forward pass for energy, penetration and contacts, at each sampled state
- Evidence (limits, row): ops.py OPS['physics.measure'] params and guidance
- Evidence (instead, row): ops.py OPS['physics.run'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row physics.measure: writes out/measures.json
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row physics.measure: its guidance names mujoco

## Linked from

- [render-box-benchmark-task-with-verifier](../skill/render-box-benchmark-task-with-verifier.md) (`skill:render-box-benchmark-task-with-verifier`) uses this
- [render-box-course-lab-and-tutorial](../skill/render-box-course-lab-and-tutorial.md) (`skill:render-box-course-lab-and-tutorial`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-demonstration-generation](../skill/render-box-demonstration-generation.md) (`skill:render-box-demonstration-generation`) uses this
- [render-box-engineering-report-with-plots](../skill/render-box-engineering-report-with-plots.md) (`skill:render-box-engineering-report-with-plots`) uses this
- [render-box-explainer-film-of-a-simulation](../skill/render-box-explainer-film-of-a-simulation.md) (`skill:render-box-explainer-film-of-a-simulation`) uses this
- [render-box-failure-and-stress-test](../skill/render-box-failure-and-stress-test.md) (`skill:render-box-failure-and-stress-test`) uses this
- [render-box-game-or-toy-physics-prototype](../skill/render-box-game-or-toy-physics-prototype.md) (`skill:render-box-game-or-toy-physics-prototype`) uses this
- [render-box-hardware-design-check](../skill/render-box-hardware-design-check.md) (`skill:render-box-hardware-design-check`) uses this
- [render-box-imitation-learning-and-small-vision-language-action-policies](../skill/render-box-imitation-learning-and-small-vision-language-action-policies.md) (`skill:render-box-imitation-learning-and-small-vision-language-action-policies`) uses this
- [render-box-imitation-learning-from-demonstrations](../skill/render-box-imitation-learning-from-demonstrations.md) (`skill:render-box-imitation-learning-from-demonstrations`) uses this
- [render-box-mapping-localisation-and-navigation](../skill/render-box-mapping-localisation-and-navigation.md) (`skill:render-box-mapping-localisation-and-navigation`) uses this
- [render-box-motion-planning-and-inverse-kinematics](../skill/render-box-motion-planning-and-inverse-kinematics.md) (`skill:render-box-motion-planning-and-inverse-kinematics`) uses this
- [render-box-parameter-sweep-and-design-optimisation](../skill/render-box-parameter-sweep-and-design-optimisation.md) (`skill:render-box-parameter-sweep-and-design-optimisation`) uses this
- [render-box-parameter-sweep-robustness-and-design-optimisation](../skill/render-box-parameter-sweep-robustness-and-design-optimisation.md) (`skill:render-box-parameter-sweep-robustness-and-design-optimisation`) uses this
- [render-box-policy-or-controller-evaluation](../skill/render-box-policy-or-controller-evaluation.md) (`skill:render-box-policy-or-controller-evaluation`) uses this
- [render-box-real-to-sim-reconstruction](../skill/render-box-real-to-sim-reconstruction.md) (`skill:render-box-real-to-sim-reconstruction`) uses this
- [render-box-real-to-sim-reconstruction-and-scene-capture](../skill/render-box-real-to-sim-reconstruction-and-scene-capture.md) (`skill:render-box-real-to-sim-reconstruction-and-scene-capture`) uses this
- [render-box-reinforcement-learning-policy](../skill/render-box-reinforcement-learning-policy.md) (`skill:render-box-reinforcement-learning-policy`) uses this
- [render-box-robot-or-mechanism-model](../skill/render-box-robot-or-mechanism-model.md) (`skill:render-box-robot-or-mechanism-model`) uses this
- [render-box-robotics-export](../skill/render-box-robotics-export.md) (`skill:render-box-robotics-export`) uses this
- [render-box-ros-2-and-robot-software-integration](../skill/render-box-ros-2-and-robot-software-integration.md) (`skill:render-box-ros-2-and-robot-software-integration`) uses this
- [render-box-scene-and-task-environment](../skill/render-box-scene-and-task-environment.md) (`skill:render-box-scene-and-task-environment`) uses this
- [render-box-scripted-controller-and-trajectory](../skill/render-box-scripted-controller-and-trajectory.md) (`skill:render-box-scripted-controller-and-trajectory`) uses this
- [render-box-sensor-simulation](../skill/render-box-sensor-simulation.md) (`skill:render-box-sensor-simulation`) uses this
- [render-box-sim-ready-asset-preparation](../skill/render-box-sim-ready-asset-preparation.md) (`skill:render-box-sim-ready-asset-preparation`) uses this
- [render-box-sim-to-real-preparation](../skill/render-box-sim-to-real-preparation.md) (`skill:render-box-sim-to-real-preparation`) uses this
- [render-box-simulation-study](../skill/render-box-simulation-study.md) (`skill:render-box-simulation-study`) uses this
- [render-box-single-simulation-study](../skill/render-box-single-simulation-study.md) (`skill:render-box-single-simulation-study`) uses this
- [render-box-synthetic-dataset-with-labels](../skill/render-box-synthetic-dataset-with-labels.md) (`skill:render-box-synthetic-dataset-with-labels`) uses this
- [render-box-teleoperation-and-demonstration-data](../skill/render-box-teleoperation-and-demonstration-data.md) (`skill:render-box-teleoperation-and-demonstration-data`) uses this
- [render-box-validation-against-experiment-or-theory](../skill/render-box-validation-against-experiment-or-theory.md) (`skill:render-box-validation-against-experiment-or-theory`) uses this
- [Abstract 3D motion design](../style/abstract-3d-motion-design.md) (`style:abstract-3d-motion-design`) uses this
- [Dexterous hand](../system/dexterous-hand.md) (`system:dexterous-hand`) uses this
- [Factory cell, conveyor and warehouse](../system/factory-cell-conveyor-and-warehouse.md) (`system:factory-cell-conveyor-and-warehouse`) uses this
- [Fracture and destruction](../system/fracture-and-destruction.md) (`system:fracture-and-destruction`) uses this
- [Human body and biomechanics](../system/human-body-and-biomechanics.md) (`system:human-body-and-biomechanics`) uses this
- [Rigid bodies and contact](../system/rigid-bodies-and-contact.md) (`system:rigid-bodies-and-contact`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuJoCo forward computation without integration](https://mujoco.readthedocs.io/en/stable/APIreference/APIfunctions.html) · Reviewed 2026-12-12 · physics.measure takes the same model and a saved rows.npz as trace. Select measures and set penetration_tolerance or limit_tolerance for a new analysis of recorded states.
  **Limit** · Kinematics or forward computation recovers quantities at stored samples. Contact events between samples cannot be reconstructed by changing thresholds.
