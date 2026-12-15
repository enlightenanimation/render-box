# Lessons: render-box-glsl

When a gate fails because of something this skill should have prevented, the fix becomes one rule in the list below.
Write it as `- <rule>. Why: <what failed, with the number>. (gate <stage> round <n>)`, newest first, one line each.
At each release, rules the SKILL.md text has absorbed are removed from here.

## Rules

- A Shadertoy-form shader may begin with `#version 300 es` and no other version; leave the line out or write exactly that. Why: 17 of the 19 GLSL rollouts in the first-set baseline that never rendered led with `#version 300 es` before the engine's own prelude and failed with "'#version' : must occur first"; the engine now drops that one line and refuses any other version by name (3a270035c). (gate render round 1)

- Name noise in `noise` instead of pasting it: a pasted copy of `mod289` or `snoise` beside the library is a compile error, and two pasted noises with their own helpers collide; the op renames the library helpers so they never meet yours.
