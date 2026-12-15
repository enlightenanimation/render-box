# NVIDIA/skills

Source repository · `repo:nvidia/skills`

NVIDIA catalogue of agent skills and plugins (vision training, synthetic data, DeepStream, Omniverse, Warp, GPU kernels, biology, networking); every skill ships an evals.json task set, often trigger queries, and a scanner baseline.

- Source: https://github.com/NVIDIA/skills
- Pinned at: 27b6f9cdf524edaaabdd6a35a7eba42aecd76421
- Licence: Apache-2.0
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: NVIDIA agent skills, NVIDIA verified plugins, SkillEvaluator, SkillSpector
- 'skillevaluator' also names, in rank order: `verifier:skill-with-and-without-ablation`, `verifier:skill-lift`

## Links

- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
- uses [Agent skill task evals (evals.json)](../verifier/agent-skill-task-evals.md) (`verifier:agent-skill-task-evals`): repo:nvidia/skills summary names 'evals json'
- uses [Golden retrieval regression set](../verifier/golden-retrieval-regression-set.md) (`verifier:golden-retrieval-regression-set`): verifier:golden-retrieval-regression-set locator names 'nvidia skills'
- uses [Harbor sandboxed agent task](../verifier/harbor-sandboxed-agent-task.md) (`verifier:harbor-sandboxed-agent-task`): verifier:harbor-sandboxed-agent-task locator names 'nvidia skills'
- uses [Reference target code eval](../verifier/reference-target-code-eval.md) (`verifier:reference-target-code-eval`): verifier:reference-target-code-eval locator names 'nvidia skills'
- uses [Skill trigger evals](../verifier/skill-trigger-evals.md) (`verifier:skill-trigger-evals`): verifier:skill-trigger-evals locator names 'nvidia skills'
- uses [Skill with-and-without ablation (SkillEvaluator Tier 3)](../verifier/skill-with-and-without-ablation.md) (`verifier:skill-with-and-without-ablation`): verifier:skill-with-and-without-ablation locator names 'nvidia skills'

## Linked from

- [Augment a fixed-camera video by tagging and swapping condition phrases in its caption](../method/augment-a-fixed-camera-video-by-tagging-swappable-caption-phrases.md) (`method:augment-a-fixed-camera-video-by-tagging-swappable-caption-phrases`) part of this
- [Autotune a kernel launch against its fixed-launch baseline](../method/autotune-a-kernel-launch-against-its-fixed-launch-baseline.md) (`method:autotune-a-kernel-launch-against-its-fixed-launch-baseline`) part of this
- [Capture an agent's purpose, boundaries and success as a durable file](../method/capture-an-agents-purpose-as-a-durable-ethos-file.md) (`method:capture-an-agents-purpose-as-a-durable-ethos-file`) part of this
- [Capture engine stills offscreen and verify the PNG before closing](../method/capture-engine-stills-offscreen-and-verify-the-png.md) (`method:capture-engine-stills-offscreen-and-verify-the-png`) part of this
- [Check a score gap is comparable and beyond noise before explaining it](../method/check-a-score-gap-is-comparable-and-beyond-noise-before-explaining-it.md) (`method:check-a-score-gap-is-comparable-and-beyond-noise-before-explaining-it`) part of this
- [Choose direct Newton or a shared-stage bridge for GPU physics](../method/choose-direct-newton-or-a-shared-stage-bridge.md) (`method:choose-direct-newton-or-a-shared-stage-bridge`) part of this
- [Choose physics engine, solver, integration and learning framework as separate decisions](../method/choose-physics-engine-solver-integration-and-learning-framework-separately.md) (`method:choose-physics-engine-solver-integration-and-learning-framework-separately`) part of this
- [Convert a CAD or source asset to simulation-ready USD](../method/convert-a-cad-asset-to-simulation-ready-usd.md) (`method:convert-a-cad-asset-to-simulation-ready-usd`) part of this
- [Debug differentiable simulation gradients by finite differences first](../method/debug-differentiable-simulation-gradients-by-finite-differences-first.md) (`method:debug-differentiable-simulation-gradients-by-finite-differences-first`) part of this
- [Evaluate a GPU port against the strongest incumbent baseline](../method/evaluate-a-gpu-port-against-the-strongest-incumbent-baseline.md) (`method:evaluate-a-gpu-port-against-the-strongest-incumbent-baseline`) part of this
- [Evaluate a hot path for a GPU kernel rewrite with exact gates](../method/evaluate-a-hot-path-for-a-gpu-rewrite-with-exact-gates.md) (`method:evaluate-a-hot-path-for-a-gpu-rewrite-with-exact-gates`) part of this
- [Extract video events as one metadata object then one events object](../method/extract-video-events-as-a-metadata-object-then-an-events-object.md) (`method:extract-video-events-as-a-metadata-object-then-an-events-object`) part of this
- [Gate an agent skill release by scan, ablation and signature](../method/gate-an-agent-skill-release-by-scan-ablate-and-sign.md) (`method:gate-an-agent-skill-release-by-scan-ablate-and-sign`) part of this
- [Grade recorded simulation episodes with a VLM, kept apart from simulator success](../method/grade-recorded-simulation-episodes-with-a-vlm-apart-from-sim-success.md) (`method:grade-recorded-simulation-episodes-with-a-vlm-apart-from-sim-success`) part of this
- [Hand off compiled render plans from an unattended trigger](../method/hand-off-compiled-render-plans-from-an-unattended-trigger.md) (`method:hand-off-compiled-render-plans-from-an-unattended-trigger`) part of this
- [Keep agent session memory on disk for resumption](../method/keep-agent-session-memory-on-disk-for-resumption.md) (`method:keep-agent-session-memory-on-disk-for-resumption`) part of this
- [Paint masked synthetic defects into clean images with a fine-tuned diffusion model](../method/paint-masked-synthetic-defects-with-a-fine-tuned-diffusion-model.md) (`method:paint-masked-synthetic-defects-with-a-fine-tuned-diffusion-model`) part of this
- [Port a GPU kernel between tile DSLs from paired examples](../method/port-a-gpu-kernel-between-tile-dsls-from-paired-examples.md) (`method:port-a-gpu-kernel-between-tile-dsls-from-paired-examples`) part of this
- [Probe for a structured tool, fall back to the manual chain, and report which path was used](../method/probe-a-structured-tool-then-fall-back-and-report-the-path.md) (`method:probe-a-structured-tool-then-fall-back-and-report-the-path`) part of this
- [Profile per-task reward spread before choosing RL tasks](../method/profile-per-task-reward-spread-before-choosing-rl-tasks.md) (`method:profile-per-task-reward-spread-before-choosing-rl-tasks`) part of this
- [Route agent jobs through a four-verb platform contract](../method/route-agent-jobs-through-a-four-verb-platform-contract.md) (`method:route-agent-jobs-through-a-four-verb-platform-contract`) part of this
- [Route requests to a skill catalogue by a relevance gate](../method/route-requests-to-a-skill-catalog-by-relevance-gate.md) (`method:route-requests-to-a-skill-catalog-by-relevance-gate`) part of this
- [Run a data-centric improvement loop as a disk-backed state machine](../method/run-a-data-centric-improvement-loop-as-a-disk-state-machine.md) (`method:run-a-data-centric-improvement-loop-as-a-disk-state-machine`) part of this
- [Run a staged agent workflow as fresh sessions from stage cards](../method/run-a-staged-agent-workflow-as-fresh-sessions-from-stage-cards.md) (`method:run-a-staged-agent-workflow-as-fresh-sessions-from-stage-cards`) part of this
- [Search solver strategies for one problem family in an autonomous research loop](../method/search-solver-strategies-in-an-autonomous-research-loop.md) (`method:search-solver-strategies-in-an-autonomous-research-loop`) part of this
- [Trace a Pareto frontier with repeated single-objective solves](../method/trace-a-pareto-frontier-with-repeated-single-objective-solves.md) (`method:trace-a-pareto-frontier-with-repeated-single-objective-solves`) part of this
- [Validate a distilled or ported generator against its reference at widening scope](../method/validate-a-distilled-generator-against-its-reference-at-widening-scope.md) (`method:validate-a-distilled-generator-against-its-reference-at-widening-scope`) part of this
- [Write evidence-first captioning and VQA prompts](../method/write-evidence-first-captioning-prompts.md) (`method:write-evidence-first-captioning-prompts`) part of this
- [Agent skill task evals (evals.json)](../verifier/agent-skill-task-evals.md) (`verifier:agent-skill-task-evals`) part of this
- [Golden retrieval regression set](../verifier/golden-retrieval-regression-set.md) (`verifier:golden-retrieval-regression-set`) part of this
- [Harbor agent task (instruction plus task.toml)](../verifier/harbor-agent-task.md) (`verifier:harbor-agent-task`) part of this
- [Harbor sandboxed agent task](../verifier/harbor-sandboxed-agent-task.md) (`verifier:harbor-sandboxed-agent-task`) part of this
- [Reference target code eval](../verifier/reference-target-code-eval.md) (`verifier:reference-target-code-eval`) part of this
- [Skill Lift (with-skill minus baseline)](../verifier/skill-lift.md) (`verifier:skill-lift`) part of this
- [Skill lift: tiered evaluation of an agent skill](../verifier/skill-lift-with-and-without-the-skill.md) (`verifier:skill-lift-with-and-without-the-skill`) part of this
- [Skill routing and behaviour eval cases](../verifier/skill-routing-eval-cases.md) (`verifier:skill-routing-eval-cases`) part of this
- [Skill trigger evals](../verifier/skill-trigger-evals.md) (`verifier:skill-trigger-evals`) part of this
- [Skill with-and-without ablation (SkillEvaluator Tier 3)](../verifier/skill-with-and-without-ablation.md) (`verifier:skill-with-and-without-ablation`) part of this
- [SSIM against a same-size baseline screenshot](../verifier/ssim-matched-resolution-screenshot.md) (`verifier:ssim-matched-resolution-screenshot`) part of this
