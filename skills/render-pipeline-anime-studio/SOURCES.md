# Sources: render-pipeline-anime-studio

Every sentence in this skill is our own. Nothing was copied; each line says what was learned and under what terms.
Each page below was fetched and the passage read. Practice from X stays in the private working file; only public
pages are named.

- Washi's Blog, "Anime Production - Detailed Guide to How Anime is Made", 18 Jan 2011,
  https://washiblog.wordpress.com/2011/01/18/anime-production-detailed-guide-to-how-anime-is-made-and-the-talent-behind-it/,
  read 14 Dec 2026: storyboards in five columns (cut, layout, action, dialogue, time); layouts drawn at paper size
  with cel placement, camera movement and the background's structure; key drawings mark distinct positions and carry
  shading lines; in-betweens drawn to the key animator's instructions and traced clean, none simulated by computer;
  painting to a set palette along the shading lines; compositing on a computer. Facts only, restated.
- OpenToonz manual, "Production Workflow" and "Creating Cutout Animation", version 1.7.1,
  https://opentoonz.readthedocs.io/en/latest/production_workflow.html, read 14 Dec 2026; OpenToonz is BSD-3-Clause
  (https://github.com/opentoonz/opentoonz): the Xsheet as the one place that times every element; colour models
  for accurate colour reference; palette styles linked to lines and fills; compositing with keyed camera and columns.
  No code taken.
- Render Box grid lessons for the anime and toon-and-cel styles (our own index, read sources listed there): twos by
  default with ones and threes; cels warm and backgrounds cool; one fixed light per character; glow, speed lines and
  lens effects at compositing; never an interpolator for in-betweens; the step, line-width and colour-count checks.

## Practice (read by the practice dig, 14 Dec 2026; GitHub pages only are named here)

- blackiseki/anime-mv-art-direction, references 01 to 08, first published 25 Oct 2026, 2 stars: intake questions,
  value separation by grey and thumbnail tests, one screen direction per section, defect scan before taste notes.
- saveacd/anime-shoushu-pv, references on storyboard pacing, acting and satsuei, 2 Dec 2026, 1 star: anticipation
  hold and fast middle, gaze leads the head, numbers for diffusion, trace tint and grain.
- romanovhiga/kontemino, README, 25 Oct 2026, 33 stars: a working storyboard artist's tool timing panels in
  6-frame steps at 24 fps.
- TakatoPhy/anime-pipeline-survey, formats pages, 28 Aug 2026, 1 star: retake cards name key or in-between numbers;
  the common paint tool has no cross-frame colour comparison.
- EGSECDA/vocaloid-style-mv-pipeline, references 08 and 09, 4 Oct 2026, 349 stars: cuts on beats, delivery set,
  review by stills, contact sheets and repeat passes.
- Kira-Upscale/nakawari, README, 9 Dec 2026: an interpolation model for anime in-betweens with unpublished weights;
  read as evidence that interpolated middles remain a research problem, not used.
- Reddit refused the dig's machine; no Reddit thread is cited for anime.

## Practitioner sources by stage (read 14 Dec 2026; X posts counted, not named)

- `brief` (4 read):
  - https://github.com/blackiseki/anime-mv-art-direction/blob/HEAD/references/02-concept.md (2026-10-25, 2 stars,
    MIT): A thesis is a drawable mechanism that replaces an abstract mood; four pass conditions.
  - https://github.com/blackiseki/anime-mv-art-direction/blob/HEAD/references/01-intake.md (2026-10-25, 2 stars, MIT):
    Two batches of intake questions; ask which moment causes the feeling.
  - https://www.reddit.com/r/Screenwriting/comments/18o9j3b/ (2023-12-22, 0 upvotes, 8 comments): (general animation)
    A short film carries one idea; simple is what the production time affords.
- `script` (5 read):
  - https://github.com/ouyangevan/codex-short-drama-pipeline-skill/blob/HEAD/skills/short-drama-
    pipeline/references/qc-gates.md (2026-07-06, 8 stars, MIT): Each stage has blockers that are not warnings; a scene
    that contradicts the script stops the run.
  - https://www.reddit.com/r/animation/comments/1sn3yei/what_is_the_effective_pipeline_for_animation/ (2026-04-16, 3
    score, 11 comments): Small productions order it script, storyboard, animatic, animation.
- `design` (4 read):
  - https://github.com/blackiseki/anime-mv-art-direction/blob/HEAD/references/03-color.md (2026-10-25, 2 stars, MIT):
    Value structure before hue: three value bands, 30 steps of separation, grey and thumbnail tests.
- `e-konte` (5 read):
  - https://github.com/saveacd/anime-shoushu-pv/blob/HEAD/skills/anime-shoushu-pv/references/director-storyboarding-
    pacing.md (2026-12-02, 1 stars, MIT): Place the next cut's subject where the eye ended; hold back before the
    chorus.
  - https://github.com/romanovhiga/kontemino/blob/HEAD/README.md (2026-10-25, 33 stars): A working storyboard artist
    built a tool: panels in 6-frame steps, camera keys, 24 fps export.
- `layout` (6 read):
  - https://github.com/blackiseki/anime-mv-art-direction/blob/HEAD/references/04-shot.md (2026-10-25, 2 stars, MIT):
    Camera height carries power; keep one screen direction inside a section.
  - https://www.reddit.com/r/animation/comments/17fj59d/how_do_layout_or_genga_work/ (2023-10-24, 2 score, 2
    comments): Layout and key drawings carry timing marks and colour notes for shadow and highlight.
- `genga` (6 read):
  - https://github.com/saveacd/anime-shoushu-pv/blob/HEAD/skills/anime-shoushu-pv/references/animator-acting-craft.md
    (2026-12-02, 1 stars, MIT): Anticipation hold, one or two frames for the fast middle, settle; gaze leads head.
  - https://www.reddit.com/r/animation/comments/1wpjuko/how_do_i_improve_my_rough_animation_so_my_cleanup/
    (2026-09-25, 6 score, 7 comments): Do a second, cleaner rough pass before clean-up.
- `douga` (6 read):
  - https://github.com/Kira-Upscale/nakawari/blob/HEAD/README.md (2026-12-09, 0 stars, MIT): Interpolation model for
    anime, scored on 63 hidden middle frames; weights not published.
  - https://www.reddit.com/r/animation/comments/1iupdse/advice_on_clean_up/ (2025-02-21, 90 score, 25 comments): Clean
    keys first, then breakdowns and in-betweens, with onion skin.
- `backgrounds` (4 read):
  - https://github.com/blackiseki/anime-mv-art-direction/blob/HEAD/references/03-color.md (2026-10-25, 2 stars, MIT):
    Two base value plans, low key or high key; subject must separate from the ground.
- `shiage` (4 read):
  - https://github.com/TakatoPhy/anime-pipeline-survey/blob/HEAD/formats/paintman_functions.md (2026-08-28, 1 stars,
    CC-BY-4.0): Of 514 documented functions none compares colours across a cut or against the chart.
- `satsuei` (5 read):
  - https://github.com/saveacd/anime-shoushu-pv/blob/HEAD/skills/anime-shoushu-pv/references/satsuei-compositing-and-
    code.md (2026-12-02, 1 stars, MIT): Numbers for T-light, trace tint, diffusion and grain.
  - https://www.reddit.com/r/animation/comments/1vhy1us/in_need_of_desperate_help_in_compositing_my/ (2026-08-07, 0
    score, 6 comments): Require project files from animators; camera moves are often baked in.
- `edit` (3 read):
  - https://github.com/EGSECDA/vocaloid-style-mv-pipeline/blob/HEAD/skills/vocaloid-style-mv/references/09-qa-and-
    lessons.md (2026-10-04, 349 stars, MIT): Cuts on beats and onsets, stops used, ending lands on the last cut.
- `sound` (3 read):
  - https://github.com/blackiseki/anime-mv-art-direction/blob/HEAD/references/01-intake.md (2026-10-25, 2 stars, MIT):
    Listen without picture and tabulate time, section, energy and events first.
- `grade-deliver` (3 read):
  - https://github.com/blackiseki/anime-mv-art-direction/blob/HEAD/references/07-review.md (2026-10-25, 2 stars, MIT):
    Vertical cropped from wide is an anti-pattern; compose vertical at board stage.
  - https://github.com/EGSECDA/vocaloid-style-mv-pipeline/blob/HEAD/skills/vocaloid-style-mv/references/08-render-and-
    delivery.md (2026-10-04, 349 stars, MIT): Deliverable set with encode settings for wide, vertical, share and
    preview.
- `review` (4 read):
  - https://github.com/blackiseki/anime-mv-art-direction/blob/HEAD/references/08-audit.md (2026-10-25, 2 stars, MIT):
    Run the defect scan before any taste comment.
  - https://github.com/EGSECDA/vocaloid-style-mv-pipeline/blob/HEAD/skills/vocaloid-style-mv/references/09-qa-and-
    lessons.md (2026-10-04, 349 stars, MIT): Stills, render, contact sheets, fix, repeat; check designed beats before
    fixing.
  - https://github.com/TakatoPhy/anime-pipeline-survey/blob/HEAD/formats/timesheets_japanese_handbook.md (2026-08-28,
    1 stars, CC-BY-4.0): Retake card states whether the number is genga or douga.
  - https://gyakusan-enshutsu.site/%E3%82%BF%E3%82%A4%E3%83%A0%E3%82%B7%E3%83%BC%E3%83%88%E8%89%B2%E3%80%85/
    (2026-01-24, 1081 likes): Beginner sheet errors cause retakes; learn the columns and line marks.

## Skill and documentation pages from the arranged pile (this kind's own; read 14 Dec 2026)

- `e-konte`: https://github.com/mengxiujie/ManjuForge/blob/HEAD/SKILL.md § 与 anime-storyboard-artist 的关系 (licence unknown)
- `e-konte`: https://github.com/stentas/skill-c2v/blob/HEAD/SKILL.md § Workflow and checkpoints (licence unknown)
- `genga`: https://github.com/finktheartist/sakuga-vfx/blob/HEAD/skills/sakuga-vfx/SKILL.md § Sakuga VFX (MIT, 1631 stars)
- `genga`: https://github.com/finktheartist/sakuga-vfx/blob/HEAD/llms.txt § Sakuga VFX (MIT, 1631 stars)
- `satsuei`: https://github.com/pengx17/live2d-forge/blob/HEAD/README.md § Choosing a Decomposition Backend (MIT, 398 stars)
- `edit`: https://github.com/AKCodez/higgsfield-claude-skills/blob/HEAD/08-anime-action/SKILL.md § Audio Pacing (none, 530 stars)
- `sound`: https://github.com/AKCodez/higgsfield-claude-skills/blob/HEAD/08-anime-action/SKILL.md § Anime Sound Design & Audio Elements (none, 530 stars)
- `review`: https://github.com/pengx17/live2d-forge/blob/HEAD/README.md § Quality Gates & VLM Visual Critic (MIT, 398 stars)
