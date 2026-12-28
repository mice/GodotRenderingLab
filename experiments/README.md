# Experiments

No rendering experiments are implemented by the asset bootstrap.

Future independent cases use stable IDs:
```text
experiments/<id>/
├── README.md        # hypothesis, environment, inputs, commands, expected/actual results
├── scenes/
└── scripts/
```

Shared meshes and materials are referenced by stable res://assets paths. Record exact engine commit/version, backend, renderer, device/driver, and distinction between source data, imported resources, draw lists and actual GPU commands. Do not infer draw calls from vertex counts alone.
