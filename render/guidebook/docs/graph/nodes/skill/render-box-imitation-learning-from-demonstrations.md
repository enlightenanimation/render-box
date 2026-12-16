# render-box-imitation-learning-from-demonstrations

Render Box skill · `skill:render-box-imitation-learning-from-demonstrations`

Train a policy that repeats a demonstrated skill from camera images and joint state, and measure its success rate: pick and place, insertion, bimanual transfer, opening a drawer. Use it for "train a policy from these 50 episodes", "clone this pick-and-place". Not for making the demonstrations, a task with a clear reward and no demonstrations, or fine-tuning a multi-gigabyte robot model.

- Source: skills/render-box-imitation-learning-from-demonstrations/SKILL.md

## Links

- uses [dataset.read](../op/dataset.read.md) (`op:dataset.read`): skills/render-box-imitation-learning-from-demonstrations/SKILL.md:104 names dataset.read
- uses [dataset.render](../op/dataset.render.md) (`op:dataset.render`): skills/render-box-imitation-learning-from-demonstrations/SKILL.md:105 names dataset.render
- uses [env.rollout](../op/env.rollout.md) (`op:env.rollout`): skills/render-box-imitation-learning-from-demonstrations/SKILL.md:48 names env.rollout
- uses [image.sheet](../op/image.sheet.md) (`op:image.sheet`): skills/render-box-imitation-learning-from-demonstrations/SKILL.md:43 names image.sheet
- uses [physics.control](../op/physics.control.md) (`op:physics.control`): skills/render-box-imitation-learning-from-demonstrations/SKILL.md:46 names physics.control
- uses [physics.measure](../op/physics.measure.md) (`op:physics.measure`): skills/render-box-imitation-learning-from-demonstrations/SKILL.md:53 names physics.measure
- uses [physics.run](../op/physics.run.md) (`op:physics.run`): skills/render-box-imitation-learning-from-demonstrations/SKILL.md:45 names physics.run
- uses [policy.chunks](../op/policy.chunks.md) (`op:policy.chunks`): skills/render-box-imitation-learning-from-demonstrations/SKILL.md:105 names policy.chunks
- uses [policy.train](../op/policy.train.md) (`op:policy.train`): skills/render-box-imitation-learning-from-demonstrations/SKILL.md:47 names policy.train
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-imitation-learning-from-demonstrations/SKILL.md:42 names sandbox.run
