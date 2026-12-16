# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Supply screenshots or the page's files; workers have no internet and draw only the page they are given. Otherwise: assuming the service can visit and record a live site.
- Zoom to the one control in use; interface text at least 3 % of frame height. Otherwise: showing whole screens at full size, so nothing is readable on a phone. Source: https://www.youtube.com/watch?v=NqfVmc8wrlU
- One feature per shot, three to five features, 30 to 60 seconds. Otherwise: touring every feature. Source: https://www.reddit.com/comments/1rz3z7c
- Have the page write its text boxes as a layout file; `measure.layout` reads SVG or JSON, not pictures. Otherwise: checking layout on a PNG.
- Carry one element across each change so the eye follows. Otherwise: cutting between screens with no link. Source: https://www.reddit.com/comments/1t6avbv

## Common failures and their fixes

- Raw screen recording with tiny text. Fix: rebuild and zoom to the active region.
- No focal point. Fix: dim or blur everything except the active control.
- Cursor moves linearly or too fast. Fix: ease in and out, 0.4 to 0.8 seconds per move, slight overshoot.
- Every feature shown. Fix: three to five moments only.
- Captions cover the interface. Fix: reserve a caption band in the layout from the start.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From sergio-gimenez/demo-video-skill (MIT; rule lines read).**
- Storyboard first: acts, then shots, mixing what the user clicks with what proves it worked.
- Slow and legible: holds of 1.5 to 3.5 seconds after each result, typed text at reading speed, the pointer always visible with a ripple on each click.
- Cut out waits and mark each cut with a small pill; frame the window, ease the zooms into what matters.
- Real product, real results: never fake a success; if a step fails, fix and record again. No tooling credit on screen.
- checked: ops ok (`web.capture`) · names: its recorder scripts are not ours · licence read (MIT)

**From pavelzaitsau/copydesk, demo-video/SKILL.md (MIT-0).**
- Agree the scenes before code. For each step: what the viewer sees, what the caption says, what the voice says. Three to five steps run two to three minutes; each step proves one claim, and the last card states the result.
- Write voice lines for the ear: short sentences, numbers as words, names spelled as they are said.
- Without a voice, pace each caption by reading time: about 15 characters a second, at least 2 seconds.
- Move the drawn cursor to a control before acting on it, so the viewer sees where.
- Two languages keep one scenario and one table of text a language; captions, cards and voice all come from that table.
- checked: ops ok (`web.capture`, `audio.speak`) · licence read (MIT-0)

**From glebis/claude-skills, ui-motion/SKILL.md (MIT).**
- Animate the live page at 2x, never pictures of the interface: 15 px body text is drawn at 30 px in a 1920x1080 frame. The camera scales between 0.9 and 1.3; live text never under 0.6x.
- Eases evaluated from the frame number, never a running animation clock.
- Instant changes (a toggle, a press) get 6 to 10 frames; a press sinks 2 frames and springs back over 5.
- Use the product's real words and data; trim, never paraphrase into marketing.
- checked: ops ok (`web.capture`) · names: its component kit is not ours · licence read (MIT)

**From mikeparcewski/wicked-garden, skills/demo/SKILL.md (MIT; plan section read).**
- Rehearse before writing the script: the script describes what the audience will actually see, with numbers that were measured.
- One chapter a capability, ordered so each raises the stakes of the last; start with one clean case end to end.
- checked: ops none named · licence read (MIT)
