# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Make the voice first and key every reveal to word times. Otherwise: animating first and recording the voice last. Source: https://github.com/ManimCommunity/manim-voiceover
- One idea a beat; hold each reveal at least a second. Otherwise: showing everything at once. Source: https://github.com/zeative/motion-educator
- Approve `web.snapshot` stills of every beat before capturing. Otherwise: skipping the storyboard and discovering layout problems in the full render.
- Use named mouth shapes from the voice take, held two frames or more. Otherwise: a cut-out presenter whose mouth flaps on one open value. Source: https://github.com/DanielSWolf/rhubarb-lip-sync
- Labels at least 4% of frame height, checked with `measure.layout`. Otherwise: tiny labels on a phone.
- Remove any element the narration never refers to. Otherwise: decoration that explains nothing. Source: https://www.reddit.com/comments/1xom5wc

## Common failures and their fixes

- The picture repeats the words (a sentence appears as text while it is spoken). Fix: show the thing, keep at most three key words on screen.
- Slide pacing: scenes cut in and sit still. Fix: entrances, one idle loop, and a carried transition.
- Picture drifts off the voice. Fix: scene lengths come only from `beats.json`, never typed by hand.
- Too much per screen. Fix: one idea per beat; split the beat.
- Small or unsafe text on the 9:16 cut. Fix: re-lay out for vertical with 4% minimum text height and the platform margins.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From iart-ai/motion-skills, skills/explainer-video/SKILL.md (MIT).**
- Order of work: script, storyboard, scene build, narration and caption sync, edit, polish. Target 30 to 90 seconds.
- Scene length comes from the narration line: seconds = words / 2.3, plus about 0.4 s of breathing room.
- Name the key moments once in one table of frames and drive every move, clock and sound cue from it.
- Everything is a function of the frame: no CSS transitions, timers, `Date.now()` or unseeded random.
- Lock one type scale, one colour grammar taken from the subject (a colour keeps one meaning) and one easing curve before building scene two; reuse the same enter and exit moves.
- No chrome: no step numbers, corner tags, chapter labels or progress bars.
- Captions only when there is narration: at most two lines, inside safe areas, driven from the same timing array as the voice so they cannot drift.
- Agent loop: **define the look** (type scale, colour grammar and easing locked first), then **judge**: a still at frame 0, one inside every scene's hold and the last frame on one `image.sheet`; text exact and unclipped by `measure.layout`. The source's own framework is company-licensed and is not used; the rules apply to `web.capture` pages and `manim.render`.
- Drive a Vizzu chart by seeking its paused animation control, never by letting it play. Otherwise: frames depend on the capture's speed and differ between renders.
