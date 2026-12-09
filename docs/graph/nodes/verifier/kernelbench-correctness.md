# Numerical correctness plus speedup gate

Verifier · `verifier:kernelbench-correctness`

Runs generated kernel and reference on random inputs, requires matching outputs within tolerance, then times both; only correct candidates count toward speedup. Generalises to any code-written approximation of a reference.

- Source: https://github.com/ScalingIntelligence/KernelBench
- Also called: correctness check, fast_p, reference comparison

## Linked from

- [Autotune a kernel launch against its fixed-launch baseline](../method/autotune-a-kernel-launch-against-its-fixed-launch-baseline.md) (`method:autotune-a-kernel-launch-against-its-fixed-launch-baseline`) uses this
- [Evaluate a hot path for a GPU kernel rewrite with exact gates](../method/evaluate-a-hot-path-for-a-gpu-rewrite-with-exact-gates.md) (`method:evaluate-a-hot-path-for-a-gpu-rewrite-with-exact-gates`) alternative to this
- [Port a GPU kernel between tile DSLs from paired examples](../method/port-a-gpu-kernel-between-tile-dsls-from-paired-examples.md) (`method:port-a-gpu-kernel-between-tile-dsls-from-paired-examples`) uses this
- [KernelBench](../project/kernelbench.md) (`project:kernelbench`) uses this
