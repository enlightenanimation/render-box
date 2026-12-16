---
name: render-box-game-trailer-and-store-capsule
description: Cut a game trailer from gameplay captures and make the store art that goes with it - a gameplay, launch, feature or announcement trailer cut on the beats of its music, a short vertical clip of one great moment, and capsule and header stills in the store's sizes with a logo that reads small - leaving the gameplay itself untouched. Use it for "cut a 45-second trailer from these captures", "we need a Steam trailer and capsule art", "an announcement teaser for our game", "a 15-second vertical clip of the best moment", "make the store header image". Not for the game's own sprites or models, a cinematic with no gameplay, or a development diary with a presenter.
---

# Game trailer and store capsule

Use it to sell a game with its own footage. Send the game's assets to `render-box-2d-sprite-tileset-and-ui-kit` or `render-box-3d-game-ready-model-and-prop`, a cinematic with no gameplay to `render-box-short-film`, a development diary to `render-box-talking-presenter`, and a poster with no store sizes to `render-box-key-art-poster-and-cover-still`.

## What done looks like

- A trailer of 30 to 90 seconds (30 to 60 for a first announcement), 1920x1080 or higher, 60 fps where the capture is 60. A 15 to 30 second vertical cut.
- Capsule art as stills in the store's current sizes (a wide header, a small capsule, a tall capsule), from one layered composition, with the logo readable at the smallest size.
- Gameplay on screen within the first 2 seconds. The end card (title, platforms, a date or a wishlist line) holds 3 seconds.
- Cuts land on beats (`measure.cuts` against the planned list); no shot repeats; pixel or low-resolution games are scaled by whole numbers only; loudness is even with true peak under -1 dBTP.

## Define the look first

1. **The hook:** what is different about this game, in one line.
2. **The structure,** in five parts: ten seconds of the core action; a slower beat that explains the idea; more mechanics with shorter cuts; a peak that stops suddenly; the title card and one short extra beat.
3. **The style:** the game's own look (Pixel art; Low poly, voxel and PS1 retro; Stylized 3D) for everything, with Kinetic typography or Motion graphics for the cards. Gameplay is never restyled to look better than the game.
4. **The music:** a track with a clear build, supplied or written here.
5. **From the person:** captures without interface clutter where possible, the logo, key art layers, the font, the platform list, the date, and the store's current image sizes.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Pixel art, sub-look Console 8-bit: goal: A 30-second trailer with three title cards and one capsule image in Pixel art · look: palette: 16 colours; Camera and format: 320x180 enlarged 6x; Motion: 4 to 8 frames per action; Author at 320x180, clean with `image.pixel_clean` and the palette, enlarge by whole numbers only, move in whole pixels; First seconds: gameplay on screen within 3 s · fixed: what the person supplied (product, logo, footage, words, data) · checks: `measure.cuts` finds each planned cut within 2 frames of a beat; the logo stays legible when the capsule is reduced to 231x87; the frame uses at most the 16 palette colours; then seen: it reads at phone size and nothing looks unfinished · judge at: every planned cut, and seconds 1, 10 and 20 · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-game-trailer-and-store-capsule`; the style file, here `docs/styles/pixel-art.md`; `render-box-vision-measure` (for `measure.cuts`); `render-studio-shots` (for `ffmpeg.run`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with game trailer and store capsule"}`; `docs_list {q: "what number passes for game trailer and store capsule"}`; `docs_list {q: "what should I do first on game trailer and store capsule"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/plan.py` · `src/cuts.json` · `src/conform.json` · `assets/gameplay/` · `assets/logo.png`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `ffmpeg.run` with the conform arguments kept in `src/conform.json` as saved in the recipe; it writes the plain conform. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At every planned cut, and seconds 1, 10 and 20: `measure.cuts`: each planned cut within 2 frames of a beat; the logo legible at 231 by 87; 16 palette colours at most. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 grey shapes with final timing and framing, check: cut times approved · 2 one look frame in Pixel art, approved before motion, check: 16 colours at most; approved before motion · 3 a logo sting with sound (lookup), check: the logo lands on its hit within 1 frame · 4 captions and a release-date end card in three languages (lookup), check: the end card passes layout in all three languages · 5 parallax scrolling layers and sub-pixel animation (lookup), check: layers move in whole pixels at output size. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: a trailer shows real captured gameplay. Not for a generator, which would misrepresent the game: generated key art is a separate key-art project.

## Steps

1. **Log the footage.** `media.evidence` on each capture lists scene changes and stores frames; `video.frames` pulls a closer look. Write a list of moments with in and out times and a tag (action, mechanic, variety, surprise, calm).
2. **Music first.** Mark the track's beats and sections: a `sandbox.run` script with Beat This! (`dbn=False`) writes the beat times. When the music is written to a locked cut instead, `score.from_cuts` gives the tempo and `music.render` the track.
3. **Paper cut.** A cut list that maps moments to the five parts, every cut on a beat, cuts shortening as the build rises. One idea per card; cards under 1.5 seconds.
4. **Assemble** with `media.concat` and watch it. Replace any shot where the player's action is unclear in under a second.
5. **Cards.** Three to five cards of two to four words, the logo sting and the end card, each a `web.capture` layer in the game's font and palette (see `render-box-title-and-logo-sting`).
6. **Sound.** Keep the game's own effects under the music; put hits on the cards with `sound.design`; mix with `mix.build`.
7. **Capsule.** Design at the smallest size first. Compose the key art and logo as one layered still (`web.snapshot` or `blender.render`), export each store size with `image.convert`, and look at the smallest one beside real store tiles on an `image.sheet`.
8. **Vertical cut.** Reframe on the action, one moment, first cut before half a second.
9. **Verify.** `media.verify`, `measure.cuts` against the list on the plain cut, `sound.measure` for peak.

A worked source for the smallest version is in `examples/common/grid/game-trailer-and-store-capsule/` (written from reading, not run).

## Add complexity in this order

1. A beat-cut of gameplay with an end card.
2. The five-part structure.
3. Title cards.
4. Game effects kept and mixed.
5. A rendered or animated logo.
6. A short cinematic opening shot.
7. Capsule art.
8. Vertical and 15-second versions.

## Sub-kinds

- **Announcement teaser:** 15 to 30 seconds, mood and one glimpse of play, a date or "coming soon".
- **Gameplay trailer:** the default above.
- **Launch trailer:** press quotes and platform logos; a stronger end card.
- **Feature or update trailer:** one new thing, 20 to 40 seconds.
- **Store capsule and key art only:** stills in several sizes from one layered composition (steps 7 and 9).
- **Development clip:** a single satisfying moment for social feeds, looped.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Stylized 3D (`stylized-3d`) | core | A rendered hero shot opens or closes; the middle stays real gameplay. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | core | Keep the low frame size and nearest filtering through the edit; do not smooth on export. | no vertex-snap and affine-warp shader preset |
| Motion graphics (`motion-graphics`) | core | Logo, platform row and date card; the capsule still reuses the same layout. | nothing |
| Kinetic typography (`kinetic-typography`) | core | Three to five short cards of two to four words; never a card that only counts features. | nothing |
| Pixel art (`pixel-art`) | core | Scale capture by whole numbers only; title cards use the game's own font and palette. | nothing |
| Footage with VFX (`footage-with-vfx`) | core | Gameplay capture is the film: open on action in two seconds, add only titles and a wishlist card. | nothing |
| Photoreal 3D (`photoreal-3d`) | works | Works when it is the game's own look; cards and capsule follow it. | nothing |
| Toon and cel (`toon-and-cel`) | works | Works when it is the game's own look; cards and capsule follow it. | no packaged toon shader and outline preset |
| Anime (`anime`) | works | Works when it is the game's own look; cards and capsule follow it. | face shadow map and on-twos retime are not packaged |
| Isometric and miniature (`isometric-and-miniature`) | works | Works when it is the game's own look; cards and capsule follow it. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | works | Works when it is the game's own look; cards and capsule follow it. | brushstroke extension is not in the image |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | works | Works when it is the game's own look; cards and capsule follow it. | no watercolour pigment simulation |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Works when it is the game's own look; cards and capsule follow it. | no line-boil helper |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | works | Works when it is the game's own look; cards and capsule follow it. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | works | Works when it is the game's own look; cards and capsule follow it. | datamosh needs a bitstream edit that `ffmpeg.run` may not allow; not verified |
| Limited palette and noir (`limited-palette-and-noir`) | works | Works when it is the game's own look; cards and capsule follow it. | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | Works when it is the game's own look; cards and capsule follow it. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | rare | Only when the game itself looks like this. | no paper and clay texture kit |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | Only when the game itself looks like this. | hatching post-process is not in the image |
| Flat vector (`flat-vector`) | rare | Only when the game itself looks like this. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | Only when the game itself looks like this. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | rare | Only when the game itself looks like this. | no caustics or dispersion preset |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | rare | Only when the game itself looks like this. | no dither operation; the pass is hand-written each time |
| Shader and generative (`shader-and-generative`) | rare | Only when the game itself looks like this. | multi-buffer shaders are not supported |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | Only when the game itself looks like this. | no camera-path helper for splat scenes |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | works | 16-bit sub-look. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | core | Key art from the same scene. | nothing |

No fit: Plotter and geometric line art.

## Sound

Trailer music with three acts and stop-downs, heavy hits and risers, in-game sounds, optional voice; -14 online, hits at full scale under -1 dBTP.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| First gameplay | the cut list | within 2 seconds |
| Cuts on beats | `measure.cuts` | within one frame of the list |
| End card | the cut list | held 3 seconds |
| Pixel scaling | scale factors in the edit | whole numbers, nearest neighbour, end to end |
| Small logo | a look at the smallest capsule (231x87 on Steam when read) | name readable |
| Peak | `sound.measure` | under -1 dBTP |

Store image sizes change: read the store's current rules before export. `image.convert` resizes smoothly, so scale pixel art by whole numbers in a `sandbox.run` script or with an `ffmpeg.run` nearest-neighbour scale before it.

## Not available yet

- A beat operation and a section analysis of a supplied track (scripts in `sandbox.run` today).
- A readability score for a small logo: it is judged by eye on a sheet.
- Ready-made card transitions and matching a mix to a reference trailer.
