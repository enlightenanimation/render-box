# Field notes for render-studio-score-sound

Notes in our own words from published guides and skills, one section a source (all listed in `SOURCES.md`). Operation names were checked against this release; a name marked "proposed" does not exist. A tool named here that the skill does not teach is not installed: verify before relying on it.

### AIEGOBOT/agent-audio/skills/audio-production/SKILL.md (MIT)

Rules for **when** an agent adds sound, which our per-style sound notes do not state:

- Add sound unasked when an intended audible event is missing from the deliverable: impacts, collisions, movement, interface feedback, transitions, ambience. Add music only when the task calls for it, not because a generator is available.
- Before making anything, inspect the project for existing sounds, timing, style and output conventions, and reuse what fits.
- Do not add sound to documentation, analysis, clean-up or refactoring work; where silence is intended; where sound would change the person's design instead of completing it; or when they asked for none.
- Make routine choices (which sound, which candidate, how it is placed) without asking; honour an explicit request for review or alternatives.
- Describe a sound concretely: source and material, action, weight, texture, space, timing ("a dry, close metallic impact"), matched to the project's existing sound, never a generic "epic".
- Needing an install, a credential or a payment is a blocker to report, not something to work around with another backend.

Agent loop: define the look (decide whether sound belongs, and describe it), look up (existing assets first), write source.
Ours: `sound.design` for coded sounds, `foley.events` for contact-timed hits, `sound.cues` for placement, `measure.audio_match` to score a candidate against its description. The description template (six fields) fits the `measure.audio_match` text prompt.
Does not transfer: its local generator model.

### vanities/toaster-strudel strudel-test, as a check for every sound sheet (GPL-3.0, studied, nothing copied)

Give each style's sound note a small reference card of measured values (brightness as spectral centroid, noisiness as spectral flatness, peak, loudest-to-quietest section ratio) so an agent can tell a "warm" render from a "harsh" one without hearing it. Checked in ops.py: no operation reports centroid or flatness today, so the card's two spectral values come from a `sandbox.run` script until `sound.measure` gains them. The method is in the research notes.

Agent loop: judge and compare.
