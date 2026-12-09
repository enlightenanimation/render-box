# Design molecule series with named parents and property checks

Method · `method:design-molecule-series-with-named-parents-and-property-checks`

Build molecules from SMILES with RDKit, name each analogue's parent, compute properties (MW, cLogP, TPSA, Lipinski, Veber, QED, alerts), embed conformers and write SDF for a 3D viewer.

- Also called: analogue series, conformers, rdkit, smiles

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

- implements [SDF (chemical table file)](../format/mol-sdf.md) (`format:mol-sdf`)
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`)
- requires [RDKit](../tool/rdkit.md) (`tool:rdkit`)
