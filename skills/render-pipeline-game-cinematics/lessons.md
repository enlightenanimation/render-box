# Lessons

These rules come from published practice, not yet from runs of this pipeline. When a run fails for a reason this
skill did not warn about, add one line: the rule, its reason and the check that taught it. Keep only rules that
still hold, and prune at each release.

## Rules

- **Building before the cut is data.** Write `cut.json` and lock timing before animating; retiming downstream moves
  every cut. Source: https://github.com/scenario-labs/skills (unreal cinematics skill)
- **Off-by-one ranges.** End frames are exclusive; a shot written 0 to 50 renders 50 frames. Source: the same skill.
- **Cold first frames.** Warm up temporal effects and pre-roll cloth, hair and particles before frame one, then
  check frame one against frame two. Source: the same skill.
- **Lighting shot by shot.** Light from approved masters; shot lights set by the light at the face keep exposure
  steady. Source: https://github.com/fallensignalstudios/Cinemafy ; the scenario-labs skill.
- **Cinematic lights leaking into gameplay.** Keep cinematic lights off and drive their visibility from the
  sequence. Source: the O3DE cinematics lighting guide.
- **Two letterboxes.** Use animated bars or the camera's letterbox, never both. Source: Cinemafy.

## Proof run (farm, 14 Dec 2026)

A two-shot pre-rendered Godot 4 cinematic (cut.json with exclusive end frames, a cut at frame 60 of 120, 30 fps)
rendered by Movie Maker under Xvfb on the Compatibility renderer. Cut found on the planned frame; no first-frame pop;
no cut flash. Found: Movie Maker ignored `--resolution 960x540` and recorded 1152x648, the project default, until the
viewport size was set in `project.godot`; the farm's base image had Godot but no `xvfb-run` (Xvfb was installed on
the machine, the hosted image carries it).
