# A person who walks, sees you, smiles and waves

World source: every file here. Run on the hosted CPU service on 21 Dec 2026; each frame was looked at. Four seconds,
720 x 1280, 24 fps. Calls in order:

1. `human.build` `{"cast": "cast.json"}` > `walker.blend`: a dressed body, 53 bones, 52 face keys, its textures packed.
2. `motion.layer` `{"base": "walk.json", "layer": "wave.json", "mask": "right_arm", "at_s": 1.2, "speed": 0.75, "palm": true}`
   > `layered.bvh`: a captured wave on a captured walk; the feet and the travel stay the walk's.
3. `motion.retarget` `{"figure": "walker.blend", "source": "layered.bvh", "options": "options.json", "name": "act"}`
   > `act.blend`, `motion.json`, `report.json`: both feet must show plants in the `foot_lock` pass.
4. `measure.motion` `{"motion": "motion.json", "max_skate": 0.05, "max_penetration": 0.01, "max_jerk": 3000}`: skate
   read 0.033 m/s. The jerk limit is raised for the waving fingertips (1,581 m/s^3).
5. `face.expression` `{"keys": "keys.json", "fps": 24}` > `face.json`: the eyes find the viewer, then joy, then a smile.
6. `blender.render` `{"blend": "act.blend", "script": "shot.bpy.py", "samples": 32, "denoise": true, "engine": "CYCLES",
   "resolution_x": 720, "resolution_y": 1280, "frame_start": 9, "frame_end": 104}` with `face.json` and `shot.json`.
   Judge at 540 x 960 and 16 samples first: about 3.5 machine seconds a frame.
7. `ffmpeg.run` to encode. A range over 24 frames comes back as items, each with its own frames.

For a cycle in place, use `drift: "in_place"` in `options.json` and drop steps 2 and 5. The order that reads as alive:
eyes (frame 12), head (14 to 30), smile and hand (from 25), and the hand down before the smile fades.
