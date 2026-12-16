# Browse an app's HTTP API one directory level at a time

Method · `method:browse-an-app-http-api-one-directory-level-at-a-time`

An agent controls a running app through a self-describing HTTP API: fetch a compact operation directory, follow child paths one level at a time, and append route paths to the discovered base keeping proxy prefixes.

- Source: https://github.com/jaysmito101/terraforge3d/blob/ac3b66085021848eb375bec39adda40cb04b4f28/Binaries/Data/Api/SKILL.md
- First published 2021-09-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/Jaysmito101/TerraForge3D)
- Also called: agent api skill, operation directory, progressive api discovery

## When to use

An application exposes many operations to agents and must keep the skill text small.

## Decide

Serve the skill from the app; never guess host or port; expand only the directory branch needed.

## Inputs

Public base URL from the host, operation directory endpoint.

## Method

Derive the base URL from where the skill was loaded or ask the host. Request the operations directory, choose a child path, request it, repeat until reaching an operation with its schema, then call it. Concatenate base and route path literally.

## Expected artifact

Agent calls that reach the correct operation with valid parameters.

## Check

Calls succeed behind a path-prefixed proxy.

## Failure clue

Requests sent to the origin root and missing a proxy prefix, or a guessed port.

## Provenance

jaysmito101/terraforge3d Binaries/Data/Api/SKILL.md

## Links

- part of [TerraForge3D](../repo/jaysmito101--terraforge3d.md) (`repo:jaysmito101/terraforge3d`): method:browse-an-app-http-api-one-directory-level-at-a-time provenance names 'jaysmito101 terraforge3d'
