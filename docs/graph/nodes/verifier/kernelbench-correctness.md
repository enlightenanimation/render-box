# Numerical correctness plus speedup gate

Verifier · `verifier:kernelbench-correctness`

Runs generated kernel and reference on random inputs, requires matching outputs within tolerance, then times both; only correct candidates count toward speedup. Generalises to any code-written approximation of a reference.

- Source: https://github.com/ScalingIntelligence/KernelBench/blob/423217d9fda91e0c2d67e4a43bf62f96f6d104f1/src/kernelbench/eval.py
- Also called: correctness check, fast_p, reference comparison

## Linked from

- [KernelBench](../project/kernelbench.md) (`project:kernelbench`) uses this
