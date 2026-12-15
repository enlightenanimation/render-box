# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Show gameplay within the first 3 seconds. Otherwise: opening on logos and lore. Source: https://www.youtube.com/watch?v=4CSYA9R70R8
- Find beats with Beat This! in `sandbox.run` and cut on them; list the cuts for `measure.cuts`. Otherwise: cutting by feel against the music.
- Check the logo at 231x87 before anything else. Otherwise: capsule art that is unreadable small. Source: https://www.reddit.com/comments/1q7e20e
- Leave gameplay untouched; style only cards, sting and key art. Otherwise: restyling gameplay footage to look better than the game. Source: https://www.reddit.com/comments/1y3j8js
- 30 to 60 seconds, one idea per card, cards under 1.5 seconds. Otherwise: trailers over a minute for a first announcement. Source: https://www.fiverr.com/categories/video-animation/game-trailers

## Common failures and their fixes

- Opens on logos. Fix: gameplay first; studio logo small on the end card.
- Cards that list features or counts. Fix: show variety in footage instead.
- Blurry pixel art after scaling. Fix: whole-number nearest-neighbour scaling end to end.
- Cuts off the beat. Fix: cut list written against the beat grid, checked with `measure.cuts`.
- Capsule logo unreadable when small. Fix: design at the smallest size first.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From GarrettPetersen/indie-game-marketing-skills, review-game-trailer/SKILL.md (MIT).**
- A trailer is compressed proof of the game's fantasy, genre, loop, variety and payoff. If a promise cannot be shown with real, compelling play, the build is not ready to market: say so.
- Each shot needs: the player-facing idea it proves, real footage that proves it, the visible action the viewer should notice, enough time to understand it, a reason for its place in the escalation, and, if the footage does not exist, the capture needed.
- Never write or polish the developer's audience-facing words (voice-over, title cards, calls to action): ask for the exact text and keep it.
- checked: ops none named · licence read (MIT)

**From vargHQ/skills, code-game-trailer/SKILL.md (MIT; description and rule lines read).**
- Capture exact frames from the game on an injected clock at 30 or 60 frames a second; a screen recording drops frames, drifts from the music and shows a cursor and a debug counter.
- Cut on the beat; level the music bed to -14 LUFS.
- Check the finished file for frozen frames, loudness, debug text left on screen, third-party names and unsupported claims.
- Its measured cost: software WebGL about half a second a 1920x1080 frame, so plan shot lengths around capture time.
- checked: ops ok (`web.capture`, `audio.measure`, `media.verify`) · names: its checker is not ours · licence read (MIT)

**From ArshiaJahan/GDW, trailer-maker/SKILL.md (MIT; procedure headings read).**
- Order of work: brief, beat sheet for the trailer type (store gameplay, announce, launch, festival, social cut-down), shot list, scripted capture, a deterministic edit from a cut list, music and voice, exports.
- Never generated "gameplay". A trailer cannot hide a flat game: fix the feel first.
- Keep the brief, beats, shots, cut list and cards as source; captures and exports stay out of the project.
- checked: ops ok (`media.join`) · names: Unity tools not carried · licence read (MIT)
