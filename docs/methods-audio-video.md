# Verified Methods: Audio, Video & Captions

Six meaning-checked, permissively licensed methods for audio timing, captions, temporal effects, and sample storage.

Every method below was read in full, checked for meaning and test/verify consistency, and linked to a pinned permissive upstream source.

## Align each caption line within a common two-line region

A caption block can have aligned overall placement while its shorter and longer lines use a separate relative alignment rule.

### Choose

Carry region alignment and each line's alignment within the multi-line block. Measure line starts before changing the region.

### Test

Place unequal two-line text in a right-bound region and compare two inner row-alignment settings at fixed region position.

### Verify

The region's outer placement stays fixed. Short and long line origins move as the declared row rule predicts.

[Pinned upstream reference](https://github.com/sandflow/imscJS/blob/dc5fc77c8616f1d63c29e3bab68ef23f1020f274/src/main/js/styles.js#L1178) · [Upstream terms](https://github.com/sandflow/imscJS/blob/dc5fc77c8616f1d63c29e3bab68ef23f1020f274/LICENSE#L1) (BSD-2-Clause source header and repository notice).

## Change a live audio control with a continuous ramp

Change an audio control during a sustained sound without introducing an audible jump.

### Choose

Use a short editable automation ramp when a continuous audio parameter changes during a sustained note. If a new cue interrupts a ramp, begin from the parameter value evaluated at that cue.

### Test

Use a steady low-volume waveform and schedule a gain change from `0.2` to `0.8` across a short interval. Arrange the first event away from a zero crossing. Compare the smooth path with a hard step and interrupt it partway with a return to `0.2`.

### Verify

Read the envelope on both sides of each event and inspect the decoded waveform for a discontinuity at the control change. Confirm the authored onset, final gain and absence of a sustained level change outside the chosen ramp. Keep the parameters and untouched tone.

[Tonejs/Tone.js at pinned source](https://github.com/Tonejs/Tone.js/blob/b48d2990b92e8c1068ea912a43dd5fd3ac6f64c3/Tone/core/context/Param.ts) · [Terms](https://github.com/Tonejs/Tone.js/blob/b48d2990b92e8c1068ea912a43dd5fd3ac6f64c3/LICENSE.md) (MIT).

## Compare per-event subtitle margins with inherited style spacing

Two events can share a style while one uses its own margin values.

### Choose

Record effective margins and their source for the render. Use a control line without the override to verify inheritance.

### Test

Use the same text in two consecutive cues and change only the second cue's intended left margin.

### Verify

The first keeps its default placement, the second shifts according to its explicit margin and both preserve glyph geometry.

[Pinned upstream reference](https://github.com/TypesettingTools/Aegisub/blob/53c4dc95416f025fe83495e443191f12ab8c4e85/src/ass_dialogue.h#L133) · [Upstream terms](https://github.com/TypesettingTools/Aegisub/blob/53c4dc95416f025fe83495e443191f12ab8c4e85/LICENCE#L4) (BSD-3-Clause for the referenced source header).

## Declare the input frame window for a temporal effect

An effect that depends on neighboring media times must declare them even if a sequential preview already cached them.

### Choose

Compute the required interval from the target frame and effect parameters. Keep the render independent of which target was requested previously.

### Test

For a five-tap centered trail, render targets 50 and 5 in reverse order and repeat with cold caches.

### Verify

Each result requests its own five exact input times. Matching readback across order and cache states demonstrates the correct dependency.

[Pinned upstream reference](https://github.com/AcademySoftwareFoundation/openfx/blob/4249fe1b590a7e65caf4b1e4693b6b53220703f5/include/ofxImageEffect.h#L253) · [Upstream terms](https://github.com/AcademySoftwareFoundation/openfx/blob/4249fe1b590a7e65caf4b1e4693b6b53220703f5/LICENSE.md) (BSD-3-Clause).

## Bind sample table index travel to native sample count and duration

Use decoded sample positions to verify timing decisions.

### Choose

Keep the source sample count and sample rate alongside the table mapping. Derive output-time traversal from physical duration, including the declared treatment of the last index.

### Test

Load two versions of a tone sampled at 44.1 and 48 kHz. Request the same real duration and decode both outputs for cue position and pitch.

### Verify

The cue time and frequency agree within the output tolerance. A time shift caused by the source rate points to the index-to-time conversion.

[Primary source](https://github.com/pure-data/pure-data/blob/bfa6db08d00a3eb73fb0ae37264391dc3dcad19c/doc/5.reference/tabread4~-help.pd#L211) · [Terms](https://github.com/pure-data/pure-data/blob/bfa6db08d00a3eb73fb0ae37264391dc3dcad19c/LICENSE.txt) (BSD-3-Clause).

## Compare EXR sample order independently of scanline storage order

Scanline write order can favor an access pattern without changing image coordinates or vertical orientation.

### Choose

Index by stored scanline y and the data window. Keep file traversal direction separate from any visual flip applied later.

### Test

Write a colored horizon above its reflection in increasing-y and decreasing-y variants. Decode both into the same coordinate frame.

### Verify

The same y coordinates hold the horizon and its reflection. A sequential-row decoder exposes a reversed result on one variant.

[Pinned upstream reference](https://github.com/AcademySoftwareFoundation/OpenEXR/blob/56ad82230525d0e47ba4e89ac1ec9864359c620f/website/TechnicalIntroduction.rst#L387) · [Upstream terms](https://github.com/AcademySoftwareFoundation/OpenEXR/blob/56ad82230525d0e47ba4e89ac1ec9864359c620f/LICENSE.md) (BSD-3-Clause).
