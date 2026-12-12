# Fault-injected render regression checks (PASS/MISS per case)

Verifier · `verifier:fault-injected-render-regression-checks`

Per-fault bench scripts render small cases with a fault injected by env var (black frame, missing image, unsaid caption phrase, encode, purity, CSS paint) and require the render to redraw, refuse with a reason or warn; SSIM vs the plain render; prints PASS or MISS and exits 1 on any miss.

- Source: https://github.com/shinyobjectz/raea/blob/f6473d1fadc1a9f1b37af547c422da5695ad59ec/sdk/raea/bench/black-frame/check.sh
- Also called: black frame check, check.sh bench, render must notice, silent gpu fault

## Links

- part of [raea](../repo/shinyobjectz--raea.md) (`repo:shinyobjectz/raea`): verifier:fault-injected-render-regression-checks locator names 'shinyobjectz raea'
- verifies [Run an agent render loop with each step marked headless or not](../method/run-an-agent-render-loop-with-marked-headless-steps.md) (`method:run-an-agent-render-loop-with-marked-headless-steps`): read in shinyobjectz/raea at 3ad8c2cd855c: bench/l2-skip.txt, bench/scoreboard.sh
