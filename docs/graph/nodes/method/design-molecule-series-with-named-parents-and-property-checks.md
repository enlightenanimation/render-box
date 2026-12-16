# Design molecule series with named parents and property checks

Method · `method:design-molecule-series-with-named-parents-and-property-checks`

Build molecules from SMILES with RDKit, name each analogue's parent, compute properties (MW, cLogP, TPSA, Lipinski, Veber, QED, alerts), embed conformers and write SDF for a 3D viewer.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/rdkit/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: analogue series, conformers, rdkit, smiles
- 'rdkit' also names, in rank order: `tool:rdkit`

## When to use

A request ends in a molecule, a property or a chemical series.

## Decide

Record parent links so a series stays traceable; use the pinned RDKit only.

## Inputs

SMILES or scaffold, substitutions.

## Method

Parse; embed several conformers and minimise; compute descriptors and alerts; write SDF and a table; compare analogues to parent by similarity.

## Expected artifact

out/<name>.sdf plus property table.

## Check

Molecule sanitises; descriptors in expected ranges; verdict passes.

## Failure clue

Invalid valence, a single unminimised conformer.

## Provenance

github.com/autonomous-ai/openharness store/agents/rdkit

## Links

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:design-molecule-series-with-named-parents-and-property-checks provenance names 'autonomous ai openharness'
- uses [rdkit](../tool/rdkit.md) (`tool:rdkit`): method:design-molecule-series-with-named-parents-and-property-checks summary names 'rdkit'
