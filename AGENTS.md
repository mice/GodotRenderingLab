# Repository conventions

- This is a standalone Godot rendering lab. Do not add game-specific business code, proprietary assets, unrelated projects, or engine forks.
- Read docs/decisions/0001-repository-layout.md before changing layout; preserve stable asset IDs and paths. Add new assets under the existing category and update assets/manifest.json using its generator. Incompatible variants get a new ID.
- Distinguish GLB source geometry from imported Godot geometry. Use exact ArrayMesh fixtures for tests that depend on precise vertex/index/topology counts. Always record Godot version, renderer, backend and actual imported arrays.
- Experiments belong in experiments/<stable-id>/ and reference shared assets; do not duplicate assets. Do not put assertions or benchmarks into the gallery.
- Regenerate assets with the tools/ scripts and run both validation scripts; record any version-specific differences. Keep .import and .uid sidecars under version control; do not commit .godot/ or raw capture files.
- No external assets or new dependencies without documented provenance and approval. Do not choose a license or publish unrelated content.
- Do not implement features or performance improvements as part of a research-only task. Distinguish source observations from runtime GPU capture.
