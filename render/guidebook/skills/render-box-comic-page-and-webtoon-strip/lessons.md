# Lessons

These rules come from published practice and from one judged take of this skill. When a run fails for a reason this
skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only rules that
still hold, and prune the list at each release.

## Rules

- Letter before colour. Otherwise: balloons land on the painted faces.
- Keep balloons in reading order with the first speaker highest. Otherwise: lines are read in the wrong order.
- Never cross a gutter with a balloon unless it joins two beats on purpose. Otherwise: panels blur together.
- Slice a webtoon at quiet places, never through a face. Otherwise: the scroll stutters at the face.
- Set each panel's balloons in script order, each lower or further along than the last. Otherwise: the dialogue reads backwards (`comic.balloons` reads the order back from the boxes).
- Stop a tail short of the speaker's mouth. Otherwise: it reads as touching the art, and two close speakers become ambiguous.
- Give every Rough.js drawable a fixed `seed`. Otherwise: each render redraws the wobble and a page sequence flickers. Source: Rough.js options page; measured by worker/rough_proof.js.
