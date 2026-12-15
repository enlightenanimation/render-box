# Analyse a motion-matching feature matrix before tuning

Method · `method:analyse-a-motion-matching-feature-matrix-before-tuning`

Export the motion database poses and feature matrix to CSV, check their frame counts agree, drop all-zero components, normalise, and plot distributions and runtime best-match frames before changing feature weights.

- Source: https://github.com/o3de/o3de/blob/0e3bc3e558723d652ec73122524f46dacac3f739/Gems/MotionMatching/JupyterNotebooks/FeatureAnalysis.ipynb
- First published 2021-04-05 (day; repository created on GitHub) · [source](https://api.github.com/repos/o3de/o3de)
- Also called: animation database analysis, feature matrix, learned motion matching, motion matching

## When to use

A motion-matching controller picks poor frames or jitters and the feature weights or feature set need changing.

## Decide

Inspect the data the search actually sees before touching weights: remove dead components, rescale, and compare recorded runtime matches against the database.

## Inputs

Database poses CSV and feature matrix CSV sampled at one rate; optional runtime recording of poses, features and chosen frames.

## Method

Load poses and features; fail loudly when their row counts differ. Remove feature columns that are zero for every frame. Apply min-max normalisation per component. Plot a histogram and a box plot per component and a PCA scatter to spot outliers and components that dominate distance. Load a runtime recording and overlay its chosen best-match frames on the database timeline to see where the search jumps.

## Expected artifact

A notebook report of per-component distributions, cleaned and normalised feature matrix, and a timeline of runtime match choices.

## Check

Frame counts of poses, features and recording agree; no component's range dwarfs the others after scaling; best-match jumps line up with visible pops in playback.

## Failure clue

One component with a far larger range than the rest (it decides every match); frames whose features are all zero; recordings whose frame count differs from the database.

## Provenance

o3de/o3de Gems/MotionMatching/JupyterNotebooks/{FeatureAnalysis,LearnedMotionMatching}.ipynb @0e3bc3e5

## Links

- part of [O3DE](../repo/o3de--o3de.md) (`repo:o3de/o3de`): method:analyse-a-motion-matching-feature-matrix-before-tuning provenance names 'o3de o3de'
