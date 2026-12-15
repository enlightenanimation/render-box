# Stage 6, `conform`: rebuild the locked cut from camera originals

**For.** Replace every proxy event in the locked cut with its camera original (and finished effects shots), so the
grade and delivery work at full quality. **Takes** the locked `edit/r<n>.otio` and its cut list, the copies, the
effects finals. **Hands to** `mix` (the picture reference) and `grade-deliver`.

**Make.**
- The conformed timeline: each event's original clip found by reel name and source timecode, trimmed to the same
  in and out, at the delivery size; effects events taken from the effects delivery.
- A list of what did not carry: speed changes, repositions, and effects made in the offline tool, each redone here
  by hand with a note.
- A reference export of the offline cut and a side-by-side comparison against the conform.

**Operations.** `media.concat` (`clips`, `width`, `height`, `fps`) to rebuild from originals at in and out points
(each clip names its `input`, `in_s` and `out_s`; always give `width` and `height`, which default to a vertical frame);
`video.transition` where the cut has transitions over cuts; `measure.cuts` against the locked cut list;
`measure.visual` conform against the offline reference (layout, not grade); `media.verify`.

**Check.** Every event conformed or listed; `measure.cuts` finds every cut within one frame of the locked list;
each event's framing matches the offline reference (an unmatched event names its cause: reposition, speed, wrong
clip).

**The world holds** the conform script, the not-carried list and the comparison.

**Usual failures.** Mismatched reel names or timecode stopping relinking; effects and repositions that did not carry
through the export; a proxy left in the conformed timeline.

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I cut and join clips at in and out points?" "How do I compare two renders for layout?"

**Sources.** Studio: ARRI conforming page (relinking offline to originals, export formats, effects and repositions
not carrying, reel and timecode mismatches); Netflix colour-critical review. See [../SOURCES.md](../SOURCES.md).
