# Recover a GPU VM from a zone stockout

Method · `method:recover-a-gpu-vm-from-a-zone-stockout`

Treat ZONE_RESOURCE_POOL_EXHAUSTED as missing hardware in one zone for one shape, not quota: find sibling zones for the shape and accelerator, let bulk create pick a zone, check Spot obtainability, queue with flex-start, then add regional MIGs and reservations.

- Source: https://github.com/google/skills/blob/a7d165b0d1c11f0de1ed7cbc95443c586d40367c/skills/cloud/compute-resource-availability-troubleshooting/SKILL.md
- First published 2026-03-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/google/skills)
- Also called: dws flex start, gpu stockout, l4 capacity, spot capacity advisor, zone resource pool exhausted

## When to use

Creating or starting a GPU (or large CPU) VM fails with a resource-availability error rather than QUOTA_EXCEEDED.

## Decide

Never request a quota increase for a stockout; change zone, shape or provisioning model first, and buy reservations only for steady demand.

## Inputs

Project, region, machine type, accelerator type and count, whether Spot is acceptable.

## Method

Confirm the error class in audit logs and read any zonesAvailable hint. List zones in the region that offer the machine type and accelerator. Create through bulk insert with a regional target and ANY_SINGLE_ZONE (or BALANCED) so the service picks a zone with capacity. For Spot, compare obtainability scores and expected uptime across zones and shapes before creating. Try a smaller shape when the large one is scarce. For scarce GPUs queue a flex-start request that waits up to a set duration. Longer term: regional managed instance groups with any/balanced distribution, multi-family instance flexibility, and on-demand or future reservations.

## Expected artifact

A running VM in an available zone, or a queued capacity request, plus a record of which zones failed.

## Check

The VM reaches RUNNING; audit logs show no further pool-exhausted errors for the chosen zone.

## Failure clue

Retrying the same zone in a loop, or raising quota and seeing the same error.

## Provenance

google/skills skills/cloud/compute-resource-availability-troubleshooting/SKILL.md; skills/cloud/compute-spot-capacity-advice/SKILL.md; skills/cloud/compute-future-reservations/SKILL.md

## Links

- part of [Google agent skills](../repo/google--skills.md) (`repo:google/skills`): method:recover-a-gpu-vm-from-a-zone-stockout provenance names 'google skills'
- uses [Google Cloud CLI](../tool/gcloud.md) (`tool:gcloud`): read in google/skills at a7d165b0d1c1: skills/cloud/compute-future-reservations/SKILL.md names 'google cloud cli'
