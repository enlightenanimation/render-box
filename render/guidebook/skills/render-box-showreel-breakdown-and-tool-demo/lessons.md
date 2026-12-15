# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Best shot first; most viewers leave within seconds. Otherwise: saving the best shot for the end. Source: https://www.youtube.com/watch?v=yedsKSMD_k8
- 45 to 75 seconds, each clip once, 1 to 3 seconds a clip. Otherwise: reels over 90 seconds or with repeated clips. Source: https://www.reddit.com/comments/1x8c46v
- Render all passes from one scene and camera with only materials or layers switched. Otherwise: breakdown passes rendered from different cameras or frame ranges. Source: https://www.reddit.com/comments/1stm51e
- Difference the passes at full size in `sandbox.run`; `measure.visual` reads 640 px at most. Otherwise: checking pass alignment with a low-resolution compare.
- Sweep one setting through five values and label the strip. Otherwise: a tool demo that shows only the best result. Source: https://www.reddit.com/comments/1urtw53
- Name, role and contact held 3 seconds at the end. Otherwise: no contact details. Source: https://www.reddit.com/comments/1rock0f

## Common failures and their fixes

- Too long. Fix: 30 to 60 seconds; viewers decide in the first 20.
- A long intro card. Fix: a slate of at most 1.5 seconds, or over the first shot.
- Weak shots included for variety. Fix: cut them; quality over range.
- Breakdown layers misaligned. Fix: same camera, frame range and resolution for every pass; check the difference.
- Tool demo shows the interface, not the result. Fix: the result fills the frame; values are a small overlay.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From Remirdy/ReelSyntax, showreel-direction/SKILL.md (MIT).**
- No throat-clearing: never open on a slow logo fade. Frame 0 is the strongest shot already moving, with a title over it for about 1.2 seconds.
- Rank every clip 1 to 5 on what it shows in half a second. Best clip first, second best at the climax (72 to 86 percent of the way through), third best just before the closing card.
- Alternate medium and texture across cuts: never two type cards or two slow dark 3D shots in a row.
- Cut on bars or half bars and carry the direction of motion across each cut.
- About 32 seconds (24 to 45); 1.6 to 2.5 seconds a clip; cut the weakest fifth rather than pad.
- Every clip is real output of the pipeline being shown, never retouched footage.
- Vertical pieces go three-up on a 16:9 mat, not alone between black bars. Sound to -14 LUFS, true peak -1.5 dB.
- checked: ops ok (`measure.cuts`, `audio.measure`, `media.join`) · names: its own commands not carried · licence read (MIT)

**From abysssnare/VideoOS, skills/showreel/SKILL.md (MIT).**
- The short form: 12 to 18 seconds, a 1-second declaration that counts the works, about 2 seconds a work (name, one result with its unit, a progress dot), and a closing frame that echoes the opening.
- Strongest work first, because attention decays. The count in the opening line must equal the number of slots. Refuse to invent a metric.
- Alternate the entrance move from slot to slot so it does not read as a slideshow.
- checked: ops none named · licence read (MIT)

**From nexu-io/open-design, examples/motion-showreel/SKILL.md (Apache-2.0) and alesha-pro/tools, motion-reel/SKILL.md (MIT).**
- A motion reel can be one page whose every value is a function of time, with palette and timing in one place so it can be re-themed; adapt a reference's beat map to the requested length, never force its length or music.
- For a video reference, pull frames every 0.5 to 1 second and study the motion around the cuts. Write a shot list where each shot has a purpose, start and end frame, exact copy, camera, transition and sound.
- A beat detector does not find bar downbeats: label estimated ones as estimates.
- Render a low-resolution animatic on the beat grid in the final shape before polishing any movement.
- checked: ops ok (`web.capture`, `video.frames`) · licence read (Apache-2.0; MIT)

**From HeyRenan/showreel, skills/showreel/SKILL.md (MIT).**
- For a tool demo or breakdown still: every label visibly connects to its target (arrow, leader or centred caption), and the final frame still shows the effect.
- One element or fact is one annotated still, not a film; before and after are captured the same way and set side by side.
- checked: ops ok (`web.snapshot`, `image.sheet`) · licence read (MIT)
