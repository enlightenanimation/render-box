# Lessons

These rules come from published practice and from reading the tools, and from one judged take of this skill
(14 Dec 2026). When a run fails for a reason this skill did not warn about, add one line below: the rule, its reason and
the check that taught it. Keep only rules that still hold, and prune the list at each release.

## Rules

- Name the projection. Otherwise: distances a viewer cannot trust.
- Draw flights as great circles. Otherwise: a route no plane flies.
- Keep the route the one accent. Otherwise: the line is lost in the basemap.
- Credit the map data. Otherwise: a licence broken on a public post.
- Place all text at least 5 percent in from every edge before the first render. Otherwise: the first take fails `measure.layout` on the safe area (judged take, 14 Dec 2026: the first take of each of the six new project types failed it).
- Print a route's distance from the summed edge lengths of the graph you drew. Otherwise: the number on screen and the line disagree.
- Register a MapLibre page's timeline only after its first idle. Otherwise: early frames capture half-loaded tiles.
