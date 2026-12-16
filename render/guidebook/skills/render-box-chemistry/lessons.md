# Lessons: render-box-chemistry

When a check fails because of something this skill should have prevented, the fix becomes one rule in the list below.
Write it as `- <rule>. Why: <what failed, with the number>. (gate <stage> round <n>)`, newest first, one line each.
At each release, rules the SKILL.md text has absorbed are removed from here.

## Rules
- A measurement an op row cites (its `vram_gib`, its machines, a speed-up) names the exact package versions it ran, and the image pins those versions or is measured again. Why: the G4 MACE reading behind `chem.batch` recorded none, the image pinned mace-torch 0.3.17 with TorchSim 0.7.0, whose cuEquivariance path fuses the convolution and needs OpenEquivariance, and the L4 warm's `chem_mace` failed 1 of its 1 runs, costing a 33-minute bake. (gate image-bake round 1, 9 Dec 2026)
