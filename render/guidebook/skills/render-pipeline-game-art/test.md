# Game-art stage 6: in-engine test

The kind owns this stage; the playable build itself comes from `render-box-playable-game-prototype`.

**For.** Proof that the art works where it will live. **Takes.** Packed atlases, tile map, fonts, the spec.

**Makes.** A test map that hits every neighbour case of the tiling scheme, the character walking across it, the UI on
top; frames from a headless play; notes per asset.

**Operations.** `sprite.tilemap` to write the test map; `interactive.play` to play the small build headless and keep
its frames; `measure.visual` on those frames against the sheet render of the same map.

**Check that ends it.** No seam or bleed on the test map; filtering off (crisp pixels at integer zoom); every sprite
and UI state reads at game zoom; the art director's yes.

**World holds.** The test map and the build source; frames stay outside the world.

**Usual failures.** Texture filtering left on at import, drawing lines between tiles. A grid snap step different from
the tile size, chopping tiles. A test map that never places the rare corner cases.

**Hosted.** Code first.

**Ask the index.** How do I play a Godot build headless and keep frames? Why do lines appear between my tiles?
