// Every number the picture depends on, in one place. Cue frames here are shot-relative; sound/cues.json
// holds the same cues on the cut's timeline: picture_frame = the shot's in-frame (edit/cuts.json) + frame.
window.SHOT = {
  id: "s04",
  seed: 7,            // from seeds.json ({"s04": 7}); change the seed, never the code, to get a variant
  fps: 24,
  start: 0.0,         // seconds into the shot; the 2 s test sets 3.0 to look at seconds 3-5
  width: 1920, height: 1080,
  // Picture events that sound must hit. Frame numbers at fps; the same ids appear in sound/cues.json.
  cues: [{ id: "fx_plop", frame: 96 }]
};
