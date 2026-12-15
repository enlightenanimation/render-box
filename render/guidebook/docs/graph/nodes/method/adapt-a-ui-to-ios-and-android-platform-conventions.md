# Adapt a UI to iOS and Android platform conventions

Method · `method:adapt-a-ui-to-ios-and-android-platform-conventions`

Port or check a design across devices and native platforms: Human Interface Guidelines and Material 3 govern structure, navigation and interaction while brand expresses through platform theming; verify on simulators per device class.

- Source: https://github.com/pbakaus/impeccable/blob/5086aca52af224e1a9d90d1155ab919381c6077c/CLAUDE.md
- First published 2025-11-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/pbakaus/impeccable)
- Also called: human interface guidelines, material 3, native ui

## When to use

A design must work on phones, tablets or as native iOS/Android (SwiftUI, Compose, React Native, Flutter).

## Decide

Platform conventions win over web habits for navigation, insets, touch targets and motion; cross-platform apps owe each platform its idioms.

## Inputs

Design, target platforms and device classes, simulator or emulator.

## Method

Map web patterns to platform components; apply platform type scale, colour roles, shape and motion; check insets and touch targets; capture screenshots on each device class and compare.

## Expected artifact

Platform-appropriate UI and device screenshots.

## Check

Screenshots on every shipped device class; platform audit checklist passes.

## Failure clue

Material-everywhere UI shipped to iPhone; web hover affordances on touch.

## Provenance

pbakaus/impeccable .claude/skills/impeccable/reference/adapt.md, adapt.native.md, ios.md, android.md

## Links

- part of [impeccable](../repo/pbakaus--impeccable.md) (`repo:pbakaus/impeccable`): method:adapt-a-ui-to-ios-and-android-platform-conventions provenance names 'pbakaus impeccable'
