# PrevisWorld agentic V2V judge

Verifier · `verifier:previsworld-agentic-v2v-judge`

One tool-using VLM session per generated video scores 11 fidelity dimensions (layout, camera, shots, trajectory, events, consistency...) against the clay blockout, with frame/window/region tools, fixed image and frame budgets and anchored 1-5 half-point scores.

- Source: https://github.com/PrevisWorld/PrevisWorld/tree/af2eab3a96323b21496e72285002ad608291afa0/video/agentic
- Also called: R1-R7 proxy fidelity, V2V fidelity rubric, blockout-conditioned video judge

## Links

- part of [PrevisWorld](../repo/previsworld--previsworld.md) (`repo:previsworld/previsworld`)
- uses [Vision-language model judge](vlm-judge.md) (`verifier:vlm-judge`)
- verifies [MP4](../format/mp4.md) (`format:mp4`)
