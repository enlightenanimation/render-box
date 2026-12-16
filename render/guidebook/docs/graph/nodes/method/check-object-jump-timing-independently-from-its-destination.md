# Check object jump timing independently from its destination

Method · `method:check-object-jump-timing-independently-from-its-destination`

Two audio object paths can have the same authored positions but different movement between blocks.

- Source: docs/methods-animation-motion.md#check-object-jump-timing-independently-from-its-destination
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-animation-motion.md#check-object-jump-timing-independently-from-its-destination)

## Decide

Carry jump policy and interpolation duration with each change in position. Verify gain trajectories around the boundary using identical source audio.

## Expected artifact

Both finish at the right location. Only the interpolation candidate shows the expected intermediate gains within its authored interval.

## Check

Move an object from left to right with an instant jump and with a short interpolation. Decode gains just before, at and after the boundary.

## Provenance

[Pinned upstream reference](https://github.com/ebu/libadm/blob/aed1ac5aea2844da374712a2b51339a09485df6f/include/adm/elements/audio_block_format_objects.hpp#L115) · [Upstream terms](https://github.com/ebu/libadm/blob/aed1ac5aea2844da374712a2b51339a09485df6f/LICENSE) (Apache-2.0).
