# Field notes for render-box-web-motion-libraries

Notes in our own words from published guides and skills, one section a source (all listed in `SOURCES.md`). Operation names were checked against this release; a name marked "proposed" does not exist. A tool named here that the skill does not teach is not installed: verify before relying on it.

### iart-ai/motion-skills/skills/animation-principles/SKILL.md (MIT)

**What it teaches that this skill lacks**

- Easing by intent, with exact curves: enter `cubic-bezier(0.16,1,0.3,1)` 300 to 500 ms; exit `cubic-bezier(0.7,0,0.84,0)` 200 to 300 ms; move on screen `cubic-bezier(0.65,0,0.35,1)` 300 to 400 ms; branded pop with overshoot `cubic-bezier(0.34,1.56,0.64,1)` 400 to 600 ms.
- Duration scales with distance and size: a 20 px icon move and an 800 px panel move must not share a duration.
- Stagger: cap the whole reveal of a group at about 600 to 800 ms; if count times offset exceeds it, shrink the offset.
- No element travels more than about a third of the screen without an intermediate keyframe or a scale or opacity change.
- Anticipation: a counter-move of 60 to 120 ms (scale to 0.95) before a pop.
- With audio, impact keyframes land on the beat: at 120 BPM a beat is 500 ms, an eighth-note grid 250 ms.
- Three layers of motion (hero, support, texture): only the hero gets the big move.

**Where it sits in the agent loop:** define the look (the easing table is part of the look), and judge (measure.motion can test durations and travel).

**What does not transfer:** Spring physics advice is for interruptible live interfaces; captured films use duration and easing.

**Snippet (licence allows copying; source marked):**

```
--ease-enter: cubic-bezier(0.16,1,0.3,1); --ease-exit: cubic-bezier(0.7,0,0.84,0); --ease-move: cubic-bezier(0.65,0,0.35,1); --ease-pop: cubic-bezier(0.34,1.56,0.64,1); /* values from iart-ai/motion-skills, MIT */
```

### charlie947/motion-graphics-skills/skills/motion-effects/SKILL.md (MIT)

**What it teaches that this skill lacks**

- Ask four things first: which effect, the real content (words and numbers), the size (1080x1080, 1080x1350, 1080x1920 or 1920x1080), and loop or hold.
- One clock: every frame is computed from time alone, and the page exposes `window.seek(seconds)` that draws that exact frame in any order.
- Loop contract: 8 seconds; move from 0.0 to 2.2, hold to 6.6, return by 8.0; `seek(0)` and `seek(8)` draw the same frame. Hold mode plays once and stays on the finished frame (for use under a voice).
- Autoplay in a browser, but stop the clock when the address ends in `?render`, so the exporter drives `seek`.
- Real content only; sample numbers carry a visible "example" label on every frame.
- The effect fills the frame at the chosen size, not a small tile in an empty canvas.
- Check three frames (0, 1 and 2.2 s): all must differ, or part of the effect is not running. Load every font explicitly before frame 0, or the first frame paints in a fallback face.

**Where it sits in the agent loop:** write source (the seek contract), render, judge (the three-frame difference test and loop-closure test).

**What does not transfer:** Their GIF and reel export steps: ours are web.capture and image.convert. Checked in ops.py: web.capture does not call a page `window.seek`; the page draws from the hf-seek time and its data-duration sets the length. Keep the one-clock rule, drop the `?render` switch.

### whaleyxbt/claude-motion/.claude/skills/motion-design/SKILL.md (MIT)

Taste numbers from one shipped piece, usable in any page we capture.
- One timeline file holds every beat as a named time in seconds; picture and sound both read it, so a retime is one edit. No start time is typed inside a component. Everything is a pure function of the frame: no CSS transitions, no unseeded random, no clock.
- Easing: arrive with cubic-bezier(0.16, 1, 0.3, 1); leave with (0.6, 0, 0.9, 0.35); move between two states with (0.65, 0, 0.35, 1); a value that lands uses (0.55, 0, 0.2, 1.12). Linear only for continuous motion.
- Springs (damping / stiffness / mass): default 14 / 140 / 0.8; heavy 15 to 20 / 140 to 240 / 0.6 to 1; a control snapping to a step 12 / 190 / 0.75; a pop 9 to 11 / 200 to 230 / 0.7; one elastic accent (8 / 200) a video.
- Timing: stagger words about 0.09 s, list items 0.2 to 0.25 s, dots 0.06 s; a word reveal about 0.8 s; an exit takes half an entrance (0.35 to 0.55 s against 0.7 to 1.25 s); the next scene starts drawing before the last has left; typing 0.035 s a character.
- Reading hold after a state settles: at least 1 s for a short phrase, 0.25 s more for each word past three, at least 2 s for the final line.
- Type: three families at most; display about 138 px on a 1080 canvas with tracking -0.02em; one accent word a line; mono labels in capitals with 0.2 to 0.24em spacing.
Operations: `web.capture`.
Agent loop: **write source**, **judge** (holds measured against the reading rule).
Does not transfer: its helper names belong to its own Remotion project.

### greensock/gsap-skills/skills/llms.txt + gsap-timeline (MIT (upstream greensock/gsap-skills; the copy read sits in a pack with no licence))

**What it teaches that this skill lacks**

- Sequence with one `gsap.timeline({defaults:{duration, ease}})`; children inherit the defaults, so a sting keeps one duration and one ease unless a tween overrides them. Forgetting defaults is the listed first mistake.
- The third argument of `tl.to(target, vars, position)` places a tween: a number is absolute seconds; `"+=0.5"` and `"-=0.2"` are relative to the timeline end; `"<"` starts with the previous tween, `">"` at its end, `"<0.2"` 0.2 s after the previous start; a label name (or `"label+=0.3"`) pins to a label.
- Add labels for the beats of the piece (`intro`, `hit`, `hold`, `out`) and hang every tween on a label, so retiming is one edit.
- Create the timeline `paused: true`; our capture drives it by time, it must never free-run.
- The index lists eight skills (core, timeline, ScrollTrigger, plugins, utils, react, performance, frameworks): look up the one a step needs, not all.

**Where it sits in the agent loop:** look up, then write source; the label table is also what the judge step compares against.

**What does not transfer:** ScrollTrigger and the React and framework skills (no scroll or framework in a captured film). Checked in ops.py: web.capture renders a HyperFrames page drawn from the hf-seek time, gsap is in vendor/, and the page's own data-duration sets the length. The exact timeline registration call is in the HyperFrames skill, not in ops.py.
