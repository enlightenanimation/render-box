# color.film_lut

Render Box operation · `op:color.film_lut`

Bakes a named film stock's look into a .cube LUT that video.grade applies (lut), with spectral_film_lut (Jan Lohse, MIT): the negative's spectral sensitivities and dye densities, and a print stock's when one is named, modelled from the...

- Source: ops.py (OPS['color.film_lut'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: color.film_lut, film emulation, film stock lut, kodak vision3, negative to print, portra, print film, 胶片模拟LUT
- 'film emulation' also names, in rank order: `style:analog-film-and-archive`, `style:analog-film-and-archive/35mm-cinema-emulation`

## Guidance

Bakes a named film stock's look into a .cube LUT that video.grade applies (lut), with spectral_film_lut (Jan Lohse, MIT): the negative's spectral sensitivities and dye densities, and a print stock's when one is named, modelled from the stocks' published datasheets. stocks is [negative] or [negative, print] by name, for example ["Kodak Vision3 250D 5207", "Kodak Vision Premier 2393"], ["Kodak Portra 400"], ["Fuji Eterna 500", "Fuji Eterna-CP 3523XD"]; a name it does not know is refused with the full list. input is the footage's encoding (default ITU-R BT.709; ARRI Wide Gamut 3 or 4 and S-Gamut3.Cine decode LogC3, LogC4 and S-Log3); the LUT outputs Rec. 709 at gamma 2.4. exposure (stops) and kelvin (white balance at exposure) shift the negative before the print. size 33 by default. out/film.json gives the grey ramp's luma, its largest fall (the call fails if the ramp does not rise from black to white) and the mean distance from the identity, so two stocks are compared by number. Best for a named photochemical stock or a negative-to-print chain on footage or renders. Not for grain, halation or gate weave: use image.film_look or measure.grain; not for a look matched to a reference frame: use video.grade with your own LUT. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for a named film stock's look baked into a LUT. Not for matching one shot to another: use video.grade_match.

## Choice

- Best for: a named film stock's look baked into a LUT
- Not for: matching one shot to another
- Instead: `video.grade_match`
- Costs: cpu on cpu, start 45.0 s, 60 s per call (estimate)
- Limits: wall 900 s
- Evidence (best_for, row): ops.py OPS['color.film_lut'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['color.film_lut'] params and guidance
- Evidence (instead, row): ops.py OPS['video.grade_match'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row color.film_lut: writes out/film.json
- uses [spectral_film_lut](../tool/spectral-film-lut.md) (`tool:spectral-film-lut`): ops.py row color.film_lut: its guidance names spectral_film_lut

## Linked from

- [render-box-short-film](../skill/render-box-short-film.md) (`skill:render-box-short-film`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [Analog film and archive](../style/analog-film-and-archive.md) (`style:analog-film-and-archive`) uses this
- [spectral_film_lut](../tool/spectral-film-lut.md) (`tool:spectral-film-lut`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Spectral Film LUT README](https://github.com/JanLohse/spectral_film_lut) · Reviewed 2026-12-14 · color.film_lut: datasheet-based negative and print simulation; limits of the data; MIT
  **Limit** · Accuracy is limited by the published data, poorest for long discontinued stocks; interlayer effects are simplified.
- [Print mode affected by negative stock selection](https://github.com/JanLohse/spectral_film_lut/issues/9) · Reviewed 2026-12-14 · color.film_lut: the author explains printer lights are balanced to the negative, by design
  **Limit** · Accuracy is limited by the published data, poorest for long discontinued stocks; interlayer effects are simplified.
- [Add option to extract neutral print LUT](https://github.com/JanLohse/spectral_film_lut/issues/35) · Reviewed 2026-12-14 · color.film_lut: users want a print LUT without baked compensation
  **Limit** · Accuracy is limited by the published data, poorest for long discontinued stocks; interlayer effects are simplified.
