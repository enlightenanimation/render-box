# She walks in, stops, turns to you and says a line

World source: every file here. One person, full body, feet in frame, 1280 x 720, 24 fps, about nine seconds. Calls in order:

1. `human.build` `{"cast": "cast.json"}` > `mara.blend`. She wears trousers; for a loose shirt or a skirt, `cloth.drape` with `make` after step 5.
2. `audio.speak.cpu` `{"script": "line.json"}` > the line's `.wav` and `.words.json` (every sound with its time).
3. `sandbox.run` `hang.py` on those two and `scene.json` > `film_line.wav`, `film_words.json`, `cues.json`, `keys.json`: hands,
   feeling, eyes and blinks, each hung on the start of a word.
4. `motion.gesture` `{"base": "strips.json", "cues": "cues.json"}` > `gestured.bvh`. `strips.json` joins two captures: a walk that
   stops and turns 90 degrees (`cmu.83_37`), and a stand.
5. `motion.retarget` `{"figure": "mara.blend", "source": "gestured.bvh", "options": "options.json", "name": "act"}`. The cleanup does
   what makes it a person: `posture` takes out the performer's slouch, `restep` stands each resting foot flat in one place and turns
   the glide of the join into steps, `soles` (on by itself) puts the shoes on the floor and rolls them from heel to toe,
   `shift_weight` moves the hips from foot to foot, `relax_arms` hangs the arms. Then `measure.motion` on its `motion.json`: `M05_sole_depth` and `M06_sole_slide` pass.
6. `face.visemes` `{"transcript": "film_words.json", "audio": "film_line.wav", "fps": 24}` > the mouth, then `face.expression`
   `{"keys": "keys.json", "mouth": "face.json", "fps": 24}` > the whole face.
7. `blender.render` with `shot.bpy.py`, `shot.json` and `face.json`. Look at every eighth frame at 640 x 360 and 12 samples first.
8. `ffmpeg.run` lays `film_line.wav` under the frames from the shot's first frame (`-ss 0.583`), then a sheet, and `face.readback` on the head
   cropped and enlarged three times (at this size it finds no face in the whole frame).

Measured on the film of these files (22 Dec 2026): a resting foot slides 4.3 mm at most on the first step and under 0.1 mm
afterwards; mouth against sound 0.63, one frame late; lips shut on 3 of 3.

What to look at: the eyes reach the lens before the head, the head before the feet; the hand starts before its word; no foot
moves while the other is in the air.
