# Initial asset acceptance — PASS (resource layer only)

Validation environment: Godot 4.8.stable.official.6b1d9928d, Linux headless. Import settings disable generated mesh LODs/shadow meshes, mesh compression, animation import, automatic 3D texture compression and alpha border correction for controlled inputs. Imported cache rebuilt after writing settings.

## Results

- Python source validation: PASS, 31 hashed generated GLB/PNG/material resources and 5 exact geometry files.
- Fresh Godot import: PASS, no errors.
- Godot resource validation: PASS, 36 resources checked, 0 failures.
- Asset Gallery startup in headless mode: PASS, no script or loading errors.
- Visual GPU capture: NOT VERIFIED (headless environment). No GPU draw, rendering sequence, or performance claims are made.
- Other Godot versions/renderers/platforms: NOT VERIFIED. Exact resources serialized by 4.8 may need regeneration under target version.

## Key finding: GLB import changes data organization

| Asset | Source vertex/index count | Godot imported vertex/index count |
|---|---|---|
| triangle.glb | 3 / 0 | 3 / 3 |
| quad_non_indexed.glb | 6 / 0 | 6 / 6 |
| quad_indexed.glb | 4 / 6 | 4 / 6 |
| cube.glb | 24 / 36 | 24 / 36 |
| sphere.glb | 325 / 1584 | 323 / 1584 |
| crate.glb | 24 / 36 | 24 / 36 |
| building.glb | 24 / 36; 18 / 24 | 24 / 36; 18 / 24 |
| tree.glb | 24 / 36; 8 / 12 | 24 / 36; 8 / 12 |

The exact ArrayMesh files retained triangle 3/0, indexed quad 4/6, non-indexed quad 6/0, lines 4/0, points 3/0, with matching primitive types. This confirms that exact fixtures are necessary for subsequent draw-command research; it does not prove which graphics API command a renderer issues.

Reproduction commands and validation scripts are in README.
