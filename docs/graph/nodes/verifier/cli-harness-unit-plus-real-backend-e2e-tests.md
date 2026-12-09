# CLI harness tests: synthetic unit tier plus real-backend e2e tier

Verifier · `verifier:cli-harness-unit-plus-real-backend-e2e-tests`

Two-tier test plan for each app harness: many unit tests on in-memory project state (no app needed) and e2e tests that generate the native script, run the real app and check the produced files.

- Source: https://github.com/HKUDS/CLI-Anything/blob/34f519533bc175d2fe287ab8316b0dd99bb9cc43/cli-anything-plugin/HARNESS.md
- Also called: TEST.md, harness tests, test_full_e2e

## Links

- part of [CLI-Anything](../repo/hkuds--cli-anything.md) (`repo:hkuds/cli-anything`): verifier:cli-harness-unit-plus-real-backend-e2e-tests locator names 'hkuds cli anything'
- verifies [Wrap a GUI application as an agent-native CLI harness](../method/wrap-a-gui-app-as-an-agent-native-cli-harness.md) (`method:wrap-a-gui-app-as-an-agent-native-cli-harness`): verifier:cli-harness-unit-plus-real-backend-e2e-tests summary names 'app harness'
