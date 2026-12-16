# Prompt skeletons for routes B and C

Fill each bracket from the shot card. Keep the card's lens, light and three depth layers in every prompt (the kit's
prompt lint requires them) and never use the words slide, card, title, label, caption, panel, layout, UI,
infographic, poster or grid. Quote no on-screen words unless the card lists them as a diegetic prop. Check the
vendor's live docs for exact field names before the first call; these skeletons fix the content, not the JSON.

## B1. MiniMax H3, reference mode, lip-synced dialogue (no first or last frame allowed)

```
<Picture 1> = [character A] identity and wardrobe only: [verbatim wardrobe phrase]. Stands frame [left].
<Picture 2> = [location plate] set and light only.
<Audio 1> = [character A]'s voice timbre and delivery only; the spoken words are exactly the line in the dialogue tag.
[Shot size, e.g. medium close-up], [lens, e.g. 50 mm], eye level, camera static.
Foreground [object], midground [character A], background [plate detail], lit by [one motivated light, colour].
0-[n] s: [character A] says <d>[English] [the line]</d>, mouth clearly visible, [one action from the card].
[n]-[end] s: [reaction or hold from the card].
One speaker at a time; nobody else's lips move. One continuous shot, no cuts, no on-screen text.
Do not copy the background, clothing or lighting of any reference except where named above.
```

Rules: put the line in the dialogue tag, never in quotation marks (the prompt lint reads quotes as on-screen
words); one speaker per 3 to 5 s block; the reference audio is the picked take, trimmed to the line (15 s in all);
the output's own audio is discarded and the take is laid back under it in the edit.

## B2. MiniMax H3, first-frame mode (frame 0 must match the anchor)

```
Starts exactly on the supplied first frame: [shot size], [character] at [position], [location].
[Lens, e.g. 35 mm], lit by [one motivated light, colour]; foreground [x], midground [y], background [z].
Keep the frame's design, colours and rendered look; no photoreal repaint.
Over [d] s: [one action]. Camera: [one move, small amplitude] / static.
Ends on [the end state]. Stable traits: [verbatim wardrobe phrase]. No cuts, no text.
```

## B3. MiniMax H3, clay previs as the camera reference

```
<Picture 1> = [character] identity and look. <Picture 2> = location plate.
<Video 1> = camera path and timing only. Ignore its grey clay surfaces, materials, geometry, lighting and figures.
[Lens, e.g. 35 mm], lit by [one motivated light, colour]; foreground [x], midground [y], background [z].
Render in the look of <Picture 1>. One subject, one action, [d] s. Follow the camera of <Video 1>; add no other move.
```

Do not describe the camera move in words when a reference video carries it.

## C1. Gemini Omni, first and last frame (3 to 10 s)

```
First image: the opening frame. Second image: the closing frame.
A single unbroken shot with no scene cuts, [d] seconds, [16:9 or 9:16].
[Shot size], [lens], [one light]; foreground [x], midground [y], background [z].
Between the frames: [the visible path of the action, in order, ending on the closing frame's exact pose].
Keep the stylised, painted look of both frames; do not make it photoreal.
Avoid: scene cuts, on-screen text or logos, extra people, extra fingers, morphing props, music.
```

Omni takes no audio and has no negative-prompt field, so the "Avoid" line carries the negatives. Its audio is
stripped at conform. Middle keyframes, when a tool allows them, sit at 0 to 1 timestamps (0.5; or 0.33 and 0.66).
