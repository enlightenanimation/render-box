# Harbor sandboxed agent task

Verifier · `verifier:harbor-sandboxed-agent-task`

A task folder holding instruction.md, an environment Dockerfile with inputs, and task.toml setting agent and verifier timeouts, CPU/memory limits, artifacts to collect and verifier commands whose exit code grades the run.

- Source: https://github.com/NVIDIA/skills/blob/506c82413bc353c275d04dd4688d7f9ea2c242a4/plugins/nvidia-bionemo/skills/cuequivariance-torch/evals/harbor/torch-001/task.toml
- Also called: Harbor, containerized agent task, dataset.toml, task.toml, terminal agent benchmark task
- 'harbor' also names, in rank order: `verifier:harbor-agent-task`
- 'task toml' also names, in rank order: `verifier:harbor-agent-task`

## Links

- alternative to [Agent skill task evals (evals.json)](agent-skill-task-evals.md) (`verifier:agent-skill-task-evals`): Harbor grades by commands run in a container; evals.json grades transcripts against assertions
- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): verifier:harbor-sandboxed-agent-task locator names 'nvidia skills'

## Linked from

- [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`) uses this
