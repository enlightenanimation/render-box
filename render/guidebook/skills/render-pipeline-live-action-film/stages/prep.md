# Stage 1, `prep`: break the script down and plan every day

**For.** Turn the script into the elements each scene needs, a schedule, a shot list a crew can follow and a call
sheet a day. **Takes** the locked script (`render-studio-script` when it is written here). **Hands to** `workflow`
and the shoot.

**Make.**
- `breakdown.json`: per scene, its location, time of day, cast, props, wardrobe, vehicles, effects, sound needs and
  page length; anchored to the script's scene numbers, so a script change shows which scenes moved.
- `schedule.json`: a one-line schedule (scenes grouped by location and day) and the shooting schedule; a scene with
  an effect names its effects shot.
- Shot cards `shots/<id>.json` per setup, as `render-studio-shot-cards` writes them (size, lens, move and reason,
  axis side, key light), plus coverage: which takes cover which lines.
- Previs for any setup whose camera moves or whose effect drives the camera (`render-studio-previs`); a floor plan
  per location with camera and actor marks; storyboards where useful (`render-studio-storyboard`).
- Call sheets per day: call times, scenes, cast, location, safety notes; location and safety forms listed as needed.

**Operations.** `previs.render` (`scene`, `frames`) for lensed layouts; `board.from_previs` for panels;
`typst.compile` for call sheets and the schedule as PDF; `sandbox.run` to check the schedule's arithmetic.

**Check.** Every scene of the script is in exactly one shooting day; every setup on a shot card; every card's lens
is on the camera list; every effect has an effects shot named; the schedule's page counts add to the script's.

**The world holds** the breakdown, schedule, cards, previs scripts and call-sheet sources.

**Usual failures.** A breakdown typed separately from the script, so script changes are lost; coverage that misses
a line; a day planned past its daylight.

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I make storyboard panels from previs?" "How do I write a PDF from a document source?"

**Sources.** Studio: York University Film Production 411 (breakdown, schedules, call sheets, forms). Practice: an
open production suite anchoring breakdown and shot items to the script text (GPL-3.0); an open planning suite ordering
import, floor plan, lined script, blocking, coverage, storyboard, crew, schedule. See [../SOURCES.md](../SOURCES.md).
