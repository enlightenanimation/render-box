# Stage 10, `review-<shot>-v<n>`: versions in front of the person

**For.** Put work in progress and candidate finals in front of the person who approves, in a form that cannot be
mistaken for the final. **Takes** the comp frames and `colour.json`. **Hands to** `delivery`, or back to the stage
the note names.

**Make.**
- A review proxy: H.264 MP4 or MOV at the editorial size, the review transform from `colour.json` applied, opening
  on a slate frame (the slate is evidence for the reviewer, not part of the shot).
- A version note: version name, frame range, colour space of the proxy, `WIP` or `FINAL`, and one sentence of what
  changed since the last version.
- A before-and-after: the plate and the comp side by side as evidence.

**Operations.** `media.transcode` for the proxy; `video.grade` with the review cube; `media.concat` to put a slate
frame first; `video.frames` with `sheet` for a contact sheet; `media.verify` on the proxy.

**Check.** The note's five fields are complete; the proxy decodes fully and its frame count equals the shot's range
plus one slate frame; a FINAL note names the comp version whose frames delivery will send.

**The world holds** the note; proxies stay in review storage, never in delivery.

**Usual failures.** A review proxy pulled into the conform as if final; versions with no note, so nobody knows what
changed; WIP and FINAL not marked.

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I make a review copy at a given size and rate?" "How do I join a slate frame and a clip?"

**Sources.** Studio: Netflix media review delivery and slates pages (MP4 or MOV proxies, slate first, WIP or
FINAL with version, range, colour space and note). Practice: open review players read for A/B compare and
OCIO-managed playback. See [../SOURCES.md](../SOURCES.md).
