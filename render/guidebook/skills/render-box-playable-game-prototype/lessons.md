# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Name the question the prototype answers. Otherwise: a small game nobody can call a success or a failure.
- Script a win and a loss before any art. Otherwise: a pretty build that cannot be finished.
- Advance only in the step function with a seeded generator. Otherwise: plays that cannot be replayed or captured.
- Tune one number at a time against the winning script. Otherwise: a change that makes the game impossible unnoticed.
- Show every hit within 100 ms. Otherwise: controls that feel broken however correct the rules are.
- Keep placeholder art until the rules pass. Otherwise: art redrawn when the mechanic changes.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From Donchitos/Claude-Code-Game-Studios, skills/prototype and rules/prototype-code.md (MIT).**
- A prototype answers one question and ends on one of three words: proceed, pivot or kill. Give it a day at most; a mid-project test of one mechanic about four hours.
- Every tuning value lives in one config file with its value, minimum, maximum and step, plus the seed; the game reads them live and hardcodes none.
- All gameplay randomness goes through one seeded generator.
- After building, someone plays it as a player, several full cycles. If nobody can play it this session, give no verdict and infer none from how the build looks.
- Prototype code is marked as such and nothing else imports it.
- checked: ops ok (`interactive.play` with `seed` and `runs`) · names: the source's scripts not carried · licence read (MIT)

**From majidmanzarpour/threejs-game-skills, threejs-gameplay-systems/SKILL.md (MIT).**
- Design brief: the player promise in one sentence, the target feeling, the primary verb, what the player repeats every 5 to 30 seconds, what changes over 1 to 5 minutes, how they lose, learn and restart.
- Core loop contract: the player does a verb to reach an objective while a pressure creates risk; success gives a reward, failure a cost or retry. Prove each clause in the build: the verb is real input, the objective is visible.
- Level plan: where the player starts, the first decision, first threat, first reward; challenge rises every 20 to 60 seconds; hazards are telegraphed.
- Build in playable steps so something can be played at every step, and settle one representative encounter at the real camera scale before adding content.
- checked: ops ok (`interactive.play`) · licence read (MIT)

**From scenario-labs/skills, scenario-godot-gameplay/SKILL.md (MIT; rule lines read).**
- Gameplay rules are small contracts that can be tested without a scene: build the rule as data, run it headless at a fixed 60 steps a second, then look at one capture.
- Measure under a fixed step, never a free-running headless loop, or timings mean nothing.
- checked: ops ok (`interactive.play` with engine `godot`) · names: Godot settings not carried · licence read (MIT)
- Mirror a KAPLAY game's outcome into the DOM. Otherwise: the page drive cannot tell a win from a stall.
