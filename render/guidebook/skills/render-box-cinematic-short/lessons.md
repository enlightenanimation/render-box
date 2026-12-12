# Lessons

When a run of the template fails for a reason this skill did not warn about, add one line below. Give the rule, its
reason and the check that taught it. Keep only rules that still hold, and prune the list at each release.

## Rules

- Put a kit spec at the world's root. face-derive and face-layers read every path relative to the spec's own folder,
  so a spec under `face/` cannot see `perf/short/timeline.json`. Learned when the template was written: face-layers
  refused "is not a file next to the spec".
- Name a face layer by its place in the stack (`base_emotion`, `lipsync`, `eyes`, `micro`, `polish`), never by what it
  holds. Blinks go on `eyes`, because face-layers refuses any other layer name.
- Make sound from a Pd patch (`sound.patch`), never from FFmpeg's noise sources. `ffmpeg.run`'s allowlist has
  `sine` and `anullsrc` but no `anoisesrc`, so the plan's test refused the first rain call.
