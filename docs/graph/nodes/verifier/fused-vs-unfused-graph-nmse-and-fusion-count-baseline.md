# Fused vs unfused graph NMSE and fusion-count baseline

Verifier · `verifier:fused-vs-unfused-graph-nmse-and-fusion-count-baseline`

Per-device baseline of how often each kernel fusion fires per graph run, plus a numeric check that fused output matches unfused within NMSE 1e-4; NMSE failures are bugs, never re-recorded.

- Source: https://github.com/ggml-org/llama.cpp/blob/0a59041a37667478c8dd35f5b37ed264455372ef/tests/test-fusion.cpp
- Also called: fusion baseline, test-fusion

## Links

- part of [llama.cpp](../repo/ggml-org--llama.cpp.md) (`repo:ggml-org/llama.cpp`): read in ggml-org/llama.cpp at 0a59041a3766: tests/fusion/MTL.csv, tests/fusion/README.md
