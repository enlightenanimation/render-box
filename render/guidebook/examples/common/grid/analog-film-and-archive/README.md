# Worked source: Analog film and archive, first test

Written, not run.

## What runs it
One `sandbox.run` call: `entry: film.sh`, `runtime: "bash"`, `outputs: "declared"`,
`paths: ["out/film.mp4", "out/plain.mp4"]`.

## What the file does
`film.sh` makes a two-second test clip and finishes it in one filter graph: it isolates highlights above 0.8 with
`curves`, blurs them with `gblur`, tints the blur red-orange with `colorchannelmixer`, adds it back with `blend` in
screen mode at 0.25 (halation), then applies `vignette` and seeded `noise` (grain) last. Comments list the parts
left out (stock LUT, gate weave, flicker) and how each would be added.

## What the three checks measure
1. `media.verify` on `out/film.mp4`: it decodes, has 48 frames, and is 512 by 288.
2. `measure.visual` with `expect: "match"`, `min_ssim: 0.6`: the picture survives the finish (grain has not
   destroyed it).
3. `measure.visual` with `expect: "changed"`, `min_changed: 0.3` on the same pair: the finish is visible.

## Marked unverified
The encoder name inside the sandbox; the blur size as a stand-in for real halation; whether `crop` takes
per-frame expressions for gate weave in this build.

## What no operation measures yet
Grain energy by tone, halation hue and the absence of change below luma 0.5. No grade-measuring operation exists;
until one does, a numpy step in the same script can read them.
