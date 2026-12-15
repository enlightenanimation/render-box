# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- State mating dimensions and clearances before modelling. Otherwise: a handsome part that does not fit.
- Pass expected size, volume and solid count to the build. Otherwise: a wrong part that still builds.
- Model in millimetres and say so. Otherwise: a part a thousand times too small in the slicer.
- Leave clearance for the process: holes print small on FDM. Otherwise: press fits that crack and holes that need drilling.
- Keep one flat face for the bed. Otherwise: supports everywhere.
- Fillet last. Otherwise: fillets that fail when an earlier dimension changes.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From tangency-labs/solidcraft, solidcraft-checking/SKILL.md (Apache-2.0; the check loop read).**
- Work like code with tests. Write the checks before the first build: each thing the result must satisfy, how it is measured, the number expected (worked out by hand) and the tolerance.
- One build that reports success proves nothing. After a fix, run every check again, not only the one that failed.
- A picture is for the person to look at, never a check. Report each check as expected, measured, pass or fail, and say plainly what still fails.
- Example of a fit stated as a check: an M6 clearance hole is 6.4 to 6.6 mm.
- checked: ops ok (`cad.build` judges size, volume and solid count from its params) · names: the source's own commands not carried · licence read (Apache-2.0)

**From earthtojake/text-to-cad, skills/cad/SKILL.md and skills/engineering-drawing/SKILL.md (MIT; rule lines read).**
- A snapshot shows arrangement and appearance; a number comes from the geometry, never from a picture.
- Review from the inside out: a part alone before it is placed in an assembly.
- A check that fails to run has shown nothing. Beside what a check passed, say what it cannot see.
- Add manufacturing features (draft, reliefs, tool radii) only when the request names a process; a process chosen by the agent is an assumption to report.
- On a drawing, a dimension that lands on blank paper usually means the part was built from a corner and assumed centred: check the bounding box. A dimension without a stated tolerance is nominal.
- checked: ops ok (`cad.build`, `model.preview`) · names: build123d is the engine both use; the source's `cad` commands are not ours · licence read (MIT)

**From synthetic-sciences/openscience, lab-hardware-cad/SKILL.md (Apache-2.0; rule lines read).**
- Every mating dimension gets a nominal value, a tolerance and the clearance or interference intended, with the reason.
- Size a hole or slot from the mating part at its largest allowed size, then add clearance. Sized from nominal, it fits only the smaller half of real parts.
- Name every parameter with its unit (`bore_d_mm`, `wall_t_mm`); no bare numbers in the body except 0, 1 and 2.
- The process sets the minimum wall, the minimum feature and the tolerance that can be held: filament printing does not hold 0.05 mm.
- checked: ops ok (`cad.build`) · names ok (no identifiers of ours) · licence read (Apache-2.0)

**From rawwerks/VibeCAD, build123d and model-compare skills (MIT; headings and warnings read).**
- A known trap when writing build123d: there is no exporters module to import from; export through the shape's own functions. `cad.build` writes the files itself, so a script should not export at all.
- checked: ops ok (`cad.build` declares its own outputs) · names: the trap is the source's claim, not tested here · licence read (MIT)
