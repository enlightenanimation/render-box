# Lessons

These rules come from published practice and from reading the tools; the take named last was run through the judge. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Project every place once and draw from the projected values. Otherwise: pins and route drift apart between scenes.
- Reveal the route by distance travelled, not by frame count alone. Otherwise: short legs flash by and long legs crawl.
- Judge a route reveal with min_changed 0.01, not 0.05. Otherwise: a true take fails; the first take's route changed 1.4 percent of the frame.
- State any vertical exaggeration on screen. Otherwise: viewers read mountains as steeper than they are.
- Light relief from the upper left (azimuth 315 degrees). Otherwise: valleys read as ridges. Source: https://pro.arcgis.com/en/pro-app/latest/tool-reference/3d-analyst/how-hillshade-works.htm
- Read a supplied elevation file once at 64 cells and look at `geo` before the real call. Otherwise: an undeclared no-data value (-32768) becomes a pit thousands of metres deep; the test raster's `nodata_share` and `elevation_range_m` show it at once.
- Give pins and the route in the elevation file's own frame through `procgen.terrain` `points`, and place everything else through `geo.scene`. Otherwise: a scene script that projects again puts pins metres off the ground they name; the contract test lands a pin on its pixel's elevation to 1 mm.
- Shrink Web Mercator metres by the cosine of latitude before calling them ground metres. Otherwise: tiles at 47 degrees north make the land half again too wide.
- Export tiles before the call and pass the file; the render machine's network is closed. Otherwise: a tile URL fails on the machine and nothing says which tiles were meant.
- Pass streets as a saved .osm file read with ox.graph_from_xml. Otherwise: ox.graph_from_place calls the internet, which the render machine does not have, and the call fails.
- Keep a MapLibre camera inside tiles that loaded before the timeline started. Otherwise: a sought frame shows grey squares.
