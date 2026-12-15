# Sources: render-pipeline-cut-out-2d

Every sentence in this skill is our own. Nothing was copied; each line says what was learned and under what terms.
Each page was fetched and its passage read on 14 Dec 2026. Only public pages are named.

## Practice

- DozenTwelve/Papermorph, its picture-book puppets reference (MIT): paper puppets pinned at joints, a pose as a
  set of numbers; twelve frames a second on twos; mouths swapped on the words and a blink as two closed frames;
  listeners that blink at their own times and follow the speaker; turns as a swap, on a cut where possible; planted
  feet with the body carried by the walk's own distance.
- hyperlogue/catchlight, its skill page for a model from an illustration (Apache-2.0): split one illustration
  into inpainted part layers, one layer for everything that moves on its own; render the rest pose at its defaults
  and compare it with the drawing as a pixel diff; pose across every parameter and look for tears and holes.
- automate-animation/synctoon, README (GPL-3.0; read as practice, no code used): a cut-out animation kept as one
  row per frame (head, eyes, mouth, gesture, background, zoom); mouth shapes from words' timing; head and eye
  direction chosen per word.

- sqwandr0/paper-collage-studio, references on motion and checking (MIT, read by the practice dig): a shot's hold,
  action and hold budget; first, middle and last frames looked at and the action played before passing.
- buildwithhanif/claude-animation-skill, references on characters and traps (MIT, read by the practice dig): a
  two-bone solver that crossed the knees, fixed with set knee offsets; turn about the contact that stays.
- sahaib/ink-film, learnings (MIT, read by the practice dig): fade a many-part object as one layer.

## Our own index

- The puppet rig and its operations: `render-box-rigged-character-and-motion-cycle` and the operation rows for
  `puppet.from_layers`, `puppet.render`, `puppet.export`, `face.visemes`, `audio.align`, `audio.dialogue_time`,
  `motion.step` and `motion.spring`.
- The pipeline row `cut-out-2d` in the docs index (thread pipeline-build).

## Gaps

- No practitioner source found for how a studio sets joint limits from stress poses; the rule here comes from the
  hole check itself.

## Practice from Reddit threads (read by the practice dig, 14 Dec 2026; addresses only)

- https://www.reddit.com/r/Live2D/comments/1ihuirs/for_riggers_how_do_you_prefer_things_cut/ : eyes and mouth cut
  into named parts; no spaces in layer names.
- https://www.reddit.com/r/Live2D/comments/vgjpg5/how_should_i_cutseparate_the_bangs_for_rigging/ : highlights on
  their own layer.
- https://www.reddit.com/r/Live2D/comments/1gfqd3f/struggling_with_separating_parts/ : list the parts before
  drawing them separately.

## Practitioner sources by stage (read 14 Dec 2026; X posts counted, not named)

- `brief` (3 read):
  - https://github.com/sqwandr0/paper-collage-studio/blob/HEAD/SKILL.md (2026-10-23, 0 stars, MIT): Pull out
    judgement, causality, turning point and object metaphors before drawing.
  - https://github.com/buildwithhanif/claude-animation-skill/blob/HEAD/plugins/claude-animation/skills/claude-
    animation/references/workflow.md (2026-09-23, 215 stars, MIT): (general) One-paragraph brief: audience, three
    beats, length, format, style.
- `script` (4 read):
  - https://github.com/sqwandr0/paper-collage-studio/blob/HEAD/references/motion.md (2026-10-23, 0 stars, MIT): Cut
    shots where meaning or cause turns.
  - https://github.com/sqwandr0/paper-collage-studio/blob/HEAD/SKILL.md (2026-10-23, 0 stars, MIT): One main meaning
    per picture and shot.
  - https://www.reddit.com/r/Screenwriting/comments/17sfn4y/ (2023-11-10, 0 upvotes, 8 comments): (general animation)
    Write for what only animation can show; a live-action style script leaves the animators to carry the visuals.
- `design` (4 read):
  - https://github.com/sqwandr0/paper-collage-studio/blob/HEAD/references/qa-checklist.md (2026-10-23, 0 stars, MIT):
    Thin paper edge, fibre, short shallow shadow, one light direction.
  - https://www.reddit.com/r/animation/comments/1uiz197/turning_my_characters_into_animateable_puppets/ (2026-06-29,
    398 score, 22 comments): Sketch every angle the rig must turn to before rigging.
- `storyboard` (3 read):
  - https://github.com/sqwandr0/paper-collage-studio/blob/HEAD/SKILL.md (2026-10-23, 0 stars, MIT): Shot list: number,
    times, line, start composition, one action, end pose, caption card.
- `animatic` (4 read):
  - https://github.com/sqwandr0/paper-collage-studio/blob/HEAD/references/motion.md (2026-10-23, 0 stars, MIT): Budget
    of hold, action, hold within a shot.
  - https://github.com/sqwandr0/paper-collage-studio/blob/HEAD/references/motion.md (2026-10-23, 0 stars, MIT):
    Allocate frames from global boundaries to avoid accumulated rounding.
  - https://www.reddit.com/r/animation/comments/1uczco3/ (2026-06-22, 1 upvotes, 11 comments): (general animation)
    Time a shot by acting the action out and noting how long it takes.
- `rig` (11 read):
  - https://github.com/zxzAndyMAC/Spine-SKILL/blob/HEAD/skills/spine-animation/references/diagnosis-and-lessons.md
    (2026-10-09, 8 stars, NOASSERTION): For detached joints check hidden regions, overlap and parent coordinates
    first.
  - https://github.com/buildwithhanif/claude-animation-skill/blob/HEAD/plugins/claude-animation/skills/claude-
    animation/references/characters.md (2026-09-23, 215 stars, MIT): IK chose crossing knees; explicit knee offsets
    read cleaner.
  - https://github.com/rig-c/core/blob/HEAD/README.md (2026-08-22, 32 stars, NOASSERTION): A rig compiler writes
    nothing unless named assertions pass.
  - https://www.reddit.com/r/Live2D/comments/1ihuirs/for_riggers_how_do_you_prefer_things_cut/ (2025-02-04, 8 score, 5
    comments): Cut eyes and mouth into named parts; no spaces in layer names.
  - https://www.reddit.com/r/Live2D/comments/1gfqd3f/struggling_with_separating_parts/ (2024-10-30, 1 score, 2
    comments): List the parts on paper before drawing them separately.
  - https://www.reddit.com/r/Live2D/comments/vgjpg5/how_should_i_cutseparate_the_bangs_for_rigging/ (2022-06-20, 3
    score, 4 comments): Cut hair on the art line; keep highlights on their own layer.
- `animation` (6 read):
  - https://github.com/zxzAndyMAC/Spine-SKILL/blob/HEAD/skills/spine-animation/references/motion-and-rig.md
    (2026-10-09, 8 stars, NOASSERTION): A few meaningful poses first, then transition time.
  - https://github.com/zxzAndyMAC/Spine-SKILL/blob/HEAD/skills/spine-animation/references/motion-and-rig.md
    (2026-10-09, 8 stars, NOASSERTION): In-place walk: supporting foot travels backward.
  - https://github.com/buildwithhanif/claude-animation-skill/blob/HEAD/plugins/claude-animation/skills/claude-
    animation/references/traps.md (2026-09-23, 215 stars, MIT): Rotate about the contact point that stays.
  - https://hubs.ly/H0kggRN0 (2019-08-14, 47 likes): Sometimes toggle directly between poses instead of interpolating.
- `compositing` (3 read):
  - https://github.com/sqwandr0/paper-collage-studio/blob/HEAD/references/motion.md (2026-10-23, 0 stars, MIT): Fixed
    camera, clear direction, full shape at the end.
  - https://github.com/sahaib/ink-film/blob/HEAD/learnings.md (2026-09-23, 4 stars, MIT): Composite a many-panel
    object once at the layer alpha.
- `edit` (3 read):
  - https://github.com/jonrusso/hand-drawn-2d-animation/blob/HEAD/skills/hand-
    drawn-2d-animation/references/08-finishing.md (2026-10-24, 14 stars, Apache-2.0): (general) Join by frame count.
  - https://github.com/sqwandr0/paper-collage-studio/blob/HEAD/references/audio-and-edit.md (2026-10-23, 0 stars,
    MIT): Shots cover the whole voice; extra time only for an end card.
- `sound` (5 read):
  - https://github.com/sqwandr0/paper-collage-studio/blob/HEAD/references/audio-and-edit.md (2026-10-23, 0 stars,
    MIT): Licensed instrumental music, lowered under the voice.
  - https://github.com/DanielSWolf/rhubarb-lip-sync/blob/HEAD/README.adoc (2015-10-19, 2880 stars, NOASSERTION): Six
    basic mouth shapes are a long-standing standard.
  - https://github.com/DanielSWolf/rhubarb-lip-sync/blob/HEAD/README.adoc (2015-10-19, 2880 stars, NOASSERTION): Give
    the dialog text for more reliable mouth animation.
- `grade-deliver` (3 read):
  - https://github.com/sqwandr0/paper-collage-studio/blob/HEAD/references/qa-checklist.md (2026-10-23, 0 stars, MIT):
    Whole decode and spec pass, hashes saved, sign-offs recorded apart.
  - https://github.com/sahaib/ink-film/blob/HEAD/learnings.md (2026-09-23, 4 stars, MIT): (general) Tag colour fully.
- `review` (4 read):
  - https://github.com/sqwandr0/paper-collage-studio/blob/HEAD/references/qa-checklist.md (2026-10-23, 0 stars, MIT):
    Check first, middle, last frames and play the action.
  - https://github.com/zxzAndyMAC/Spine-SKILL/blob/HEAD/skills/spine-animation/references/diagnosis-and-lessons.md
    (2026-10-09, 8 stars, NOASSERTION): Clean metrics did not prevent rejection; judge the picture.
  - https://github.com/buildwithhanif/claude-animation-skill/blob/HEAD/plugins/claude-animation/skills/claude-
    animation/references/traps.md (2026-09-23, 215 stars, MIT): (general) A cached preview can show an old version.

## Skill and documentation pages from the arranged pile (this kind's own; read 14 Dec 2026)

- `rig`: https://github.com/codepawl/creator-generalist/blob/HEAD/plugins/3d-generalist/skills/rig-characters/SKILL.md § Rig Characters (MIT, 432 stars)
- `rig`: https://github.com/pengx17/live2d-forge/blob/HEAD/README.md § Quality Gates & VLM Visual Critic (MIT, 398 stars)
- `rig`: https://github.com/luccacerfz/character-factory-skills/blob/HEAD/plugins/character-factory/skills/character-clips/SKILL.md § Eyes (rig with eye.L / eye.R, CENTELHA 2026-11-14) (MIT, 49 stars)
- `rig`: https://github.com/luccacerfz/character-factory-skills/blob/HEAD/plugins/character-factory/skills/character-show/SKILL.md § 3. Walking over the floor without sliding (MIT, 49 stars)
- `compositing`: https://github.com/pengx17/live2d-forge/blob/HEAD/README.md § Choosing a Decomposition Backend (MIT, 398 stars)
- `review`: https://github.com/pengx17/live2d-forge/blob/HEAD/README.md § Quality Gates & VLM Visual Critic (MIT, 398 stars)
