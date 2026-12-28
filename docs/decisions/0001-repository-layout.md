# ADR-0001 — Stable repository layout and asset contracts

Status: initial baseline accepted for implementation.

## Decision

1. Root is one importable Godot project. Canonical art assets live under res://assets/ with separate primitives/models/exact, textures and materials.
2. Resource IDs are lowercase snake_case and unique within their family. Asset identity is ID + path; new experiments must reference existing IDs rather than copy files. Avoid renaming even if the research reorganizes. Breaking changes (topology, counts, alpha mode, surface slots) create new asset IDs, not silent replacement.
3. Original GLB/PNG/material inputs, deterministic generators, manifest, and import sidecars are committed. Imported cache .godot/ is not committed. Generator changes must update manifest; exact serialized meshes are tied to Godot version and may be regenerated in place for a selected engine baseline.
4. The exact mesh family exists because GLB import may reindex/weld/compress data. Exact tests use explicit arrays, then verify primitive mode, vertex count and index count after loading. Neither a GLB file name nor array source count proves the actual GPU command.
5. StandardMaterial3D resources are independent of GLB scene imports. Manifest links each GLB surface slot to a material by ID. The gallery assigns overrides, preserving the possibility of reuse with another material.
6. Shared scene preview lives in scenes/asset_gallery/. Actual experiments live independently in experiments/<stable-id>/ with README, scene(s), test script(s), expected state and links to evidence. Research summaries live under docs/research/<stable-id>/ once created.
7. Large raw GPU captures, logs and transient profiler output go under ignored artifacts/<stable-id>/; commit concise reproducible summaries, capture identifiers and checksums in the experiment or research report. Capture paths must be relative/redacted.
8. Initial environment verified Godot 4.8 stable. The project uses Compatibility for preview only, not as a final renderer decision. Earlier versions have not been tested, and serialized exact assets may need regenerating using the target version.

## Evolution

- Add categories only if no existing category fits. Do not reorganize every experiment.
- Asset manifest schema version is separate from engine version. Backward-incompatible schema changes require an ADR and migration.
- Keep research and resource generation decoupled. No engine modifications or production code required for the asset layer.
