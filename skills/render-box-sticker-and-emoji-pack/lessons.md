# Lessons

These rules come from published practice and from one judged take of this skill. When a run fails for a reason this
skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only rules that
still hold, and prune the list at each release.

## Rules

- Draw the rim from the shape's alpha, never by hand. Otherwise: the rim is uneven between stickers.
- Read every sticker at its smallest size before polishing. Otherwise: thin lines and small words vanish at 28 px.
- Loop with a period of exactly the frame count. Otherwise: the last frame pops back to the first.
- Leave a margin on every side. Otherwise: the platform crops the rim or the bounce.
- Grow the rim from the union of an animation's frames. Otherwise: the outline shimmers as the pose moves (`image.die_cut` does this for `frames`).
- Read the byte limit from the delivered file, not the design. Otherwise: a sticker over 100 KB is refused by WhatsApp after the whole set is drawn.
- Fit an animated sticker to the platform's limit with `video.gif` `max_kb` and read the step it kept. Otherwise: the platform refuses the upload, or a heavy lossy step speckles flat colour unseen.
