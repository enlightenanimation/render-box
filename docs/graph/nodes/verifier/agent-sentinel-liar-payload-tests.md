# Sentinel contract tests with lying and silent payloads

Verifier · `verifier:agent-sentinel-liar-payload-tests`

Test payloads that raise, assert-fail, print OK after failing, omit the sentinel or lie about success, run against the headless and socket runners to prove the exit code follows the real outcome.

- Source: https://github.com/jangtrinh/design-os-3d-blender/blob/0805b60822e51cf01a7ad76672dcf973db614c99/tests/execution/test_agent_runtime.py
- Also called: forged ok sentinel test, payload liar test

## Links

- part of [design-os-3d-blender](../repo/jangtrinh--design-os-3d-blender.md) (`repo:jangtrinh/design-os-3d-blender`): verifier:agent-sentinel-liar-payload-tests locator names 'jangtrinh design os 3d blender'
- verifies [Run bpy passes under an OK/FAIL sentinel with a numbers-first verify ladder](../method/run-bpy-passes-under-an-ok-fail-sentinel-with-a-numbers-first-verify-ladder.md) (`method:run-bpy-passes-under-an-ok-fail-sentinel-with-a-numbers-first-verify-ladder`): read in jangtrinh/design-os-3d-blender at 0805b60822e5: tests/execution/fixtures/fake_addon_socket_server.py, tests/execution/fixtures/fixture-agent-runtime-checks.py, tests/execution/fixtures/payload-argv-echo.py and 7 more
