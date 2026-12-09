# Backend op parity against CPU reference

Verifier · `verifier:backend-op-parity-against-cpu-reference`

Runs every tensor op on an accelerator backend and the CPU reference with the same inputs and fails when the normalised error exceeds a bound.

- Source: https://github.com/ggml-org/llama.cpp/blob/0a59041a37667478c8dd35f5b37ed264455372ef/tests/test-backend-ops.cpp
- Also called: test-backend-ops

## Links

- part of [llama.cpp](../repo/ggml-org--llama.cpp.md) (`repo:ggml-org/llama.cpp`): read in ggml-org/llama.cpp at 0a59041a3766: tests/.gitignore, tests/CMakeLists.txt, tests/gguf-model-data.cpp and 7 more
