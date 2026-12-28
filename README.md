# Godot Rendering Lab

独立的 Godot 渲染架构研究实验仓库。首版只提供基础资源、可复现生成工具、资源检查和预览场景；不包含渲染性能结论，也不依赖任何游戏项目。

A standalone Godot rendering research laboratory with deterministic test assets, exact geometry fixtures, and an asset gallery.

## Quick start

首版实际验证环境：Godot 4.8 stable official（6b1d9928d）。用 Godot Project Manager 导入根目录 `project.godot`，运行 Asset Gallery（F6 或 F5）。默认 Compatibility 仅用于预览；不代表研究的渲染器选型。其他版本必须重新导入、验证，必要时用该版本重新生成 exact 资源。

## 资源清单

| 资源 | 数量 | 说明 |
|---|---:|---|
| GLB Mesh | 8 | triangle、indexed/non-indexed quad、cube、sphere、crate、building、tree |
| Exact ArrayMesh | 5 | triangle、indexed quad、non-indexed quad、lines、points |
| PNG Texture | 9 | UV、albedo、二值 alpha、渐变 alpha、normal |
| StandardMaterial3D | 14 | 不透明、纹理、法线、alpha scissor、alpha blend |
| Asset Gallery | 1 | 仅为资源目视检查，不作性能 benchmark |

查看 [asset manifest](assets/manifest.json)、[资产说明](docs/asset-catalog.md) 和 [验证记录](docs/asset-validation.md)。

**GLB 源文件与 Godot 实际导入的 Mesh 数据不能视为等价。** 精确 Draw 实验使用 `assets/meshes/exact/`；GLB 用于代表性场景。首版导入验证已经确认源 non-indexed GLB 被导入为 indexed Mesh。

## 目录

```text
GodotRenderingLab/
├── project.godot
├── assets/
│   ├── manifest.json
│   ├── meshes/
│   │   ├── primitives/    # GLB 基础几何
│   │   ├── models/        # GLB 代表性模型
│   │   └── exact/         # 精确 ArrayMesh fixtures
│   ├── textures/
│   └── materials/
├── scenes/asset_gallery/  # 全库资产预览
├── experiments/           # 独立研究用例
├── tools/                 # 可复现生成工具
├── tests/                 # 基础资源验收
└── docs/                  # 目录契约、资产清单、研究报告
    └── decisions/
```

目录、资产 ID、路径与演进原则见 [ADR-0001](docs/decisions/0001-repository-layout.md) 和 [AGENTS.md](AGENTS.md)。

## Reproduce and validate

在仓库根目录运行（Python 3，无第三方模块）：

```sh
python tools/generate_assets.py
godot --headless --path . --script tools/generate_exact_meshes.gd
godot --headless --path . --editor --import
python tests/validate_source_assets.py
godot --headless --path . --script tests/validate_assets.gd
godot --headless --path . --quit-after 3
```

生成器是源数据的确定性来源；manifest 包含 GLB/PNG/material 的 SHA-256。Exact ArrayMesh 的序列化与引擎版本有关，以生成器及运行时数组验收为准。

本仓库所有首版资源均由仓库内的生成工具原创生成，无外部模型、贴图或第三方资源依赖。仓库所有者尚未指定对外许可；不擅自添加开源许可证。
