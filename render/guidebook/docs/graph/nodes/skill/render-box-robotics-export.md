# render-box-robotics-export

Render Box skill · `skill:render-box-robotics-export`

Package a finished Render Box world (a Real2Sim scene, robot model or hardware design) as an ALE robotics task folder, with the agent-visible files apart from the verifier's ground truth and hidden instances from forks, then lint it. Use when a world is ready to become a benchmark task.

- Source: skills/render-box-robotics-export/SKILL.md

## Links

- uses [env.rollout](../op/env.rollout.md) (`op:env.rollout`): skills/render-box-robotics-export/SKILL.md:92 names env.rollout
- uses [physics.measure](../op/physics.measure.md) (`op:physics.measure`): skills/render-box-robotics-export/SKILL.md:14 names physics.measure
- uses [physics.run](../op/physics.run.md) (`op:physics.run`): skills/render-box-robotics-export/SKILL.md:51 names physics.run
- uses [policy.train](../op/policy.train.md) (`op:policy.train`): skills/render-box-robotics-export/SKILL.md:97 names policy.train
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-robotics-export/SKILL.md:66 names sandbox.run
- uses [cmeel-assimp](../tool/cmeel-assimp.md) (`tool:cmeel-assimp`): skills/render-box-robotics-export/SKILL.md:132 names cmeel-assimp
- uses [cmeel-boost](../tool/cmeel-boost.md) (`tool:cmeel-boost`): skills/render-box-robotics-export/SKILL.md:132 names cmeel-boost
- uses [cmeel-octomap](../tool/cmeel-octomap.md) (`tool:cmeel-octomap`): skills/render-box-robotics-export/SKILL.md:132 names cmeel-octomap
- uses [cmeel-qhull](../tool/cmeel-qhull.md) (`tool:cmeel-qhull`): skills/render-box-robotics-export/SKILL.md:132 names cmeel-qhull
- uses [cmeel-urdfdom](../tool/cmeel-urdfdom.md) (`tool:cmeel-urdfdom`): skills/render-box-robotics-export/SKILL.md:132 names cmeel-urdfdom
- uses [coal](../tool/coal.md) (`tool:coal`): skills/render-box-robotics-export/SKILL.md:132 names coal
- uses [eigenpy](../tool/eigenpy.md) (`tool:eigenpy`): skills/render-box-robotics-export/SKILL.md:132 names eigenpy
- uses [gymnasium](../tool/gymnasium.md) (`tool:gymnasium`): skills/render-box-robotics-export/SKILL.md:81 names gymnasium
- uses [libpinocchio](../tool/libpinocchio.md) (`tool:libpinocchio`): skills/render-box-robotics-export/SKILL.md:132 names libpinocchio
- uses [lxml](../tool/lxml.md) (`tool:lxml`): skills/render-box-robotics-export/SKILL.md:130 names lxml
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): skills/render-box-robotics-export/SKILL.md:79 names mujoco
- uses [numpy](../tool/numpy.md) (`tool:numpy`): skills/render-box-robotics-export/contact_depth.md:10 names numpy
- uses [pin](../tool/pin.md) (`tool:pin`): skills/render-box-robotics-export/SKILL.md:71 names pin
- uses [python](../tool/python.md) (`tool:python`): skills/render-box-robotics-export/SKILL.md:124 names python3
- uses [pyyaml](../tool/pyyaml.md) (`tool:pyyaml`): skills/render-box-robotics-export/SKILL.md:130 names pyyaml
- uses [tomlkit](../tool/tomlkit.md) (`tool:tomlkit`): skills/render-box-robotics-export/SKILL.md:130 names tomlkit
- uses [yourdfpy](../tool/yourdfpy.md) (`tool:yourdfpy`): skills/render-box-robotics-export/SKILL.md:130 names yourdfpy
