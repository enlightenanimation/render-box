# Silent-pass retell (two calls, two model families)

**Call 1, the retell.** One voter, shown only the keyframe sheet: one frame per shot at its midpoint, in film order,
built with `sheets contact_sheet` (timecodes in the gutter only). No audio, no script, no premise, no shot cards.

> These are the frames of a short film in order, one per shot. There is no sound. In exactly three sentences, say
> what happens: who wants what, what changes, and how it ends. Name nobody you cannot see. Cite the frame number
> for each sentence.

**Call 2, the score.** A voter of another family, shown the three sentences, `premise.json`, `beats.json` (seen,
heard, withheld) and `ending_image.md`, never the frames.

> Score 1-5 how well the retelling matches the intended story. 5: the want, the turn and the ending all match.
> 3: two of the three match. 1: a different story. List each beat the retelling missed, and say whether that beat
> was meant to be carried by sound (from `beats.json` "heard"); a sound-carried beat missing from a silent retelling
> is expected and does not lower the score.

The score is the `retell_matches` criterion of the animatic ballot (`votes.plan_ballots`, rubric mode, 3 orders
at lock). Each of the three voters' retells is scored by one of the other two families.
