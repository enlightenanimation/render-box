# h3-hip md5 regression gate

Verifier · `verifier:h3-hip-md5-regression-gate`

Per-GPU-ISA regression gate for a HIP port of H3 video inference: a fixed seed and prompt run must reproduce a recorded output md5, for both CLI and serve mode, plus kernel and DiT benches.

- Source: https://github.com/alexhegit/h3-hip.c
- Also called: h3 amd regression

## Links

- part of [h3-hip.c](../repo/alexhegit--h3-hip.c.md) (`repo:alexhegit/h3-hip.c`)
- verifies [MiniMax H3](../model/minimax-h3.md) (`model:minimax-h3`)
