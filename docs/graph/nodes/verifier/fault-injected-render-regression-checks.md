# Fault-injected render regression checks (PASS/MISS per case)

Verifier · `verifier:fault-injected-render-regression-checks`

Per-fault bench scripts render small cases with a fault injected by env var (black frame, missing image, unsaid caption phrase, encode, purity, CSS paint) and require the render to redraw, refuse with a reason or warn; SSIM vs the plain render; prints PASS or MISS and exits 1 on any miss.

- Source: shinyobjectz/raea sdk/raea/bench/black-frame/check.sh; sdk/raea/bench/phrases/check.sh
- Also called: black frame check, check.sh bench, render must notice, silent gpu fault

## Links

- part of [raea](../repo/shinyobjectz--raea.md) (`repo:shinyobjectz/raea`)
- verifies [Run an agent render loop with each step marked headless or not](../method/run-an-agent-render-loop-with-marked-headless-steps.md) (`method:run-an-agent-render-loop-with-marked-headless-steps`)
