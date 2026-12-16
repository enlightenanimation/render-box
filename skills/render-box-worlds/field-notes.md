# Field notes for render-box-worlds

Notes in our own words from published guides and skills, one section a source (all listed in `SOURCES.md`). Operation names were checked against this release; a name marked "proposed" does not exist. A tool named here that the skill does not teach is not installed: verify before relying on it.

### arxiv:2404.17672 BlenderAlchemy (paper; code repository has no licence)

- The loop is a **search over a tree of program edits**, not a line. At each node an edit generator writes several candidate edits of the current program (breadth, typically 4 to 8); every candidate is rendered; a state evaluator picks the best by **pairwise visual comparison against the goal**; the search goes a fixed depth (3 to 4).
- **Revert is a first-class move**: the parent competes with its children, and if no child beats it the parent stays. This stops drift.
- Edits alternate between small changes (tweak values) and large ones (rewrite a block), so the search does not stall on parameter tuning.
- When the goal is words only, a generated **reference image** makes the goal visible so the evaluator compares picture to picture.
- Ours: node = world version; candidates = `world_branch` from the accepted version, one cause changed each; render each through the recipe; compare each child with its parent on the same frames (`video.frames`, `image.sheet`, `measure.visual`); keep the parent if no child wins; `world_tag` the winner with its checks. Breadth and depth are the trial limit in the look brief.
- Loop steps: judge and compare; add complexity. Does not transfer: their per-task hyperparameters; GPT-4V prompts.

### arxiv:2601.11109 VIGA (paper)

- One agent alternates **write, render, inspect**, and the inspect step is active: it chooses the camera, the crop and the frame that would show the suspected fault instead of always looking at the default view.
- It keeps a **memory of attempts**: what was changed, what the render showed, what was decided, so a long job does not repeat a failed edit.
- Skills (short how-to pages) are fetched for the step in hand, not loaded at the start.
- Ours: before judging, list the views the checks need (label crop, silhouette, a transition, the loudest second) and extract exactly those from the job's output; keep the attempt memory as the review record of `LOOP.md` (outside the world, one line a version: parent, change, job, verdict, next); call `docs_list` again when the step changes.
- Loop steps: look up; render; judge. Does not transfer: its benchmark scoring.

### arxiv:2508.08228 LL3M (paper)

- Three phases: **initial creation** (plan, retrieve documentation, write, run), **automatic refinement** (a critic reads both the code and renders from several angles, a verifier confirms each fix landed), **user-guided refinement** (plain-language edits on the same code).
- A retrieval agent looks up Blender API documentation **before code is written**, which is what makes advanced constructs (modifiers, shader nodes) come out correct.
- The code is the shared state every agent reads; nothing else is passed between them.
- Ours: the world's `src/` is that shared code; the documentation lookup is `docs_list`/`docs_get` before each write step (the receipt proves it); after a fix, re-render and check that the named fault is gone before moving on, never assume.
- Loop steps: look up; write source; judge. Does not transfer: their BlenderRAG corpus (we index our own references).

### arxiv:2403.01248 SceneCraft (paper)

- Before any code: a **blueprint** (a scene graph of assets and their relations). Relations become **numeric constraints** the script must satisfy (distance, facing, on top of), so part of "does it match the look" is checkable without eyes.
- Then a vision model reviews renders and edits the script; solved patterns are saved into a **function library** reused by later jobs.
- Ours: the look brief's checks should be split into measured ones (`measure.layout`, `measure.visual`, `blender.check`, `measure.cuts`) and seen ones; write the measured ones first. Reusable helpers belong in `src/lib/` of the world and, once proven, in the skill.
- Loop steps: define the look; write source; judge. Does not transfer: the learned library as a product feature.

### arxiv:2310.08541 Idea2Img (paper)

- Each round: produce several drafts, **select** the best, then write **directional feedback**: what is wrong and which way to move ("the key is too flat: raise the key-to-fill ratio"), never a score alone.
- A memory holds the history of drafts, picks and feedback, and what the tool turned out to be good or bad at.
- Ours: every verdict line in the review record names the failed check, the cause and the direction of the next change; a verdict with no direction is not finished.
- Loop steps: judge and compare. Does not transfer: prompt revision for image generators (ours edits code).

### nolangz/pixel2motion/SKILL.md (no licence stated: study only)

- A **brief file is written first** and "every later parameter must trace back to it".
- A **complexity ladder** with a rule in both directions: use the lowest rung that matches; if a higher rung improves only something nobody can see, keep the lower; if a lower rung has a named visible fault, move up **one** rung.
- **Evidence per iteration**: numbered files, a metric recorded each time, a progress strip of all iterations side by side.
- **Budget**: ten iterations, then stop and pick the best by a fixed ranking (hard gates first, metrics second).
- Ours: the ladder in each project skill gets the same two-way rule and a check per rung; the trial limit and ranking go in the look brief; the progress strip is an `image.sheet` of the same frame from each version, kept outside the world.
- Loop steps: define the look; add complexity; judge. Does not transfer: its logo-specific geometry tests.

### OutThisLife/brooklyn-skills/skills/visual-verify/SKILL.md (MIT)

- Never report a visual change as done from a diff or a passing job: **look at the output**.
- Judge motion from **6 to 8 stills at fixed film times**, read from the film's own clock, tiled into one sheet; not from a recording.
- Name the specific things checked (colour values, spacing, contrast), report measured deltas, approved deviations and **what was not verified**; keep visual match, function and the person's approval as three separate statements.
- Wait for entrance motion to finish before capturing; a frame taken early looks blank.
- Ours: `video.frames` at the look brief's fixed times, `image.sheet` to tile, the same times for parent and child; the verdict lists passed, failed and not judged.
- Loop steps: render; judge and compare. Does not transfer: its web-framework notes.

### anthropics/skills/skills/frontend-design/SKILL.md (licence: see repository)

- Two passes: write a short **design plan** (palette as 4 to 6 named values, type roles, a layout idea, principles), then **review the plan against the brief before building**: any part that is what you would make for any similar request is a default, not a choice; revise it and say what changed.
- Where the brief fixes a direction, follow it exactly; where it leaves one free, do not spend it on a habit.
- One bold element, everything else quiet; critique from screenshots while building.
- Ours: the look brief is reviewed once before the first render against the style file's "what makes it read" list; the recipe's `style` names the one thing that carries the look.
- Loop steps: define the look. Does not transfer: its web-specific list of defaults.

### What all eight agree on

1. A written look, with checks, before any code.
2. Documentation fetched for the step in hand.
3. Code is the only state; pictures are evidence.
4. Several candidates from one parent, compared with the parent, parent kept if nothing wins.
5. Verdicts that name the fault and the direction.
6. A ladder climbed one rung at a time, with a budget.

### richard-guyunqi/BlenderGym-Open (no licence file)

**What it teaches.** A test of the edit loop itself, not of one-shot generation. Each task gives a start scene and a goal render; the system must edit the scene by code until its render matches. Two roles are scored apart: a generator proposes several edit scripts a round, a verifier picks the winner from their renders (`--generator_type`, `--verifier_type`). Their finding is that the verifier, not the generator, limits the result. Task families are named by what is edited: placement, materials, geometry, lighting, blend shapes.
**Mapping.** One round = several child world states from one parent, each `blender.render`ed, winner chosen by `measure.visual` against the look definition plus a model's read; keep per-round metadata (script path, winner) as they do in `infosaved/`. Use the five families as our edit-type labels so a failed judge names which kind of edit to try. **Loop position:** judge and compare.
**Does not transfer.** The data and code carry no licence; build our own start and goal pairs. Scores (photometric, CLIP, Chamfer) are in the paper, not read here.

### ianhuang0630/BlenderAlchemyOfficial (no licence file)

**What it teaches.** The search is a tree with two numbers set before the run: breadth (candidates a round) and depth (rounds); an output folder is named by both (`tune_d4_b8` = depth 4, breadth 8). Every candidate's code and render is kept, and the winners form a path that can be read back (`get_candidate_and_winner`). A text or image prompt is the target.
**Mapping.** Set breadth and depth in the look definition as a spend bound; a world branch per candidate, a tag on each round's winner; never delete losers until the job ends, because a later round may revert to one. **Loop position:** judge and compare; add complexity (depth).
**Does not transfer.** Scope is materials and lighting of an existing scene only. Reverting to the parent when no child beats it is described in the paper, not in the README: unverified.

### scenario-labs/skills `scenario-refine-loop` (MIT)

**What it teaches.** Five rules that make an iterate loop converge: (1) write the rubric before generating, as pass or fail lines a viewer can check ("subject centred on a plain field"), never taste words; (2) small batch; (3) a recorded verdict per asset per line; (4) the cheapest targeted fix per failure, and **one variable changed per round**; (5) a hard stop: a clean round ships; three rounds without one, or one line failing twice under different fixes, means report to the person, not another spin. A local defect on a keeper gets a masked fix, not a re-roll; every line failing means change the tool, keep the prompt.
**Mapping.** Rubric = the look definition's check lines; verdicts stored beside each world state; masked fix = `image.inpaint`. **Loop position:** define the look, judge and compare.
**Does not transfer.** Their fixes name their own hosted models.

### whaleyxbt/claude-motion/.claude/skills/review-loop/SKILL.md (MIT)

A frame review loop for an agent that cannot watch video.
- Render a half-size draft. Make a contact sheet with one frame for each timeline beat, taken 0.3 s after the beat so motion has settled, tiled 4 by 2, each tile labelled with its time. Look at every sheet.
- Zoom in on doubt: a 0.2 s step across one transition, exact times, or one full-size still. Fix, render again, and stop only when a whole pass finds nothing.
- Checklist: one focal point a frame; nothing collides during a transition; nothing important within about 60 px of an edge; frame 0 is a real picture (it becomes the thumbnail); nothing clipped; the key message reads when the tile is phone width; text does not move while it is read; scenes overlap rather than cut to empty; exits faster than entrances; palette colours only; sound transients on the beat lines; loudness -14 LUFS within 1, true peak at most -1 dBFS.
- The report says what was checked, what was fixed and which sheet shows it. No fix is claimed without a new render.
Operations: `web.snapshot` or `blender.preview` for the frames, `image.sheet` for the skill, `media.verify` for the file.
Agent loop: **judge and compare**.
Does not transfer: its npm script names.

### JamesDimachkie/make-the-film/skills/make-the-film/SKILL.md (Apache-2.0)

A working order for one short film, drawn from agents given one line and no method; each step ends with looking at something made.
1. Say the film in two sentences: what happens, and what is different at the end. Each moment causes the next. Get any picture from this film within minutes.
2. Take the biggest doubt and make the smallest test that settles it; put the two sides next to each other. Keep the idea, change the staging.
3. Build to a workprint: the whole film from first frame to last with its sound on the same clock, at whatever quality arrives soonest (stills on a timeline count). Keep the workprint unchanged; later passes are judged against it.
4. Look where films break: first frame, last frame, both sides of every join, the fastest motion at full size, small text. Name what a viewer would miss, change the cause, look at the same place again.
5. Check the delivered file twice: by measurement (it decodes, the length, sync, headroom) and by eye, on frames decoded from that file.
- The subject should act and change (a creature, an event), not an object turning under good light.
Operations: `blender.preview`, `web.snapshot`, `media.concat` (workprint), `media.probe` and `media.verify` (delivery).
Agent loop: all six stages; the workprint is the baseline world state that every later state is compared with.
Does not transfer: nothing; the page names no tool.

### sub-level/marketing-videos/.claude/skills/motion-from-reference/SKILL.md (MIT)

How to take a reference video ("like this") without building a wrong impression.
- Extract every frame and measure four things. Type size as cap height over frame height (one measured case: a 62 px cap on a 1080 frame, an 84 to 88 px font). Type-on: difference consecutive frames to find when each letter appears (about one a frame, two frames of breath after a space). Type-off: the ink's left and right edge frame by frame (one case: 13 frames, the left edge runs right until about 70% is gone, the line drifts down half a cap height, then it snaps out). Holds: frames from arrived to leaving; they are shorter than they feel.
- Continuous geometry: one piece of geometry stays alive across every word. Fading each word in inside its own fresh shape reads as slides, whatever the easing.
- Copy the grammar (pacing, how type arrives and leaves, what the camera does), never the content, assets or music. Write the grammar as sentences with numbers before any code.
Operations: `video.frames`, `measure.cuts`, `sandbox.run` (the frame differences), `measure.visual`.
Agent loop: **define the look**.
Does not transfer: its measuring script and component files were not read.
