# The films

Eleven films, each made by code. Ten are each changed by one edit; the newest, The Last Train, New York, has no
second version yet.

<img src="media/reel.webp" width="640" alt="Short cuts: yellow boots land by a rubber duck, a lime knocks over a run of dominoes, a red balloon looks into a lens, a moth reaches for a candle flame, a door opens on summer">

None has a camera, footage or anything generated in it. The models, textures and skies are Poly Haven scans and the
notes are VSCO 2 Community Edition, both CC0, unless a film says otherwise. Each one's README shows every shot and
call. Each film's scene scripts run inside Blender, so they are GPL-3.0-or-later and live in their own repository,
[render-box-blender](https://github.com/enlightenanimation/render-box-blender); the first command fetches them at the
commit this repository pins, checks each one's SHA-256 and puts it in its film's `world/`. Then build any film from the
repository root against a [running engine](first-render.md):

```bash
python3 render/blender_files.py examples
python3 examples/<film>/build.py --tenants-file <data>/tenants.json --out out
```

`<data>` is the engine's data folder. A plain run draws small frames of every shot; the README says how to make the
full-size film.

The films below were rendered on the hosted Superdirector Cloud Render Box, a separate service with its own tools,
limits and price. Where a film gives dollars, that is what its machines cost us, not a price to you.

## Storm Front

<a href="../examples/storm-front/README.md"><img src="media/storm-front.webp" width="640" alt="Close on the copper weathercock: the rust gives and it swings round into the storm, then the barn under the dark sky"></a>

26 s, 9 shots at 1920×1080. An old copper weathercock on a barn has been rusted fast to east for years; the gust
behind a storm front beats the rust, and it swings round into the storm.

**How.** One bake works out the wind, the torque on the vane, the frame the rust gives and each thunderclap; the
picture and the mix both read it. One `blender.render` call of 53 pieces on the hosted Render Box's Google machines,
about 0.9 dollars of machine time.

**Change one thing.** `rust` goes from 3 to 5 N m: the gust leans with 4.5 N m and the rust holds, so the cock stays
pointing east while everything else points into the storm. The wind, five shots and the sound are made again.

[Watch](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/storm-front-720.mp4) ([1080p](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/storm-front.mp4)) · [How it is made](../examples/storm-front/README.md)

## The Last Train, New York

<a href="../examples/the-last-train-nyc/README.md"><img src="media/loop-the-last-train-nyc.webp" width="640" alt="From inside the train, a young rat leaps through the open doors and runs past the porter's rubber boots"></a>

84 s, 24 shots at 1920×1080. At 1:09 in the morning, in an invented New York
station, three rats and a night porter each want something before the last train goes, and their plots cross.

**How.** A station built in code round a few scans, and one train schedule that every plot line reads. A kit call,
then the frames, as `blender.render` calls on the hosted Render Box; its README lists each call.

**Change one thing.** Not yet: it has no driver (`build.py`) and no second version.

[Watch](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/the-last-train-nyc-720.mp4) ([1080p](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/the-last-train-nyc.mp4)) · [How it is made](../examples/the-last-train-nyc/README.md)

## A World from a Seed

<a href="../examples/seed-world/README.md"><img src="media/seed-world.webp" width="640" alt="A dandelion flower closes and opens again as a white clock, and in the evening its seeds lift away"></a>

26 s, 11 shots at 1920×1080. A dandelion seed sinks towards a puddle; a gust lifts it over the water into a joint of
soil, and over thirty-six days it grows into a plant whose own seeds lift away.

**How.** One bake works out the flight: breeze, the updraft off a sunny wall and the gust. The plant grows under the
sun of a June day at 48 degrees north. One `blender.render` call of 52 pieces, about one dollar of machine time.

**Change one thing.** `gust` goes from 1 to 0: the seed sticks in the puddle and nothing grows. The flight, seven shots
and the sound are made again.

[Watch](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/seed-world-720.mp4) · [How it is made](../examples/seed-world/README.md)

## One Day of Tides

<a href="../examples/one-day-of-tides/README.md"><img src="media/one-day-of-tides.webp" width="640" alt="A small blue rowing boat on a mud bank is lifted as a ship's wake runs in under it"></a>

26 s, 11 shots at 1920×1080. A rowing boat left on a San Francisco mud bank at dawn; the day's real tide stops ten
centimetres short of floating it, until a passing ship's wake does.

**How.** NOAA's six-minute water levels for 24 November 2026 at station 9414290 set the water on every frame, under
that minute's sun. Two `blender.render` calls of 55 pieces, about 1.2 dollars of machine time.

**Change one thing.** `ships` goes from 1 to 0: no wake comes and at dusk the boat is still on the mud. The day, five
shots and the sound are made again.

[Watch](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/one-day-of-tides-720.mp4) · [How it is made](../examples/one-day-of-tides/README.md)

## Smoke and Silk

<a href="../examples/smoke-and-silk/README.md"><img src="media/smoke-and-silk.webp" width="640" alt="A white moth leaps at a candle flame and the silk curtain reaches it first"></a>

26.7 s. A moth wants the candle. Time slows forty times as it leaps for the flame, and the silk gets there first.

**Change one thing.** The slow-down peaks at 12x instead of 40x, and the moth reaches the flame. Only the 320 frames
after the clock slows are drawn again.

[Watch](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/smoke-and-silk-720.mp4) ([1080p](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/smoke-and-silk.mp4)) · [How it is made](../examples/smoke-and-silk/README.md)

## The Iris

<a href="../examples/the-iris/README.md"><img src="media/the-iris.webp" width="640" alt="A red balloon looks into the lens of an old camera, and the iris closes"></a>

26.7 s. An old camera on a flea-market stall wants somebody to look at it. A lost balloon comes to the disc of light it
throws across the street, looks into the lens, and the iris closes.

**Change one thing.** The iris closes 20 frames later: the balloon has gone and the photo is an empty street. Four
shots, the photo and the sound are made again.

[Watch](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/the-iris-720.mp4) ([1080p](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/the-iris.mp4)) · [How it is made](../examples/the-iris/README.md)

## Hover Rally

<a href="../examples/hover-rally/README.md"><img src="media/hover-rally.webp" width="640" alt="A blue toy hovercraft knocks into an orange one stalled on a sand dune, and the two climb it together"></a>

26 s, 15 shots at 1920×1080. Two toy hovercraft race up a dune at sundown; the old one stalls, and the new one, about to
win alone, turns back and knocks it going again.

**How.** A small game plays the race once from an input log, and every shot and fan sound comes from where the game
put the craft. One `blender.render` call of 57 pieces on 16-core CPU machines.

**Change one thing.** Delete the blue craft's `back` from the log: it wins alone and the orange one stays stuck. The
game, seven shots and the sound are made again.

[Watch](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/hover-rally-720.mp4) ([1080p](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/hover-rally.mp4)) · [How it is made](../examples/hover-rally/README.md)

## The Chain Reaction

<a href="../examples/chain-reaction/README.md"><img src="media/chain-reaction.webp" width="640" alt="Dominoes run across a kitchen table at night"></a>

26.8 s. A mouse wants the cheese on a set trap and sends a lime into a run of dominoes to spring it. One physics run
gives every pose and every knock.

**Change one thing.** The ramp turns by 12 degrees, and the run ends at the alarm clock instead of the trap.

[Watch](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/chain-reaction-720.mp4) ([1080p](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/chain-reaction.mp4)) · [How it is made](../examples/chain-reaction/README.md)

## A Door Opens in the Courtyard

<a href="../examples/courtyard-portal/README.md"><img src="media/courtyard-portal.webp" width="640" alt="A stone cat on a snowy step, and summer light through an open door"></a>

26.7 s. A stone cat on a snowy step wants the warm light. A door in the wall opens on summer, closes, and is stopped by a
bowl of milk; when it opens again the cat sits in the sun.

**Change one thing.** The door moves 1.15 m along the wall, behind the column: the light never reaches the cat. Every
shot is drawn again.

[Watch](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/courtyard-portal-720.mp4) ([1080p](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/courtyard-portal.mp4)) · [How it is made](../examples/courtyard-portal/README.md)

## Weather in a Jar

<a href="../examples/weather-in-a-jar/README.md"><img src="media/weather-in-a-jar.webp" width="640" alt="A mouse walks to its dish in the rain, and a small grey storm out of a jam jar rains into the dish as it drinks"></a>

25 s, 14 shots at 1920×1080. A mouse on a hot windowsill wants a drink, and the only water in the house is a small storm
shut in a jam jar. It breaks the glass, and where the crack faces decides where the rain falls.

**How.** One Blender script makes every shot from the frame number, every pose of the mouse included. Three
`blender.render` calls on 16-core CPU machines.

**Change one thing.** The crack faces the window instead of the dish: the storm leaves and the dish stays dry. Four
shots and the sound are made again.

[Watch](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/weather-in-a-jar-720.mp4) ([1080p](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/weather-in-a-jar.mp4)) · [How it is made](../examples/weather-in-a-jar/README.md)

## Rain

<a href="../examples/rain/README.md"><img src="media/rain-boots.webp" width="640" alt="Two yellow boots land in a flooded gutter and the water explodes around them"></a>

25 s, 14 shots at 1920×1080. A toy duck waits in a dry gutter for rain. The rain carries it to the drain, and a pair of
yellow boots gets there first.

**How.** One Blender script makes every shot from the frame number, with shot lengths measured from one widely shared
30 s film. Seven `blender.render` calls drew 600 frames in 34 minutes on the hosted Render Box. Rain, thunder and
splashes are from the OLPC Sound Library by Berklee College of Music, CC BY 3.0,
https://wiki.laptop.org/go/Sound_samples; the piano is Splendid Grand Piano, public domain.

**Change one thing.** The boots land ten frames later, and the duck is already down the drain. Five shots and the sound
are made again.

[Watch](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/rain-720.mp4) ([1080p](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/rain.mp4)) · [How it is made](../examples/rain/README.md)

## Diverse style showcase (v0.2.2)

Four non-photoreal animations built by querying the live Knowledge Index — zero video-generation models, zero Blender scripts, 100% Apache-2.0.

| Piece | Style guide | Knowledge Index query | Operations chain | Links |
| :-- | :-- | :-- | :-- | :-- |
| **Sudden Squall at Shinagawa** | [Ukiyo-e & Japanese woodblock](styles/ukiyo-e-and-japanese-woodblock.md) | `ukiyo-e woodblock great wave rain` | `sandbox.run` + `web.capture` + `measure.grade` + `media.verify` | [Watch](https://github.com/enlightenanimation/render-box/releases/download/showcase-v0.2.2/ukiyo-e-squall-720.mp4) · [Source](https://github.com/enlightenanimation/render-box/releases/download/showcase-v0.2.2/ukiyo-e-squall-src.tar.gz) |
| **Refraction Study No. 4** | [Shader & generative](styles/shader-and-generative.md) | `raymarched signed distance field glass shader loop` | `glsl.render` + `measure.visual` (SSIM `0.99996` seamless loop) + `ffmpeg.run` + `media.verify` | [Watch](https://github.com/enlightenanimation/render-box/releases/download/showcase-v0.2.2/chromatic-caustics-720.mp4) · [Source](https://github.com/enlightenanimation/render-box/releases/download/showcase-v0.2.2/chromatic-caustics-src.tar.gz) |
| **Harbor Crossing, 23:40** | [Pixel art](styles/pixel-art.md) | `pixel art scenery loop palette lock 16-bit` | `sandbox.run` + `image.palette_lock` (24 hue-shifted colors, 0 off-palette px) + `media.verify` | [Watch](https://github.com/enlightenanimation/render-box/releases/download/showcase-v0.2.2/pixel-harbor-night-720.mp4) · [Source](https://github.com/enlightenanimation/render-box/releases/download/showcase-v0.2.2/pixel-harbor-night-src.tar.gz) |
| **How a World Merges** | [Kinetic typography](styles/kinetic-typography.md) | `swiss international grid kinetic typography mask reveal` | `web.capture` + `measure.layout` (100% OCR, 0 overlaps) + `sandbox.run` + `media.verify` | [Watch](https://github.com/enlightenanimation/render-box/releases/download/showcase-v0.2.2/swiss-world-merge-720.mp4) · [Source](https://github.com/enlightenanimation/render-box/releases/download/showcase-v0.2.2/swiss-world-merge-src.tar.gz) |
