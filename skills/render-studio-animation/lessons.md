# Lessons: render-studio-animation

When an animation gate fails, write the cause here as one rule an agent can follow, with the shot id and the date.
A rule that keeps recurring becomes a check in motion_check.py or a line in SKILL.md; prune this list each release.
Keep each entry to one line: the rule, then why, then where it was learned.

## Rules

## Choosing and checking image components

When assembling a person with `mpfb`, verify `makehuman-system-assets` matches the rig and that `faceunits01` expression targets survived export. Check a neutral face and one isolated target before combining curves. For body motion record the `motion-library` clip, its source pack (`motion-library-ual1` or `motion-library-ual2`) and frame rate. Measure foot sliding after retargeting. Check the clip's licence and attribution before delivery.
