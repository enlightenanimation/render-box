# Render HTML headless to PNG with Blitz and gate on WPT

Method · `method:render-html-headless-to-png-with-blitz-and-gate-on-wpt`

Use the Rust Blitz engine (Stylo, Taffy, Parley, Vello) to render a file or URL straight to an image on a GPU-less machine, and judge correctness by deterministic Web Platform Test results instead of new unit tests.

- Source: https://github.com/DioxusLabs/blitz/blob/32ce1ae930e87a045c46328914cf6c6ec2404196/AGENTS.md
- First published 2022-02-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/DioxusLabs/blitz)
- Also called: blitz screenshot, html to png without browser, native html renderer

## When to use

Need HTML/CSS rendered to pixels on a headless box without shipping Chromium.

## Decide

Use the screenshot example (CPU or GPU), and treat WPT as the test oracle.

## Inputs

HTML file or URL.

## Method

1) cargo run --release --example screenshot <file-or-url>. 2) Without a GPU adapter use the CPU renderer feature. 3) For correctness run WPT paths at the pinned WPT commit; output report and PNGs. 4) Quarantine tests that newly time out on unsupported features.

## Expected artifact

PNG of the rendered page; WPT pass/fail report.

## Check

WPT result diff between commits.

## Failure clue

No GPU adapter on headless hosts; very low subtest counts mean the test died early.

## Provenance

DioxusLabs/blitz AGENTS.md at 49ca7ba0

## Links

- alternative to [chrome-headless-shell](../tool/chrome-headless-shell.md) (`tool:chrome-headless-shell`): renders HTML/CSS without a browser process
- part of [Blitz](../repo/dioxuslabs--blitz.md) (`repo:dioxuslabs/blitz`): method:render-html-headless-to-png-with-blitz-and-gate-on-wpt summary names 'blitz'
- uses [HTML](../format/html.md) (`format:html`): method:render-html-headless-to-png-with-blitz-and-gate-on-wpt trigger names 'html'
- uses [PNG](../format/png.md) (`format:png`): method:render-html-headless-to-png-with-blitz-and-gate-on-wpt expected_artifact names 'png'

## Linked from

- [Web Platform Tests](../verifier/web-platform-tests.md) (`verifier:web-platform-tests`) verifies this
