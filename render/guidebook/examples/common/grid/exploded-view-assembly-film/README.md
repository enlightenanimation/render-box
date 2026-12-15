# Exploded view assembly film

The smallest version of skill `render-box-exploded-view-assembly-film`, as a source-only world.

1. Send `sandbox.run {runtime: "python", entry: "src/take.py"} (it calls `mesh.explode`'s worker in place)`.
2. Judge it as the skill's Judge line says.

Run on the Mac for build 20 through the skill's judge: every part moved, frame 1 at the assembled pose, no overlap at the end or in any of 48 frames, first against last changed 0.066. A first take with stagger 0.3 overlapped in frames 10 to 17 and failed.
