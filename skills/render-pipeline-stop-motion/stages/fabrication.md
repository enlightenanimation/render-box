# Stage 6, `fabrication`: puppets, mouths, set and props

**For.** Build what the camera will photograph so that every pose on the boards can be held: puppets that stand and
bend, replacement mouths for the dialogue, a set and props that never move unless posed.

**Takes.** From `design`: puppet and set designs, the material and the light. From `animatic`: every pose the
boards need, and the dialogue's mouth shapes.

**Makes.** Shot route (the person's work, handed over as photographs): a turnaround of each puppet (front, side,
back), the mouth set laid out, the set from the camera position. Made route, in the world under `build/`:
- `puppets/<id>.blend`: the body with an armature inside and a sculpted surface outside; joints only where the
  boards bend; a fingerprint-scale noise in the surface material, because pressed clay is never smooth.
- `puppets/<id>_mouths/`: replacement mouths as shape keys from a template head (`face.shapes_from_template`), the
  nine shapes `face.visemes` names or the six it folds them into.
- `set/set.blend` and `set/materials/`: the set and its surfaces (`material.synth` from measured material names for
  wood, paper or cloth, with relief and dirt for handmade texture).

**Operations.** `face.shapes_from_template` for mouth shape keys (`face.visemes` names the shapes);
`material.synth` for set surfaces; `model.preview` to look at each part from another side; `blender.preview` for a
quick lit look at a pose; `rig.build` when a puppet has a body no standard rig fits (four legs, a tail).

**Settings that matter.** Scale: one twelfth of life sits on a tabletop set with a macro lens. Surface: matte,
roughness high, with visible thumb marks; a little subsurface for clay. Light: a warm key, soft fill, contact shadows;
white surfaces chosen a shade cool, since a warm key turns them beige.

**Check that ends the round.** Pose test: the puppet put in every key pose the boards name, rendered with
`blender.preview` (made route) or photographed (shot route), and each pose standing on its own contact with no part
through another; the mouths cover every shape the dialogue's `face.visemes` cues use. A pose that cannot be held
goes back to the build, not to the shoot.

**World holds after.** Puppets, mouths, set and props, and the pose test.

**Usual failures.** Joints where the boards need none (the puppet sags); a mouth set missing a shape the dialogue
needs; set pieces not fixed down; perfect, glossy surfaces that read as computer graphics.

**Hosted.** A frontier image model may draw design turnarounds from the sheet (frontier first); the built puppet is
the open or shot route.

**Ask the index.** "How do I carry mouth shape keys from a template head?" "Which material names give a wood or
paper surface?"

**Sources.** `SOURCES.md`: practice on armature-inside, sculpt-outside puppets, swappable mouths and fixing
everything down (thin: practitioner detail on armature building was not found).
