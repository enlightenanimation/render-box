# Lessons

These rules come from published practice and from one judged take of this skill. When a run fails for a reason this
skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only rules that
still hold, and prune the list at each release.

## Rules

- Compute frames from bars, bpm and fps before drawing. Otherwise: the loop drifts off the beat by the end of the set.
- Drive every motion from one phase that wraps. Otherwise: the seam pops.
- Keep grounds dark. Otherwise: the LED wall floods the room.
- Make an alpha overlay per family. Otherwise: the VJ cannot layer the pack.
- Deliver loops as HAP (or DXV for Resolume) in a .mov, not H.264. Otherwise: the player decodes on the CPU, and a layered set at 60 fps stutters when the VJ scrubs or stacks clips.
- Use hap_alpha only for overlay layers. Otherwise: an opaque loop doubles in size for an alpha channel nobody uses.
- Keep sides at multiples of 4 (DXV's width at 16). Otherwise: the encode pads the frame, and an LED map drawn to the exact pixel is off by the pad.
