# Harbor sandboxed agent task

Verifier · `verifier:harbor-sandboxed-agent-task`

A task folder holding instruction.md, an environment Dockerfile with inputs, and task.toml setting agent and verifier timeouts, CPU/memory limits, artifacts to collect and verifier commands whose exit code grades the run.

- Source: https://github.com/NVIDIA/skills/tree/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/bionemo-cuequivariance-torch/evals/harbor/
- Also called: Harbor, containerized agent task, dataset.toml, task.toml, terminal agent benchmark task

## Links

- alternative to [Agent skill task evals (evals.json)](agent-skill-task-evals.md) (`verifier:agent-skill-task-evals`): Harbor grades by commands run in a container; evals.json grades transcripts against assertions
- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`)

## Linked from

- [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`) uses this
