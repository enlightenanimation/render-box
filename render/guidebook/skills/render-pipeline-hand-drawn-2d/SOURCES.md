# Sources: render-pipeline-hand-drawn-2d

Every sentence in this skill is our own. Nothing was copied; each line says what was learned and under what terms.
Each page was fetched and its passage read. The drawing stages' own sources are in `render-pipeline-anime-studio`'s
SOURCES.md. Practice from X stays in the private working file; only public pages are named.

- OpenToonz manual 1.7.1, "Production Workflow" and "Working in Xsheet",
  https://opentoonz.readthedocs.io/en/latest/production_workflow.html, read 14 Dec 2026; OpenToonz is BSD-3-Clause:
  the traditional workflow (drawings defined on the Xsheet, scanned or drawn, cleaned up, painted with palette
  styles linked to lines and fills, composited with keyed camera and columns). No code taken.
- Render Box grid lessons for the toon-and-cel, hand-drawn sketch and mid-century cartoon styles (our own index, read
  sources listed there): limited animation with held key poses; boil from a few traced variants cycled, never
  re-randomised each frame; backgrounds designed to support flat figures; one palette checked before grain.

## Practice (read by the practice dig, 14 Dec 2026)

- jonrusso/hand-drawn-2d-animation, references on story, shots, finishing and QA (Apache-2.0): an exposure sheet of
  one row a drawing with its thought; acts joined by frame count; full speed once, then frame by frame at each cut.
- buildwithhanif/claude-animation-skill, references (MIT): change in one or two frames and hold, easing the settle;
  the camera on ones while drawings are on twos; pans with the background at 105 percent or more.
- sahaib/ink-film, learnings (MIT): a voice mix shorter than the picture cut the film's last frames; muxing to the
  shorter stream drops the last frame.

## Practice from Reddit threads (read by the practice dig, 14 Dec 2026; addresses only)

- https://www.reddit.com/r/animation/comments/194okp6/does_anyone_have_some_tips_for_doing_inbetweens/ : roll the
  drawings to check arcs and volumes, not onion skin alone.
- https://www.reddit.com/r/animation/comments/1rwc86d/student_film_animatic_feedback_on_pacing_shot/ : show the
  animatic to people new to it; if it needs explaining, fix the story.

## Practitioner sources by stage (read 14 Dec 2026; X posts counted, not named)

- `brief` (4 read):
  - https://github.com/jonrusso/hand-drawn-2d-animation/blob/HEAD/skills/hand-drawn-2d-animation/references/01-story-
    interview.md (2026-10-24, 14 stars, Apache-2.0): The interview ends only when nothing is left to guess.
  - https://github.com/buildwithhanif/claude-animation-skill/blob/HEAD/plugins/claude-animation/skills/claude-
    animation/references/workflow.md (2026-09-23, 215 stars, MIT): Brief is one paragraph: audience, three beats,
    length, format, style.
  - https://www.reddit.com/r/animation/comments/1tzn4ds/things_to_know_before_starting_a_short_film/ (2026-06-07, 2
    score, 7 comments): Count the frames before committing to a length.
- `script` (3 read):
  - https://github.com/buildwithhanif/claude-animation-skill/blob/HEAD/plugins/claude-animation/skills/claude-
    animation/references/workflow.md (2026-09-23, 215 stars, MIT): Beat sheet: every beat has start, length, action to
    end state, camera, sound cue.
  - https://github.com/sahaib/ink-film/blob/HEAD/learnings.md (2026-09-23, 4 stars, MIT): Writing back the meaning and
    asking two or three questions got boards approved in one pass.
- `design` (5 read):
  - https://github.com/jonrusso/hand-drawn-2d-animation/blob/HEAD/skills/hand-drawn-2d-animation/references/02-story-
    bible.md (2026-10-24, 14 stars, Apache-2.0): A sheet must say how the character moves and thinks, not only looks.
  - https://github.com/buildwithhanif/claude-animation-skill/blob/HEAD/plugins/claude-animation/skills/claude-
    animation/references/workflow.md (2026-09-23, 215 stars, MIT): Paste the style bible at the top of the source so
    the look does not drift.
  - https://www.reddit.com/r/animation/comments/qyv95x/how_to_plan_and_organise_a_short_animated_film/ (2021-11-21, 15
    score, 8 comments): Turnarounds, expression and lip-sync sheets, then a colour script from the board.
- `storyboard` (4 read):
  - https://github.com/jonrusso/hand-drawn-2d-animation/blob/HEAD/skills/hand-drawn-2d-animation/references/03-shots-
    and-storyboard.md (2026-10-24, 14 stars, Apache-2.0): The shot list is the contract; each shot names what it
    needs.
  - https://www.reddit.com/r/animation/comments/1vy8d6l/best_techniques_to_make_a_3_minute_short_film_on/ (2026-08-25,
    2 score, 5 comments): Storyboard before rigging, so you draw only the views needed.
- `animatic` (5 read):
  - https://github.com/jonrusso/hand-drawn-2d-animation/blob/HEAD/skills/hand-drawn-2d-animation/references/03-shots-
    and-storyboard.md (2026-10-24, 14 stars, Apache-2.0): Rhythm is fixed at animatic stage.
  - https://www.reddit.com/r/animation/comments/1rwc86d/student_film_animatic_feedback_on_pacing_shot/ (2026-03-17, 10
    score, 11 comments): Show the animatic to strangers; if it needs explaining, fix the story.
  - https://www.reddit.com/r/animation/comments/1cazy33/started_a_rough_animatic_any_advice/ (2024-04-23, 7 score, 26
    comments): An animatic is for timing and stays simple enough to change.
  - https://youtu.be/H10rQoSg41c (2021-03-31, 511 likes): Grease Pencil boards can be staged in 3D space to make a
    2D/3D animatic.
- `layout-bg` (3 read):
  - https://github.com/jonrusso/hand-drawn-2d-animation/blob/HEAD/skills/hand-drawn-2d-animation/references/02-story-
    bible.md (2026-10-24, 14 stars, Apache-2.0): A place sheet gives geography, path, light direction and layers.
- `key-animation` (5 read):
  - https://github.com/jonrusso/hand-drawn-2d-animation/blob/HEAD/skills/hand-drawn-2d-animation/references/03-shots-
    and-storyboard.md (2026-10-24, 14 stars, Apache-2.0): Exposure sheet: one row per drawing with thought, type,
    exposure, eyes, contact.
  - https://github.com/buildwithhanif/claude-animation-skill/blob/HEAD/plugins/claude-animation/skills/claude-
    animation/references/motion.md (2026-09-23, 215 stars, MIT): Change in one or two frames and hold; ease the
    settle, not the change.
  - https://www.reddit.com/r/animation/comments/1s97qll/how_do_you_get_a_feel_for_timing/ (2026-04-01, 3 score, 6
    comments): Act the action out or film reference.
- `cleanup` (6 read):
  - https://github.com/buildwithhanif/claude-animation-skill/blob/HEAD/plugins/claude-animation/skills/claude-
    animation/references/motion.md (2026-09-23, 215 stars, MIT): Boil is a choice with a meaning; camera stays on ones
    when drawing is on twos.
  - https://www.reddit.com/r/animation/comments/194okp6/does_anyone_have_some_tips_for_doing_inbetweens/ (2024-01-12,
    3 score, 6 comments): Roll the drawings to check arcs and volumes, not onion skin alone.
- `ink-paint` (4 read):
  - https://github.com/jonrusso/hand-drawn-2d-animation/blob/HEAD/skills/hand-drawn-2d-animation/references/02-story-
    bible.md (2026-10-24, 14 stars, Apache-2.0): Line colour is set per area; flat colour on characters, weather in
    background.
  - https://www.witstudio.co.jp/openscripts.html (2025-11-12, 2706 likes): A studio publishes some of its TVPaint
    scripts under MIT.
  - https://youtu.be/HVkLqnR9nNk (2020-11-10, 787 likes): Flat and colour cels with fill tools.
- `compositing` (4 read):
  - https://github.com/buildwithhanif/claude-animation-skill/blob/HEAD/plugins/claude-animation/skills/claude-
    animation/references/motion.md (2026-09-23, 215 stars, MIT): Camera moves per shot: locked, slow push, pan at 105
    per cent or more.
  - https://github.com/sahaib/ink-film/blob/HEAD/learnings.md (2026-09-23, 4 stars, MIT): Fade a many-part object as
    one layer so parts do not show through.
- `edit` (3 read):
  - https://github.com/jonrusso/hand-drawn-2d-animation/blob/HEAD/skills/hand-
    drawn-2d-animation/references/08-finishing.md (2026-10-24, 14 stars, Apache-2.0): Join acts by frame count.
  - https://github.com/buildwithhanif/claude-animation-skill/blob/HEAD/plugins/claude-animation/skills/claude-
    animation/references/motion.md (2026-09-23, 215 stars, MIT): Cuts on the beat; transitions carry meaning.
- `sound` (4 read):
  - https://github.com/jonrusso/hand-drawn-2d-animation/blob/HEAD/skills/hand-
    drawn-2d-animation/references/12-sound.md (2026-10-24, 14 stars, Apache-2.0): One master track with known licence
    across the film.
  - https://github.com/sahaib/ink-film/blob/HEAD/learnings.md (2026-09-23, 4 stars, MIT): A voice mix shorter than the
    film cut the last 20 frames; pad the mix to length.
  - https://github.com/buildwithhanif/claude-animation-skill/blob/HEAD/plugins/claude-animation/skills/claude-
    animation/references/traps.md (2026-09-23, 215 stars, MIT): Loud effects clip against the bed; keep each at 0.3 to
    0.6 and normalise.
- `grade-deliver` (4 read):
  - https://github.com/sahaib/ink-film/blob/HEAD/learnings.md (2026-09-23, 4 stars, MIT): Tag matrix, primaries,
    transfer and range; some films only tagged part.
  - https://github.com/sahaib/ink-film/blob/HEAD/learnings.md (2026-09-23, 4 stars, MIT): Muxing to the shorter stream
    drops the last frame.
  - https://www.reddit.com/r/animation/comments/1roiw31/ (2026-03-08, 12 upvotes, 7 comments): When the upload looks
    different, first compare the exported file on the device with the program, to separate export from platform
    compression.
- `review` (4 read):
  - https://github.com/jonrusso/hand-drawn-2d-animation/blob/HEAD/skills/hand-drawn-2d-animation/references/07-qa-and-
    repair.md (2026-10-24, 14 stars, Apache-2.0): Full speed once, then frame by frame at every cut.
  - https://github.com/EGSECDA/vocaloid-style-mv-pipeline/blob/HEAD/skills/vocaloid-style-mv/references/09-qa-and-
    lessons.md (2026-10-04, 349 stars, MIT): Review sheets from the MP4 as timestamped grids.
  - https://github.com/buildwithhanif/claude-animation-skill/blob/HEAD/plugins/claude-animation/skills/claude-
    animation/references/traps.md (2026-09-23, 215 stars, MIT): A preview read from cache showed the old version.

## Skill and documentation pages from the arranged pile (this kind's own; read 14 Dec 2026)

- `storyboard`: https://raw.githubusercontent.com/scenario-labs/skills/HEAD/skills/dcc/blender/scenario-blender-previs-storyboard/SKILL.md § Previs, layout and storyboarding (licence unknown)
- `key-animation`: https://github.com/WU-HAOTIAN34/2dimg2motion/blob/HEAD/SKILL.md § 2. Design Motion Beats and Key Poses (licence unknown)
- `cleanup`: https://github.com/TMHSDigital/Blender-Developer-Tools/blob/HEAD/skills/grease-pencil-v3/SKILL.md § Line Art modifier (NOASSERTION, 24 stars)
- `cleanup`: https://github.com/scenario-labs/skills/blob/HEAD/skills/dcc/blender/scenario-blender-grease-pencil/SKILL.md § Blender 5.2 notes (MIT, 5064 stars)
- `cleanup`: https://github.com/AKCodez/higgsfield-claude-skills/blob/HEAD/03-cartoon/SKILL.md § STYLE 009: Neon Line Art / Glow (none, 530 stars)
- `cleanup`: https://github.com/sideshowroberto/vfx-agent-toolkit/blob/HEAD/plugins/blender-vfx/skills/blender-grease-pencil/SKILL.md § Blender Grease Pencil - traps (MIT, 24 stars)
- `cleanup`: https://github.com/WU-HAOTIAN34/2dimg2motion/blob/HEAD/SKILL.md § 5. Generate Reference-Guided In-Betweens (licence unknown)
- `compositing`: https://github.com/bassimeledath/stix/blob/HEAD/SKILL.md § Step 3: Story Decomposition (licence unknown)
- `compositing`: https://github.com/sandraschi/blender-mcp/blob/HEAD/.opencode/skills/blender-mcp/SKILL.md § 3. Tool catalog (agent path — authoritative) (MIT, 75 stars)
- `edit`: https://github.com/scenario-labs/skills/blob/HEAD/skills/dcc/blender/scenario-blender-grease-pencil/SKILL.md § Workflow (MIT, 5064 stars)
- `edit`: https://github.com/AKCodez/higgsfield-claude-skills/blob/HEAD/03-cartoon/SKILL.md § 06. Timing & Spacing (none, 530 stars)
- `sound`: https://github.com/AKCodez/higgsfield-claude-skills/blob/HEAD/03-cartoon/SKILL.md § Sound Design for Cartoons (none, 530 stars)
- `grade-deliver`: https://github.com/scenario-labs/skills/blob/HEAD/skills/dcc/blender/scenario-blender-expert/SKILL.md § 4. Shared toolkit (scripts/, all tested on 5.2.1) (MIT, 5064 stars)
- `review`: https://github.com/scenario-labs/skills/blob/HEAD/skills/dcc/blender/scenario-blender-grease-pencil/SKILL.md § Quality gates (MIT, 5064 stars)
- `review`: https://github.com/bassimeledath/stix/blob/HEAD/SKILL.md § Step 7: Visual QC (licence unknown)
- `review`: https://raw.githubusercontent.com/scenario-labs/skills/HEAD/skills/dcc/blender/scenario-blender-previs-storyboard/SKILL.md § Quality gates (licence unknown)
