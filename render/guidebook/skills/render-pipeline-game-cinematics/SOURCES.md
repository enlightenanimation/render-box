# Sources

Every sentence in this skill was written for it; nothing is copied. Operation names and parameters come from this
repository's own operation table (Apache-2.0). A source is listed only when its page was fetched and the passage
read; dates and audience are given where the page shows them.

## Practice (repositories), read 14 Dec 2026

- https://github.com/scenario-labs/skills/blob/main/skills/game-engines/unreal/scenario-unreal-cinematics/SKILL.md
  (MIT per the file, status dated 24 Sep 2026; its scripts not yet run in an engine by its own account): cut planned as
  data, timing locked before animating, light from approved masters, one render template; warm-up above 30 frames for
  idle cloth, pre-roll 24 to 48 frames, exclusive end frames, noise fixed at its source, review bitrate fps times two
  thousand, first-frame pop and cut-flash checks. Used in `plan`, `performance`, `light-masters`, `sequence`,
  `render`.
- https://github.com/fallensignalstudios/Cinemafy (no licence shown, cited only, beta, 0 stars; part read through
  the fetch tool's summary): gameplay blend over the first and last cut, one letterbox method, face node placement,
  lip closure failure and fix, one side of the action per scene, shot lights set by light at the face. Used in
  `plan`, `performance`, `light-masters`, `sequence`.
- https://github.com/o3de/o3de.org/blob/main/content/docs/user-guide/visualization/cinematics/adding-lighting-to-scenes.md
  (O3DE documentation, no licence or date shown on the page read): lights off until a shot, visibility tracks, time
  of day by track event in real-time scenes, no ambient lights, cubemap for the darkest shadows, point-light shadow
  angle. Used in `light-masters`, `sequence`.
- This repository's own `render-box-game-engines-physics` (Godot 4.7.2 headless with Movie Maker on the
  Compatibility renderer) for what the open image can run.

## Gaps (marked, not invented)

- Forum practice (Reddit) is being gathered by the social threads and is not folded in yet.
- No studio-published pipeline for game cinematics was read; the stage list is drawn from the practice above and
  the studio stage skills it points to. Pipeline-sources had no table for this kind when it was written.
- No hand-off rule read for engines other than Unreal and O3DE.
- No practitioner digest (forum or skill-file reading) exists yet for game cinematics; the documents below stand in.

## Documents read (open licences, 14 Dec 2026)

Picked by stage from a pile of public agent-skill files; the section named is the passage to open.

- storyboard: https://github.com/vargHQ/skills/blob/HEAD/code-game-trailer/SKILL.md (MIT), section "2. Shot list: 4-8 shots plus title and end card"; https://github.com/vibegameengine/video-motion-craft/blob/HEAD/SKILL.md (MIT), section "2. Storyboard"
- assets: https://github.com/scenario-labs/skills/blob/HEAD/skills/game-engines/unity/scenario-unity-animation/SKILL.md (MIT), section "Workflow"
- layout: https://github.com/vargHQ/skills/blob/HEAD/code-game-trailer/SKILL.md (MIT), section "Gotchas met building this skill"
- animation: https://github.com/dima-rdnv/claude-skills/blob/HEAD/unreal/unreal-sequencer-python/SKILL.md (MIT), section "Easing and hard cuts"; https://github.com/vibegameengine/video-motion-craft/blob/HEAD/SKILL.md (MIT), section "Non-negotiable rules"
- lighting: https://github.com/scenario-labs/skills/blob/HEAD/skills/game-engines/unreal/scenario-unreal-cinematics/SKILL.md (MIT), section "Workflow"; https://github.com/sickn33/agentic-awesome-skills/blob/HEAD/plugins/agentic-awesome-skills-claude/skills/blender-lighting/SKILL.md (MIT), section "Horror Lighting"
- review: https://github.com/scenario-labs/skills/blob/HEAD/skills/game-engines/unreal/scenario-unreal-cinematics/SKILL.md (MIT), section "Quality gates"; https://github.com/scenario-labs/skills/blob/HEAD/skills/game-engines/godot/scenario-godot-animation/SKILL.md (MIT), section "Quality gates"
- brief, script, edit, sound, grade-deliver: no open-licence document from the pile yet.
