# Field notes for render-box-lottie-thorvg

Notes in our own words from published guides and skills, one section a source (all listed in `SOURCES.md`). Operation names were checked against this release; a name marked "proposed" does not exist. A tool named here that the skill does not teach is not installed: verify before relying on it.

### LottieFiles/dotlottie-web/SKILL.md (MIT)

**What it teaches that this skill lacks**

- Prefer the `.lottie` container to bare `.json` (smaller, can hold several animations, themes and state machines).
- Slots make one animation themeable without editing shapes: list slot ids and types, then set a colour, scalar, vector, gradient or text slot, and reset or clear them. A logo sting can ship once and take brand colours through slots.
- State machines take numeric inputs and events (click, complete): the route for interactive vector pieces.
- Frame-exact reads: autoplay off, call set-frame after load (it renders synchronously), and read raw RGBA from the player buffer (width x height x 4).
- A worker player exists for many animations on one page; not needed in capture.

**Where it sits in the agent loop:** write source (slots as parameters), render, compare variants by slot values.

**What does not transfer:** Checked in ops.py: lottie.render plays a Lottie JSON with lottie-web in Chrome (not ThorVG, not dotLottie); params are animation, width and still_frame; embedded images must be data URIs. It takes no `.lottie` container, no slots and no state machine. So: unpack to JSON, apply a theme by editing the JSON values before the call, and use a web.capture or interactive.play page for anything interactive.
