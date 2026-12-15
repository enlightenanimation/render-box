# Host a three.js engine inside a native SwiftUI Mac app

Method · `method:build-mac-app-with-threejs`

SwiftUI owns window, state and devices; a WKWebView shows a plain-ES-module three.js engine served by a custom URL scheme; one written contract (data document, JS API, bridge messages, provider protocol) is all the two sides share.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/mac-development/build-mac-app-with-threejs/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: native app web engine bridge, swiftui 3d, wkwebview three.js

## When to use

A native Mac app needs a live 3D view of its data.

## Decide

Write the contract first; let state flow one way (engine reports gestures, app decides and pushes); keep unknown fields round-tripping.

## Inputs

Engine ES modules, demo data JSON, Swift package with core library, app, probe tool and tests.

## Method

Write CONTRACT.md with dated versioned changes; bundle the engine behind a custom scheme; ship demo data as source of truth; engine waits for setHome then falls back to demo; app store decides on reported gestures; preserve unmodelled keys in an extra map.

## Expected artifact

A Mac app with a WKWebView 3D scene, a contract file and tests on both sides.

## Check

Node check scripts on the engine and Swift tests; a re-encode test proves unknown keys survive; the engine also runs in a plain browser.

## Failure clue

UI code reaching device providers; engine fields dropped by the Swift model; scene state edited from both sides.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/mac-development/build-mac-app-with-threejs/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-mac-app-with-threejs provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): method:build-mac-app-with-threejs summary names 'three'
