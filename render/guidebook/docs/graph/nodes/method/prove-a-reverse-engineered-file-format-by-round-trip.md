# Prove a reverse-engineered file format by round trip

Method · `method:prove-a-reverse-engineered-file-format-by-round-trip`

Decompile or dump a game's code and data, infer a binary format, write a reader and writer, and accept the format only when unpacking and repacking gives back the original bytes and the game still loads it.

- Source: https://github.com/rehan-remade/universal-modder/blob/a34eae75732d7fd5e7810abde188063e72829525/.agents/skills/reverse-engineering/SKILL.md
- First published 2026-09-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/rehan-remade/universal-modder)
- Also called: binary format, decompile game, ghidra, ilspy, reverse engineering, unpack
- 'ghidra' also names, in rank order: `tool:ghidra`

## When to use

A mod needs to read or change a game file or hook code whose format is undocumented.

## Decide

Pick the decompiler by code type (.NET, IL2CPP, Java, native); trust a format only after byte-identical round trip.

## Inputs

Game binaries and data files.

## Method

Decompile managed code or analyse native code; locate the loader for the file; write a parser; repack; compare hashes with the original; then load the repacked file in the game.

## Expected artifact

Parser/writer script and a round-trip report.

## Check

Repacked file is byte-identical; game loads it.

## Failure clue

Compression stubs that stop at the header; endianness or alignment padding lost.

## Provenance

rehan-remade/universal-modder .agents/skills/reverse-engineering/SKILL.md, references/ue3-packages/

## Links

- part of [universal-modder](../repo/rehan-remade--universal-modder.md) (`repo:rehan-remade/universal-modder`): method:prove-a-reverse-engineered-file-format-by-round-trip provenance names 'rehan remade universal modder'
- uses [Ghidra](../tool/ghidra.md) (`tool:ghidra`): method:prove-a-reverse-engineered-file-format-by-round-trip decision names 'decompiler'
