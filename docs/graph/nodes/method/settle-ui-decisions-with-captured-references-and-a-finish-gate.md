# Settle UI decisions with captured references and a finish gate

Method · `method:settle-ui-decisions-with-captured-references-and-a-finish-gate`

Avoid generic generated UI: ask a reference corpus one design decision at a time, design empty/loading/error/overflow states with real content, render and look, then answer a six-question gate before calling it done.

- Source: https://github.com/dionisselami/thinkui/blob/b94cbdfbdd30b872288116e4c2c68a4ed0b70e56/README.md
- First published 2026-11-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/Dionisselami/thinkui)
- Also called: UI references, anti-slop UI, design gate

## When to use

An agent builds or redesigns a screen and the result looks templated.

## Decide

One evidence query per open decision, phrased in the product's vocabulary; one element wins per screen.

## Inputs

Screen purpose, real content samples, design tokens, optional reference search.

## Method

Query references per decision and read what each demonstrates; design four data states; replace placeholder names and round numbers; pick the winning element; extend existing tokens; render at phone and desktop widths and inspect; answer gate: specific, evidence, states, content, hierarchy, honest limits.

## Expected artifact

A screen plus a three-line report: decision, changed, unverified.

## Check

Screenshots at two widths with all states and real content; every gate line answered.

## Failure clue

Hero plus three cards, placeholder names, claims about renders never taken.

## Provenance

repo:dionisselami/thinkui skills/thinkui-anti-slop/SKILL.md

## Links

- part of [ThinkUI](../repo/dionisselami--thinkui.md) (`repo:dionisselami/thinkui`): method:settle-ui-decisions-with-captured-references-and-a-finish-gate provenance names 'dionisselami thinkui'
