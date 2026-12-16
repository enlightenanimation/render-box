# Automap tile layers with rule maps

Method · `method:automap-tile-layers-with-rule-maps`

Write small rule maps whose input layers describe a tile pattern and whose output layers say what to place, so walls, shores and decorations are drawn automatically from a rough layout.

- Source: https://github.com/mapeditor/tiled/blob/e165dd459355c40c0448ce7e0bcc0160ea4b4383/docs/manual/automapping.md
- First published 2011-02-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/mapeditor/tiled)
- Also called: Tiled automapping, input_ output_ layers, procedural tile placement, rules.txt

## When to use

A tile map needs consistent borders or decorations derived from a coarse terrain or collision layer.

## Decide

Use automapping rules for local pattern-to-tile rewrites; use Wang/terrain sets when picking tiles by corner or edge colours is enough.

## Inputs

Source map, a rules list of rule maps, tilesets.

## Method

Make one rule map per pattern: input layers name the layer to match, output layers hold the tiles to write, optional region layers bound the rule; list rule files in order; run automapping and inspect the result.

## Expected artifact

The map with generated output layers filled.

## Check

Golden map/rules/expected-result triplets compare equal after a run.

## Failure clue

Rule order or overlapping regions make later rules overwrite earlier ones; unmatched empty cells treated as wildcard by mistake.

## Provenance

mapeditor/tiled docs/manual/automapping.md, examples/sewer_automap, tests/automapping

## Links

- part of [tiled](../repo/mapeditor--tiled.md) (`repo:mapeditor/tiled`): method:automap-tile-layers-with-rule-maps provenance names 'mapeditor tiled'
- uses [Tiled TMX](../format/tmx.md) (`format:tmx`): read in mapeditor/tiled at e165dd459355: docs/manual/automapping.md names 'tmx'

## Linked from

- [Tiled automapping golden maps](../verifier/tiled-automapping-golden-maps.md) (`verifier:tiled-automapping-golden-maps`) verifies this
