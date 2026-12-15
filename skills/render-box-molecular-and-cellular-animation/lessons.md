# Lessons

These rules come from published practice and from reading the tools; the take named last was run through the judge. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Build atoms from real coordinates and check bond lengths. Otherwise: an eye-placed model shows a molecule that does not exist.
- Mark illustrative motion as illustrative and real time in ps or ns. Otherwise: viewers read a cartoon as a measured trajectory.
- Keep one element colour convention (CPK) with a legend. Otherwise: colours change between shots and atoms are misread. Source: https://en.wikipedia.org/wiki/CPK_coloring
- Name the structure source on screen. Otherwise: the render cannot be traced to its PDB entry. Source: https://www.rcsb.org/
- Keep surface styles for small structures or few frames. Otherwise: a surface on a large complex costs many times a cartoon's frame time (4HHB in cartoon took 11 s a frame on 16 vCPU). Source: blender.render's measured note; https://bradyajohnston.github.io/MolecularNodes/
