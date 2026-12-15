# foley.events

Render Box operation · `op:foley.events`

Foley hits timed by contact events: events is physics.measure's (or physics.run's) out/measures.json measured with contacts (row names the row, default the first; sample with stride 1 for sound), or {events: [{t, a, b, impulse_ns}]}....

- Source: ops.py (OPS['foley.events'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: contact sounds, foley.events, footstep synchronization, 动作拟音

## Guidance

Foley hits timed by contact events: events is physics.measure's (or physics.run's) out/measures.json measured with contacts (row names the row, default the first; sample with stride 1 for sound), or {events: [{t, a, b, impulse_ns}]}. map is a .foley.json: materials maps a body or geom name, or a glob, to a material (* for the rest); pairs maps a material pair "a+b" (alphabetical; * wildcards) to {samples: [audio inputs]}, one picked a hit, or {design: material}; a pair with no entry gets a designed impact of its two materials. The impulse sets the level: gain_db (default -6) + db_per_decade (default 20) x log10(impulse / ref_impulse_ns, default 1), at most max_db (default 0); under floor_db (default -45) a contact makes no sound, and hits of one pair within min_gap_s (default 0.03) keep the stronger. pan_width_m pans by the contact's x. Writes out/foley.wav (24-bit stereo, for mix.build's foley lane), out/hits.json and out/metrics.json: every hit that stands out lands within tolerance_frames (default 1) at fps (default 24), no clipping, every event mapped, and none dropped by the physics run. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for foley hits timed from contact events. Not for designed sounds from text: use sound.design.

## Choice

- Best for: foley hits timed from contact events
- Not for: designed sounds from text
- Instead: `sound.design`
- Costs: cpu on cpu, start 45.0 s, 2.0 s per call (estimate)
- Limits: gain_db (default -6) + db_per_decade (default 20) x log10(impulse / ref_impulse_ns, default 1), at most max_db (default 0); each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['foley.events'] guidance
- Evidence (costs, estimate): design estimate: one designed impact a hit, about 10 ms of numpy each, and one spectral-flux pass over the track
- Evidence (limits, row): ops.py OPS['foley.events'] params and guidance
- Evidence (instead, row): ops.py OPS['sound.design'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row foley.events: writes out/hits.json
- uses [WAV audio](../format/wav.md) (`format:wav`): ops.py row foley.events: writes out/foley.wav

## Linked from

- [Author synchronized game foley cue families](../method/author-game-foley.md) (`method:author-game-foley`) uses this
- [MMAudio](../repo/hkchengrex--mmaudio.md) (`repo:hkchengrex/mmaudio`) alternative to this
- [WorldSonus](../repo/noizai--worldsonus.md) (`repo:noizai/worldsonus`) alternative to this
- [render-box-explainer-film-of-a-simulation](../skill/render-box-explainer-film-of-a-simulation.md) (`skill:render-box-explainer-film-of-a-simulation`) uses this
- [render-box-game-or-toy-physics-prototype](../skill/render-box-game-or-toy-physics-prototype.md) (`skill:render-box-game-or-toy-physics-prototype`) uses this
- [render-box-rigged-character-and-motion-cycle](../skill/render-box-rigged-character-and-motion-cycle.md) (`skill:render-box-rigged-character-and-motion-cycle`) uses this
- [render-box-simulation-study](../skill/render-box-simulation-study.md) (`skill:render-box-simulation-study`) uses this
- [render-box-sound-synthesis](../skill/render-box-sound-synthesis.md) (`skill:render-box-sound-synthesis`) uses this
- [render-studio-score-sound](../skill/render-studio-score-sound.md) (`skill:render-studio-score-sound`) uses this
- [Abstract 3D motion design](../style/abstract-3d-motion-design.md) (`style:abstract-3d-motion-design`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this
- [Hand-painted 3D](../style/hand-painted-3d.md) (`style:hand-painted-3d`) uses this
- [Isometric and miniature](../style/isometric-and-miniature.md) (`style:isometric-and-miniature`) uses this
- [Limited palette and noir](../style/limited-palette-and-noir.md) (`style:limited-palette-and-noir`) uses this
- [Neon night and light trails](../style/neon-night-and-light-trails.md) (`style:neon-night-and-light-trails`) uses this
- [Paper, collage, clay and stop-motion](../style/paper-collage-clay-and-stop-motion.md) (`style:paper-collage-clay-and-stop-motion`) uses this
- [Photoreal 3D](../style/photoreal-3d.md) (`style:photoreal-3d`) uses this
- [Stylized 3D](../style/stylized-3d.md) (`style:stylized-3d`) uses this
- [Toon and cel](../style/toon-and-cel.md) (`style:toon-and-cel`) uses this
- [Fracture and destruction](../system/fracture-and-destruction.md) (`system:fracture-and-destruction`) uses this
- [Humanoid](../system/humanoid.md) (`system:humanoid`) uses this
- [Quadruped and legged robot](../system/quadruped-and-legged-robot.md) (`system:quadruped-and-legged-robot`) uses this
- [Rigid bodies and contact](../system/rigid-bodies-and-contact.md) (`system:rigid-bodies-and-contact`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [mir_eval onset scoring for an independent timing check](https://mir-eval.readthedocs.io/latest/api/onset.html) · Reviewed 2026-12-12 · foley.events checks the nearest detected onset for hits within 24 dB of the loudest that are at least 60 ms after the preceding hit. For a separate onset score, convert tolerance_frames to seconds using fps.
  **Limit** · The worker can reuse an onset for more than one hit. Report missed and extra attacks separately. The external metric defaults to 50 ms, which can differ from the requested frame tolerance.
