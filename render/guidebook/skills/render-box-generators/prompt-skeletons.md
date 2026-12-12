# Prompt skeletons

Fill every `{...}`; delete nothing else. Each skeleton states lens, light kit, three depth layers, one action, one
camera move, duration and sound, and passes the not-slide prompt lint (none of its banned whole words, no quoted
strings unless the text is a listed diegetic prop). The H3 field names are the ones MiniMax's H3 prompt guide uses;
check them against the live guide before the first call.

## H3, first and last frame (route C)

```
integrated_multimodal_description:
Single continuous shot, {duration} s. Starts exactly on the supplied first frame: {shot size} on a {lens} mm lens,
{subject and position}, {wardrobe phrase, verbatim}. Foreground: {fg}. Midground: {mg}. Background: {bg}.
Light: {key source, direction, colour temperature}, {fill}, {practicals}. Keep the rendered look of the frames:
{look in plain terms: palette, line, surface}; no photoreal repaint.
0-{t1} s: {the one action, part 1}. {t1}-{duration} s: {part 2}, ending exactly on the supplied last frame.
Camera: {the one move, speed, amplitude}. No cuts. No written words or lettering anywhere, no overlays, no borders.
overall_soundscape: {room tone}, {physical sounds tied to the action}.
non_diegetic_music: none.
```

## H3, reference mode (route B)

```
subject_definitions: <Picture 1> {character} identity, face, wardrobe. <Picture 2> {location plate}.
<Video 1> camera path and timing only. {<Audio 1> voice timbre and delivery only, for a lip-synced take.}
summary: {duration} s, one shot of <Picture 1> in <Picture 2>, camera taken from <Video 1>.
retention_analysis: keep <Picture 1>'s face, proportions and {wardrobe phrase}; keep <Picture 2>'s arrangement and light.
From <Video 1> keep only the camera path and timing; ignore its grey clay colour, materials, geometry, lighting and
figures, and do not copy them.
detailed_description: {shot size} on a {lens} mm lens. Foreground {fg}, midground {mg}, background {bg}. Light:
{key}, {fill}, {practicals}. 0-{t1} s: {action}. {Dialogue blocks of 3-5 s, one speaker each:
<d>[English] {line}</d>, mouth visible, the other character's lips closed.} No cuts. No written words or lettering
anywhere, no overlays, no borders.
overall_soundscape: {room tone, physical sounds}.
non_diegetic_music: none.
```

## Omni, first and last frame (route C)

```
Single unbroken shot, no scene cuts, {duration} seconds. The first image is the opening frame and the second image
is the closing frame; move continuously from one to the other. {Shot size} on a {lens} mm lens. Foreground {fg},
midground {mg}, background {bg}. Light: {key}, {fill}, {practicals}. Look: {plain-terms look}; keep it, do not turn
it photoreal. Action: {the one action}. Camera: {the one move}. Sound: {room tone and physical sounds only}, no music,
no speech. Avoid: written words or lettering anywhere, overlays, borders, extra people, a change of wardrobe.
```

## Image, anchor frame from a previs still

```
Repaint the first image (a clay previs frame) as a finished frame in the look of the reference images. Keep its
exact camera, framing, horizon and the position and pose of every figure. {Character} as in the character
references, {wardrobe phrase}. {Lens} mm lens. Foreground {fg}, midground {mg}, background {bg}. Light: {key},
{fill}, {practicals}, matching {colour target from colour_script.json}. One frame. No written words or lettering
anywhere, no overlays, no borders.
```

## Speech line (Gemini speech; for MiniMax use one emotion, speed and `<#x#>` pauses instead)

```
text: {the verbatim line, stress word in CAPITALS, <short pause> where the direction pauses}
style: {direction.style}; {direction.subtext} (the subtext is never spoken)
voice: {frozen voice id}
```
