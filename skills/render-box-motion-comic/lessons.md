# Lessons

These rules come from published practice and from one judged take of this skill. When a run fails for a reason this
skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only rules that
still hold, and prune the list at each release.

## Rules

- Keep balloons as live text over the art, never painted in. Otherwise: translations and fixes mean redrawing the panel.
- Give every balloon its read time before the camera moves on. Otherwise: viewers pause or miss the story.
- Paint behind every cut-out character before moving the camera. Otherwise: a hole opens behind the character on the parallax move.
- Move the camera along the reading direction. Otherwise: the eye fights the move.
- Split flat art with `image.depth_layers` and read `reassembled_max_abs_diff` before any move. Otherwise: a layer can drop or double pixels and the rest frame no longer matches the drawn panel.
- Pass a painted depth picture when an estimated band cuts a character in two. Otherwise: the character's arm and body slide apart on the parallax move.
- Keep `reveal` at least the largest shift a move gives the layer behind. Otherwise: a sliver of empty edge shows at the extreme of the move.
