# motion.spring

Render Box operation · `op:motion.spring`

Follow-through for capes, straps, skirts, tails, hair and ears: chains of fixed-length links that hang from an anchor the animation moves, lag when it starts, swing past when it stops and settle.

- Source: ops.py (OPS['motion.spring'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: motion.spring, 弹簧跟随动画

## Guidance

Follow-through for capes, straps, skirts, tails, hair and ears: chains of fixed-length links that hang from an anchor the animation moves, lag when it starts, swing past when it stops and settle. chains names a render.spring_chains.v1 JSON file, in screen pixels with y down: fps, frames (up to 7200), gravity ([0, 980] by default; at 400 px a metre real gravity is 3924), warmup seconds before frame 0 (default 1, so the chain starts settled), and 1 to 32 chains {id, anchor [[f, x, y] or [f, x, y, rot]], links [length, ...] (1 to 16), rest_angle or rest (degrees clockwise from pointing right: 90 hangs down), stiffness (0 a rope to 1; 0.1 by default), damping (0 to 1, 0.6 by default), parts? (one puppet part a link)}. Anchor keys are linear between frames; rot turns the rest pose with the body. Writes out/spring.json (every node and link angle each frame, the tip's largest lag, stretch_px, which is 0, and settled) and, for chains that name parts, out/spring.curves.jsonl: rot rows puppet.render takes as curves, each part the child of the one before. The same file gives the same motion. It knows no collisions: for cloth that wraps a body use cloth.drape. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for 2D/curve follow-through chains. Not for baked 3D spring bones: use rig.spring.

## Choice

- Best for: 2D/curve follow-through chains
- Not for: baked 3D spring bones
- Instead: `rig.spring`
- Costs: cpu on cpu, start 45.0 s, 3 s per call (estimate)
- Limits: fps, frames (up to 7200), gravity ([0, 980] by default; at 400 px a metre real gravity is 3924), warmup seconds before frame 0 (default 1, so the chain starts settled), and 1 to 32 chains {id, anc; ] (1 to 16), rest_angle or rest (degrees clockwise from pointing right; wall 600 s
- Evidence (best_for, row): ops.py OPS['motion.spring'] guidance
- Evidence (costs, estimate): design estimate, not a live call: eight numpy steps a frame for each chain
- Evidence (limits, row): ops.py OPS['motion.spring'] params and guidance
- Evidence (instead, row): ops.py OPS['rig.spring'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Linked from

- [render-box-rigged-character-and-motion-cycle](../skill/render-box-rigged-character-and-motion-cycle.md) (`skill:render-box-rigged-character-and-motion-cycle`) uses this
- [render-pipeline-cut-out-2d](../skill/render-pipeline-cut-out-2d.md) (`skill:render-pipeline-cut-out-2d`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Verlet integration](https://en.wikipedia.org/wiki/Verlet_integration) · Reviewed 2026-12-13 · motion.spring moves each node by its last displacement plus gravity, then restores each link's length, in Render Box's own numpy code.
  **Limit** · Links never stretch and nothing collides: a chain passes through the body it hangs from.
