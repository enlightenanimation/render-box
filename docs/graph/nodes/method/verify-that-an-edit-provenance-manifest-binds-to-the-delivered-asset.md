# Verify that an edit provenance manifest binds to the delivered asset

Method · `method:verify-that-an-edit-provenance-manifest-binds-to-the-delivered-asset`

Check that a valid provenance record describes the bytes being shown.

- Source: docs/methods-pipeline-packaging.md#verify-that-an-edit-provenance-manifest-binds-to-the-delivered-asset
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-pipeline-packaging.md#verify-that-an-edit-provenance-manifest-binds-to-the-delivered-asset)

## Decide

Check asset binding independently of signer trust when reviewing an editorial provenance claim. Keep the delivered asset, manifest, and validation result identifiable.

## Expected artifact

The original passes binding and the modified asset fails binding even if the manifest itself is intact. Report the evidence scope and preserve both identifiers for review.

## Check

Bind a local provenance record or a synthetic hash witness to one original image. Offer a slightly changed image with the same manifest as the control.

## Failure clue

Offer a slightly changed image with the same manifest as the control. The original passes binding and the modified asset fails binding even if the manifest itself is intact.

## Provenance

[contentauth/c2pa-rs at pinned source](https://github.com/contentauth/c2pa-rs/blob/8743dc1b4ea39bfec67271691886e22ff6a3d680/sdk/src/manifest.rs) · [Terms](https://github.com/contentauth/c2pa-rs/blob/8743dc1b4ea39bfec67271691886e22ff6a3d680/LICENSE-APACHE) (Apache-2.0 or MIT at the source file’s election).
