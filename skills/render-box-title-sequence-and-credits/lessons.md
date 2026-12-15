# Lessons

These rules come from published practice and from one judged take of this skill. When a run fails for a reason this
skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only rules that
still hold, and prune the list at each release.

## Rules

- Treat the credits list as a contract. Otherwise: a misspelt or missing name stops delivery.
- Hold text still while it is read; move between cards. Otherwise: names blur.
- Check contrast over the real plate, not on black. Otherwise: names vanish on bright frames.
- Keep a constant roll speed. Otherwise: names stutter on screen.
- Read the names back from the finished frames, not from the page source. Otherwise: a font without a glyph, a mask or a finishing step drops a letter the source still has (measure.layout on the video, P01).
- Give every credit line its own expect entry, whole words in order. Otherwise: a short name passes inside a longer one ("Ann" inside "Anna"), which whole-word matching refuses.
- Sample a roll at least twice per name's screen time. Otherwise: a name between samples is reported missing though it was drawn.
