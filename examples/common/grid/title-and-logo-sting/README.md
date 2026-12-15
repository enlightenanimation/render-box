# Title and logo sting: smallest useful version (written, not run)

Files: `index.html`, plus `timeline.js` (a copy of `../timeline.js`) and the client's `logo.svg` pasted in place of the stand-in paths.

Recipe, in order:
1. `svg.render` on the client's `logo.svg` at 960 by 540: the reference still.
2. `web.snapshot` at 0.8, 1.8 and 2.5 s: mid draw-on, landing, hold.
3. `measure.visual` between the 2.5 s snapshot and the reference still: must match within 0.02, or the sting is refused.
4. `web.capture` (`fps` 30, `seconds` 3).
5. Sound: a hit whose transient sits on frame 54 (1.8 s); join with `mix.build`.

Acceptance: the mark is complete by 60% of the length; the last second is a still frame (`measure.visual` between 2.0 s and 2.9 s is 0); the hold frame matches the supplied logo.

Unconfirmed: the reference still must be rendered on the same ground colour and size for check 3 to be fair; `svg.render` parameter names were not re-read this round.
