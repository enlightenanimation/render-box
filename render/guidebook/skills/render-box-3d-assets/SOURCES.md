# Sources: render-box-3d-assets

Every sentence and every line of code in this skill was written for it; nothing below was copied. Facts come from the
image's own manifest, build checks and `docs/ml-models.md`.

- Assimp, https://github.com/assimp/assimp, BSD-3-Clause (contrib code under BSD-2-Clause, BSL-1.0, MIT): the `export` and `info` commands and format names the image's check ran.
- trimesh, https://github.com/mikedh/trimesh, MIT: `load(..., force="mesh")` and GLB export.
- glTF Transform, https://github.com/donmccurdy/glTF-Transform, MIT: `inspect`, `validate`, `meshopt`, `draco`; its tree holds gltf-validator (Apache-2.0), meshoptimizer (MIT) and draco3dgltf (Apache-2.0).
- gltfpack and meshoptimizer, https://github.com/zeux/meshoptimizer, MIT: `-i`, `-o`, `-cc`, the meshopt extension, no KTX2 in the WASM build.
- OpenUSD usd-core, https://pypi.org/project/usd-core/, Tomorrow Open Source Technology License 1.0 (Apache-2.0 with a trademark clause): `Usd`, `UsdGeom`, `UsdUtils.CreateNewUsdzPackage`.
- Kiln, https://github.com/uilianks/kiln, MIT (at the image's pinned commit): `kiln build`, its output folders, its own `SKILL.md` and `reference.md`.
- MVE, https://github.com/simonfuhrmann/mve, BSD-3-Clause and BSD-2-Clause, and mvs-texturing, https://github.com/nmoehrle/mvs-texturing, BSD-3-Clause, BSD-2-Clause, Zlib and MPL-2.0: the command chain and flags the image's check ran; the image builds `sfmrecon` with SIFT only.
- oneTBB runtime (libtbb12), Apache-2.0: the library MVE and texrecon link.
