# Worked source: Limited palette and noir, first test

Written, not run.

## What runs it
One `sandbox.run` call: `entry: palette.sh`, `runtime: "bash"`, `outputs: "declared"`,
`paths: ["out/noir.mp4", "out/plain.mp4", "out/colours.json"]`.

## What the file does
`palette.sh` makes a two-second test clip, removes its colour with `hue=s=0`, steepens contrast with `curves`,
builds a four-colour palette with `palettegen`, and maps every frame onto it with `paletteuse` and no dither. It
then counts the colours of one mapped frame and writes each colour's share to `out/colours.json`.

## What the three checks measure
1. `media.verify` on `out/noir.mp4`: it decodes, has 48 frames, and is 512 by 288.
2. `measure.visual` with `expect: "changed"`, `min_changed: 0.5`: the treatment changes at least half the pixels
   against the plain clip.
3. `measure.cuts` on `out/noir.mp4` with no planned cuts: mapping to a palette adds no flash frames (a palette that
   flipped between frames would show as spurious cuts).

`out/colours.json` is the reading no operation gives today: `unique_colours` should be 4.

## Marked unverified
The H.264 encoder name available inside the sandbox. If `libopenh264` is refused there, write PNG frames and encode
with `media.transcode`.

## Next step once this passes
Send the same filter chain once through `ffmpeg.run`. Its allowlist is not published, so one accepted or refused
call is the only way to learn whether these four filters may run there.
