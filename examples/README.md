# Examples

Worked projects that run against any engine, each with a driver that checks its own results. Each example keeps its
inputs in a world, so you can render a version, change it, and move it to another engine.

Listed in build order: each one assumes you have read the ones above it.

The films' scene scripts (`world/film.py` and what it reads) run inside Blender, so they are GPL-3.0-or-later and live
in [render-box-blender](https://github.com/enlightenanimation/render-box-blender), not here. Fetch them once, from the
repository root, before the first build: `python3 render/blender_files.py examples` (it checks each file's SHA-256
against `render/blender_files.json` and puts it in its film's `world/`).

| Example | What it teaches | Ops it uses | Length | What the later versions change | Downloaded assets |
| --- | --- | --- | --- | --- | --- |
| [The Iris](the-iris/README.md) | One mechanism and one frame number: an iris posed from one function, a frame drawn first and shown later as a print, and a consequence measured at that frame (is the balloon in front of the lens?); a photoreal market of pinned public scans | `blender.render`, `sandbox.run`, `media.verify` | 26.7 s | `close_frame` goes from 442 to 462: the balloon has gone. Shots 13 to 16, the photo and the sound are made again; shots 1 to 12 are reused byte for byte | Yes: 213 MB of CC0 models, textures and recordings, fetched by address and refused unless their SHA-256 is the pinned one |
| [One Day of Tides](one-day-of-tides/README.md) | Real data decides: one day of NOAA water levels and the sun's real path move the water, the light and the three skies over a rowing boat left on a mud bank; a passing ship's wake, with its speed from the depth, is what floats it | `sandbox.run`, `blender.render`, `media.verify` | 26 s | `ships` goes from 1 to 0: no wake comes, the tide alone never floats the boat and it is still on the mud at dusk. The day is baked again; shots 7 to 11 and the sound are made again; shots 1 to 6 are reused byte for byte | Yes: 188 MB of CC0 models, textures, skies and recordings, fetched by address and refused unless their SHA-256 is the pinned one; the NOAA readings are in the folder, pinned by SHA-256 |
| [Weather in a Jar](weather-in-a-jar/README.md) | One angle decides where the rain falls: a storm as code (a noise volume with a light inside it, rain placed from its underside), a mouse that acts, and every consequence read from the way the crack faces | `blender.render`, `sandbox.run`, `media.verify` | 25 s | `crack_deg` goes from 200 to 80: the storm leaves through the window and the dish stays dry. Shots 11 to 14 and the sound are made again; shots 1 to 10 are reused byte for byte | Yes: 95 MB of CC0 models, textures and recordings, fetched by address and refused unless their SHA-256 is the pinned one |
| [The Last Train](the-last-train/README.md) | A stop worked out once: a train braking on a wet rail at what the rail's grip allows decides where its doors stop, when they open and close, and whether a rat that waits at the worn place on the platform edge gets aboard; a night station built in code round pinned public scans, with the rat acted by code | `sandbox.run`, `blender.render`, `media.verify` | 26 s | `grip` goes from 0.12 to 0.09: the train slides 10 m further and the doors close before the rat gets there. The run is baked again; shots 3 to 9 and the sound are made again; shots 1 and 2 are reused byte for byte | Yes: 113 MB of CC0 models, textures, the sky and recordings, fetched by address and refused unless their SHA-256 is the pinned one |
| [A Door Opens in the Courtyard](courtyard-portal/README.md) | One number that moves a whole set, and a consequence that is geometry (does the column keep the light off the cat?); a summer garden lit by its own sun behind a winter wall | `blender.render`, `sandbox.run`, `media.verify` | 26.7 s | `door_x` goes from 0.0 to 1.15: the door stands behind the column and the cat never moves. Every shot is made again | Yes: 194 MB of CC0 models, textures and recordings, fetched by address and refused unless their SHA-256 is the pinned one |
| [Hover Rally](hover-rally/README.md) | A game decides, the film draws: an integer-only race played from an input log moves two toy hovercraft, the cameras that follow them and the sound of their fans; one word changes all three | `sandbox.run`, `blender.render`, `media.verify` | 26 s | The blue craft's `back` is deleted from the log: it wins alone and the orange one stays stuck. The game, shots 9 to 15 and the sound are made again; shots 1 to 8 are reused byte for byte | Yes: 110 MB of CC0 models, textures and recordings, fetched by address and refused unless their SHA-256 is the pinned one |
| [Smoke and Silk](smoke-and-silk/README.md) | One clock for picture and sound: a moth's leap slows forty times and back on a speed ramp, its wings' sound slows and falls through the same curve, and the wind keeps its own clock; a photoreal set from pinned public scans, with the moth and the silk made by code | `blender.render`, `sandbox.run`, `media.verify` | 26.7 s | The ramp's `peak` goes from 40 to 12: the moth reaches the flame. Shots 9 to 14 and the sound are made again; shots 1 to 8 are reused byte for byte | Yes: 105 MB of CC0 models, textures and recordings, fetched by address and refused unless their SHA-256 is the pinned one |
| [The Chain Reaction](chain-reaction/README.md) | A rigid-body bake as the single source of picture and sound: one run gives every shot's poses and every knock, on a clock each shot runs at its own speed; photoreal acting by code in a kitchen of pinned public scans | `blender.render`, `sandbox.run`, `media.verify` | 26.8 s | `board_yaw_deg` goes from 0 to 12: the lime takes the second row and the run ends at the clock. The kit is reused; the bake and everything after it run again | Yes: 140 MB of CC0 models, textures and recordings, fetched by address and refused unless their SHA-256 is the pinned one |
| [Rain](rain/README.md) | One frame number decides the ending: water as code (a gutter height field, rings from every drop, a splash crown torn into ballistic drops), and every consequence read from the frame the boots land | `blender.render`, `sandbox.run`, `media.verify` | 25 s | `boots` goes from 400 to 410: the duck is through the drain. Shots 10 to 14 and the sound are made again; shots 1 to 9 are reused byte for byte | Yes: 26 MB of CC0 models and textures and of CC BY 3.0 and public-domain recordings, fetched by address and refused unless their SHA-256 is the pinned one |
| [A World from a Seed](seed-world/README.md) | A flight worked out once: one dandelion seed carried by a breeze, a warm updraft and one gust, falling at its measured speed, decides where it lands; seeds, clocks and florets on the golden angle, and a plant whose every part is a curve of the day | `sandbox.run`, `blender.render`, `media.verify` | 26 s | `gust` goes from 1 to 0: the seed sticks in the puddle, nothing grows and no seeds fly. The flight is baked again; shots 5 to 11 and the sound are made again; shots 1 to 4 are reused byte for byte | Yes: 132 MB of CC0 models, textures, the sky and recordings, fetched by address and refused unless their SHA-256 is the pinned one |
| [Storm Front](storm-front/README.md) | Stick and slip worked out once: the wind of a storm front, veering and rising with a gust behind it, turns an old weathercock against the rust that has held it for years, and decides the frame it breaks free; a field of grass that leans with the wind where it stands, a barn and a vane built in code round pinned public scans | `sandbox.run`, `blender.render`, `media.verify` | 26 s | `rust` goes from 3 to 5: the gust only makes the cock shudder, and it still points east when the last flash finds it. The wind is baked again; shots 5 to 9 and the sound are made again; shots 1 to 4 are reused byte for byte | Yes: 112 MB of CC0 models, textures, the skies and recordings, fetched by address and refused unless their SHA-256 is the pinned one |

[The Last Train, New York](the-last-train-nyc/README.md) is a longer companion to The Last Train: 84 s, three rats
and a night porter in an invented New York station, with 24 shots and three plot lines that cross. It has no driver
and no second version yet; its README lists the Render Box calls that made it.

[A Cinematic Short, as a Swarm](cinematic-short/README.md) is a template rather than a film: 10 s, two characters,
two lines, and a plan of eight stages for a coordinator to run as a world group. The stages are figures, directed
voice, faces, motion, lit previs, board and animatic, sound, and mix. `plan.py` checks the plan against the engine
and prices it in machine time. The motion and mix stages wait for their ops.

No example needs media from a release: each `build.py` fetches the files its world pins, by address, and refuses
any bytes other than the pinned ones.

Every file in an example is original or listed with its source and terms in its `CREDITS.md`. Rendered outputs are
not stored in the repository. Run the example's driver to make them.

## How the examples are built

Each example is a folder with a `README.md`, a `CREDITS.md`, a `world/` holding the files its world version 0 is
made of (with a `compile.py` that derives `compiled/` from the editable sources and checks it with `--check`), an
`expected.json` with the numbers its driver asserts, and a `build.py` that renders both versions, opens and checks
every output, exports the world and, given `--second-url`, imports it into a fresh engine. The drivers share the
engine client, the report, the scheduler, the PNG, WAV and PDF readers, the `.rwb.gz` gate and the second-engine
import in [`common/`](common/README.md), standard library only; each `build.py` is just its plan.

The Iris, A Door Opens in the Courtyard, Smoke and Silk, The Chain Reaction and Rain share one driver, [`common/scanfilm.py`](common/scanfilm.py), and have no `compile.py`:
their `world/` is what Blender and the mix read, their models and recordings are public files named by address, size and
SHA-256, and `--plan-only` checks the timeline, the edit and the pins without an engine.
