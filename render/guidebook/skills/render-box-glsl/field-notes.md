# Field notes for render-box-glsl

Notes in our own words from published guides and skills, one section a source (all listed in `SOURCES.md`). Operation names were checked against this release; a name marked "proposed" does not exist. A tool named here that the skill does not teach is not installed: verify before relying on it.

### anthropics/skills/skills/algorithmic-art/SKILL.md (Apache-2.0)

**What it teaches that this skill lacks**

- Two steps, in this order. First write the look as a short "algorithmic philosophy": a named movement of one or two words and four to six paragraphs on how form emerges (process, behaviour, rule), with no code. Then express it in a seeded sketch.
- The sketch is about 90% algorithm and 10% parameters; the parameters are the few the philosophy names (counts, scales, speeds, palette).
- Always a seed, shown and settable; the same seed gives the same picture; next and previous seed controls let a person explore.
- One self-contained page from a fixed viewer template: seed block and actions fixed, parameter controls generated from the sketch.

**Where it sits in the agent loop:** define the look (this is the clearest online example of look-before-code for generative work), then add complexity by parameter, compare across seeds.

**What does not transfer:** p5 from a CDN (ours is in vendor/, per the web.capture row) and the chat-artifact viewer. In Render Box the philosophy is the look brief in the world state, the seed and parameters are source, web.snapshot renders one seed and image.sheet tiles several for the compare step.

### swyxio/skills/threejs-procedural-vfx/SKILL.md (MIT)

**What it teaches that this skill lacks**

- Design an effect as four parts: an event envelope (when and how strongly), a motion field, a geometry representation, and a shading response. Independent emitters that merely share a colour do not read as one effect.
- Every layer must have a named role: silhouette, motion, illumination or residue. A layer without one is removed.
- Drive everything from normalised lifetime (0 to 1) curves, not scattered time constants.
- Bloom is the response to bright emission, never the effect's only shape.
- Volumes: step-length-weighted accumulation with a small start jitter; convert velocity to volume coordinates with the world-size vector.

**Where it sits in the agent loop:** define the look (layer roles), write source, add complexity one layer at a time.

**What does not transfer:** The sibling skills it routes to (clouds, precipitation, atmosphere) were not read.
