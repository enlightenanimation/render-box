# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Make every period divide the loop length. Otherwise: a seam that pops once a cycle.
- Measure the seam against a neighbouring pair of frames. Otherwise: a loop judged by eye that stutters in the engine.
- Leave each cell's border empty. Otherwise: neighbouring frames bleed when the engine filters the sheet.
- Judge at the size the game plays it. Otherwise: detail nobody sees and a silhouette that does not read.
- Ship three seeds of a repeated effect. Otherwise: the same puff stamped across the screen.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From arjun988/blender-skills, vfx-fx/SKILL.md and its three reference notes (MIT).**
- Write a timing brief before simulating: start frame, anticipation, peak frame, tail, the camera, whether the silhouette reads, game or cinematic.
- Approve motion at low domain resolution or low particle count, then raise it; cache before the final render.
- A volume domain fits the action plus 10 to 20 percent; open only the borders smoke should leave through. Huge empty domains and unbounded particle counts are the two failures.
- For a game, bake fire and smoke to a flipbook or to mesh cards rather than exporting volumes; keep the pivot at the spawn point and write the lifetime in frames.
- checked: ops ok (`blender.preview`, `blender.render`) · names: Blender terms are the source's, not verified in the Blender source · licence read (MIT in the skill file)

**From scenario-labs/skills, scenario-godot-vfx/SKILL.md (MIT; rule lines read).**
- Judge frames, never the editor's settings: render at a fixed rate so frame k is time k/60 s, and look at one contact sheet a renderer.
- Fire that turns into smoke in one sheet uses premultiplied alpha: low alpha adds light, high alpha covers; fade by going to black with alpha 0. A flipbook meant for this must be exported premultiplied and say so in its JSON.
- Fix the seed and step time by hand for repeatable frames.
- Overdraw is the cost: size quads to the camera distance the game uses and judge at that size.
- checked: ops ok (`video.frames`, `image.sheet`) · names: Godot property names not carried · licence read (MIT)

**From majidmanzarpour/threejs-game-skills, threejs-aaa-vfx-builder/SKILL.md (MIT; rule lines read).**
- Shape and value before glow: the effect must read as a clear dark-to-bright silhouette with bloom off.
- Five beats, never a flat loop or an instant pop: anticipation, telegraph, a 50 to 110 ms hold, a 1 to 3 frame impact, dissipation.
- Different abilities need different silhouettes (rails, cones, cages, tendrils, waves), not one spinning circle recoloured.
- checked: ops none named · names: three.js class names not carried · licence read (MIT)

**From omer-metin/skills-for-antigravity, vfx-realtime/SKILL.md (Apache-2.0).**
- Shape, timing, colour, in that order: silhouette and direction first, then anticipation and follow-through, then value contrast against the background.
- If it reads in greyscale it reads everywhere: check a greyscale copy of the judging sheet.
- The cheapest effect is the one left out; anticipation carries most of a hit.
- checked: ops none named · licence read (Apache-2.0)

**From H-Style RBD Nodes (GPL-3.0-or-later, runs inside Blender).**
- Destruction for a game ships as a vertex-animation texture or as bones, one per piece; pieces that never separate can share one texture column or bone (the export's merge option) to stay inside the engine's budget.
- Fracture a closed, welded mesh only; open or doubled edges come out as missing or open pieces.
- checked: ops ok (`blender.render` with `extensions`) · names: the operators read in the 1.0.2 archive · licence read (GPL-3.0-or-later, listing and manifest)

**From Remirdy/ReelSyntax, motionpilot-vfx-flipbook/SKILL.md (MIT) and jame581/GodotPrompter, particles-vfx/SKILL.md (MIT).**
- A flipbook package is: the RGBA frame sequence, the packed atlas, an engine manifest, and three audits: alpha bleeding at cell edges, the loop seam, and overdraw.
- Engines read a sheet by its column and row counts and play the frames over a particle's lifetime, so the JSON beside the sheet must give columns, rows and frame count exactly.
- checked: ops ok (`sandbox.run` for the pack, `measure.visual` for the seam) · names: no audit operation of ours exists (see Not available yet) · licence read (MIT, both)
