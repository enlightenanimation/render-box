# A person talking to the camera

You make a 12-second film of a woman on a rooftop telling the camera, in three sentences, why she blocks a scene in
grey boxes before she films it. It teaches the route from written words to a voice, to a face that says them, to
captions, with one number to check at each step.

<img src="media/tut-talking-loop.webp" width="960" alt="A woman with short dark curly hair in a mustard sweater sits on a dusk rooftop and speaks to the camera; white captions in the lower third">

The film, 12 s with her voice: [talking-to-camera.mp4](https://github.com/enlightenanimation/render-box/releases/download/tutorial-footage-1/talking-to-camera.mp4).
The loop above shows every frame of it, without sound.

The woman and her voice are invented. An image model drew her from a written description, and a speech model made
her voice from a written description. She is nobody real. This is one of three tutorials made at the same time by
three agents on one box; [Several agents, one box](several-agents-one-box.md) tells how that went.

## What you need

- Render Box. It makes the voice, reads it back, moves the mouth and cuts the film.
- An outside video model for the one thing the box does not do: make a still picture move. We used MiniMax H3
  through its `mmx` command, at about 0.13 USD a second at 2K.
- Her picture, [waist up](media/tut-her-waist-up.webp), made with MiniMax image-01 from the description in
  [person.json](../examples/common/tutorials/person/person.json). We used its 1280x720 original.
- The files in [examples/common/tutorials/talking-to-camera/](../examples/common/tutorials/talking-to-camera/), and
  `ffprobe` on your own machine.

**How to send a call.** Each step is one call: an op, its version and its params, shown below. "Files" lists what the
call reads, by name. On your own engine, put those files in a world and send the call as `render.call.v2` with
`world: {id, version}` ([Get Render Box running](first-render.md) shows one). We made the film on the hosted
Superdirector Cloud Render Box, which takes the same op and params and names each file by its storage path. We have
not run these calls on a self-hosted engine.

## Steps

### 1. Write the line

Write about 30 words the way someone would say them. At about 3 words a second, 32 words take 10 to 11 seconds.

> Before I film anything, I block the scene in grey boxes. It shows me where the camera goes and where I sit. Then
> on the day, I just think about the light.

`script.json` holds the line with a direction and a voice described in words:

```json
{"lines": [{"text": "Before I film anything, ...",
  "direction": "calm and friendly, matter-of-fact, explaining her own working habit to a friend; ...",
  "design": "a woman in her early thirties, warm and clear, a slightly low natural pitch, relaxed and unhurried, plain everyday American English",
  "seed": 1105}]}
```

![Her picture](media/tut-talking-1.webp)

Check: 32 words, and one face in the picture, looking into the lens.

### 2. Perform the line in an invented voice

`audio.speak` (Qwen3-TTS 1.7B) builds a voice from the `design` sentence. `takes: 4` performs the line four times,
seeds 1105 to 1108.

```json
{"op": "audio.speak", "opVersion": 1,
 "params": {"script": "in/script.json", "takes": 4, "language": "English"}}
```

Files: `script.json` as `in/script.json`.

![Four takes](media/tut-talking-2.webp)

Check: `out/report.json` gives each take's `seconds` (10.40 to 10.64) and `ran_on: false`. A take that ran on never
stopped by itself; use another seed.

### 3. Read every word back

Nothing in `audio.speak` checks the words. `audio.transcribe` (whisper.cpp, small model) reads the four takes as four
items of one call.

```json
{"op": "audio.transcribe", "opVersion": 1, "params": {"language": "en"},
 "items": [{"audio": "in/take_01.wav"}, {"audio": "in/take_02.wav"},
           {"audio": "in/take_03.wav"}, {"audio": "in/take_04.wav"}]}
```

Files: step 2's `out/line_01_take_01.wav` to `out/line_01_take_04.wav` as `in/take_01.wav` to `in/take_04.wav`.

![Take 03 with its word times](media/tut-talking-3.webp)

Check: lower-case each `transcript.json` text, drop the punctuation and compare it with the line. All four came back
word for word (whisper writes "gray"). Take 03 pauses only at the full stops and after "day", so we kept it.

Word times can drift: "where I sit" lands half a second late, inside a silence, so the captions in step 6 end at
measured pauses.

### 4. Make her face say the take

Give the line 0.6 s of quiet in front and pad it to 12.0 s, so she looks at you for a beat first. `pad.json` is the
whole call:

```json
{"op": "ffmpeg.run", "opVersion": 2, "params": {"args": [
  "-i", "in/take03.wav", "-af", "adelay=600:all=1,apad=whole_dur=12",
  "-ar", "48000", "-ac", "1", "-c:a", "pcm_s24le", "out/line_padded.wav"]}}
```

Files: take 03 as `in/take03.wav`.

The video model then turns her picture into a shot that says the padded line: a locked camera, eyes on the lens, small
nods, blinks, and lips that move with the words. It gets the line as reference audio.

```
mmx video generate --model MiniMax-H3 --reference-image her-waist-up.jpg --reference-audio line_padded.wav \
  --duration 12 --ratio 16:9 --prompt "$(cat face_prompt_reference_audio.txt)" --async
```

![Her face saying the take](media/tut-talking-4.webp)

Check: 2560x1440, 24 fps, 12.25 s; her lips closed for the first half second, then moving with the words. Given a
reference picture, H3 draws her anew rather than starting from it, so compare the first frame with her picture: ours
changed only a few curls. The clip's own sound is the line with nothing added; step 6 does not use it.

### 5. Make her mouth keep time with the take

`video.lip_sync` (MuseTalk 1.5) redraws her mouth to the line:

```json
{"op": "video.lip_sync", "opVersion": 1, "params": {"video": "in/face.mp4", "audio": "in/line.wav"}}
```

Files: the step 4 clip as `in/face.mp4`, `out/line_padded.wav` as `in/line.wav`.

![Her mouth before and after](media/tut-talking-5.webp)

Check `out/report.json`: `frames_with_face` equals `frames` (288); `outside_matte_max_abs_diff` is 0, so only the
mouth changed; `mouth_follows_line.after.correlation`, how the mouth's opening follows the line's loudness, is 0.479
at lag 0 frames. H3's own mouth scored 0.364, at lag -1. The op calls 0.4 or more good. H3 opens her mouth wider; the
box's mouth opens less but keeps better time with the line.

### 6. Burn the captions and lay the voice

One `ffmpeg.run` call draws six caption lines in the lower third, lays the padded line as the whole soundtrack, and
encodes H.264 with AAC. `edit.json` is the whole call; its first caption and its sound look like this:

```json
{"op": "ffmpeg.run", "opVersion": 2, "params": {"args": [
  "-i", "in/ls.mp4", "-i", "in/line.wav", "-filter_complex",
  "[0:v]drawtext=text='Before I film anything,':fontsize=64:fontcolor=white:box=1:boxcolor=black@0.5:boxborderw=18:x=(w-text_w)/2:y=h*0.80:enable='between(t,0.64,2.00)',... five more ...,format=yuv420p[v];[1:a]aformat=sample_rates=48000:channel_layouts=stereo[a]",
  "-map", "[v]", "-map", "[a]", "-c:v", "libopenh264", "-b:v", "25M", "-c:a", "aac", "-b:a", "192k",
  "-t", "12", "-movflags", "+faststart", "out/film.mp4"]}}
```

Files: step 5's lip-synced clip as `in/ls.mp4`, `out/line_padded.wav` as `in/line.wav`.

![A captioned frame](media/tut-talking-6.webp)

Check: `ffprobe` says 12.0 s, 2560x1440, h264 and aac. Run `audio.transcribe` once more on `out/film.mp4`: all 32
words came back, in order.

## What it cost and how long it took

Render Box: 0 credits. Each call from start to finish: speak 327 s, transcribe 142 s, pad 42 s, lip sync 493 s for
two clips side by side (227 s of work; the other clip was a comparison), captions and voice 47 s, read-back
47 s.

MiniMax H3: three clips, about 9 minutes each, about 5.07 USD at its listed rate (1.82 + 1.69 + 1.56). The film uses
the third, 1.56 USD; the first two are the mouth-closed tries below.

Run one after another, the calls above take about 27 minutes, 9 of them in H3. Our first version took 67 minutes,
including a 25-minute restart of the render service.

## What did not work

- We first asked H3 for her face with the mouth closed (`face_prompt.txt`, from her picture alone) and let the box
  draw the whole mouth. The first such clip smiled wide in its second half, and lip sync on it scored 0.245. Asking
  for "a relaxed, neutral face: no smile, no grin" fixed the smile, but lip sync on that clip reached only 0.388: the
  mouth made the right shapes but opened less than a speaker's would. Giving H3 the line as reference audio (step 4)
  fixed it, because the mouth already moves before the box redraws it.
- In the 0.6 s of quiet before she speaks, the box leaves her lips slightly parted, where H3 had them closed.
- `ffmpeg.run` refused the `showwavespic` filter and the `ffv1` encoder (`OP_NOT_ALLOWED`), so the waveform pictures
  were drawn on our own machine and the film uses `libopenh264` (Constrained Baseline).
- A faint wind under the voice, made in the step 6 call, was refused too: `ffmpeg.run` has no noise source
  (`anoisesrc` is `OP_NOT_ALLOWED`). The film has her voice alone. [Performance](performance-footage.md) makes its
  wind bed with ffmpeg inside `sandbox.run`.
- Each seed of the same voice description gives a slightly different woman. Keep the chosen take as a file and reuse
  it.
