# Rebuilding SVG Export / 重建 SVG Export

This file guides contributors and coding agents working in this repository.
本文件用于指导用户及 AI 助手，从文本源码在自己的 Houdini 环境中重建资产。

## Scope / 范围

Current source version: **0.2**. **Verified compatibility: Houdini 21+. Versions earlier than Houdini 21 have not been verified.**

已验证支持 Houdini 21 及以上版本；Houdini 21 之前的版本尚未验证。 The supplied binary is an Indie `.hdalc`.
Users of another license edition can rebuild the node network from source and let their Houdini license determine the appropriate asset format. A commercial license may save commercial `.hda`; Indie and Apprentice have their respective restrictions. Follow current SideFX licensing terms. Renaming a suffix or editing a license header does not change licensing.

当前源码版本为 **0.2**。非 Indie 用户可在自己的 Houdini 许可环境中新建节点，从源码重建资产；最终格式由自己的许可决定。不要通过改后缀或修改文件头尝试转换许可证。本指南不要求加载已发布的 Indie 二进制文件。

## Source of truth / 源码位置

- `src/check_planar.vfl`: complete Detail Wrangle planarity check.
- `src/svg_export.py`: complete HDA PythonModule, including Cd colors.
- `README.md` / `README.en.md`: behavior, usage and limitations.
- `examples/svg_export_cd_example.svg`: example output.
- `hda/`: versioned binary assets; preserve older versions.

The source files are copied into the asset during authoring. They are not loaded automatically at runtime.
源码需复制进资产定义，运行时不会自动加载仓库中的文件。

## Build from scratch / 从零重建

Use a new, empty scene created under the intended Houdini license. Do not open an Indie HIP/HDA as the starting point for a commercial build.
在目标许可下新建空场景，不以 Indie 工程或资产作为商业版重建起点。

1. Create a Geometry object and a SOP Subnet named `svg_export`.
2. Inside it, connect: **Subnet Input 0 → Attribute Wrangle → Output**.
3. Name the Wrangle exactly **CHECK_PLANAR**, set **Run Over = Detail (only once)**, and paste all of `src/check_planar.vfl` into its VEXpression.
4. Name the Output `output0`, set **Output Index = 0**, connect the Wrangle to it, and display/render the Output.
5. Create a Digital Asset from the subnet using the normal Houdini UI. Use your own namespace, for example `yourstudio::svg_export::0.2`; the Python code does not depend on this type name. Set label **SVG Export 0.2**, version metadata **0.2**, and one geometry input.
6. In **Type Properties → Parameters**, create the interface below. These must be definition parameters, not instance-only spare parameters.
7. In **Type Properties → Scripts → PythonModule**, paste all of `src/svg_export.py`.
8. Set the export button callback to Python, using the one-line callback below.
9. Apply/save the definition to a file permitted by your installed license. Choose a versioned filename. Install the result in your own scene and verify it.

中文操作对应：新建 Geometry 和 Subnet → 内部接输入、Detail Wrangle 与 Output → Wrangle 命名 CHECK_PLANAR 并粘贴 VEX → 创建数字资产 → Type Properties 中添加参数与 PythonModule → 配置按钮回调 → 使用自己许可允许的格式保存。

### Required interface / 必需参数

| Internal name | Type | Default / items |
| --- | --- | --- |
| `filename` | String, file chooser | Empty string; SVG output filename |
| `projection` | Ordered Menu | Index 0; exact order: `auto`, `xz`, `xy`, `yz` |
| `export_svg` | Button | Python callback below |

Suggested menu labels: Auto, XZ, XY, YZ. Keep tokens and order unchanged because the exporter accepts the ordered menu index.
菜单显示名可翻译，但内部参数名、菜单 token 及顺序必须保持一致。

Button callback / 按钮回调：

```python
kwargs["node"].hdaModule().export_svg(kwargs["node"])
```

Do not place export code in a Python SOP cook script. Recooking, connecting inputs and changing parameters must never write files.
不要将导出代码放入 Python SOP 的计算脚本，普通计算不得写文件。

## Behavior to preserve / 必须保留的行为

- All input points must be coplanar; empty, degenerate and invalid input is blocked.
- The button checks `is_planar` from `CHECK_PLANAR` before writing.
- Projection options are Auto/XY/XZ/YZ; this is not 3D unfolding.
- Scale: **1000 SVG pixels per Houdini unit**, no physical-unit conversion.
- Cd precedence: primitive, vertex, point, detail. Vertex/point colors are averaged per polygon; absent/invalid Cd is black. RGB is clamped to 0–1 and written as 8-bit hex without a color-space conversion.
- Export paths default empty. No author's absolute paths in parameter defaults.
- Temporary-file writing followed by replacement protects the target file.
- Each polygon is a separate filled SVG path. Hole/compound-path and gradient limitations remain documented.
- VEX validation and Python export stay separate.

## Verification checklist / 验证清单

- A closed planar square exports; a nonplanar box, empty input and a line are rejected without overwriting an existing file.
- XY, XZ and YZ inputs work in Auto; manual projection does not bypass planarity.
- A 1 × 1 shape produces 1000 × 1000 px.
- Missing Cd → `#000000`; primitive Cd (1,0,0) → `#ff0000`.
- Red/blue point or vertex colors average to `#800080` on a polygon containing equal samples.
- Detail Cd (0,1,0) → `#00ff00` when higher-priority Cd attributes are absent.
- Colors outside 0–1 are clamped; invalid colors fall back to black.
- Recooking without clicking Export leaves the output file unchanged.
- Parse generated SVG as XML and visually inspect outlines and colors.
- Save and reopen the asset; confirm the button still calls PythonModule and filename defaults remain empty.
- Test the built asset in the actual target Houdini edition; Houdini 21+ compatibility has been verified, but this does not imply every license edition and platform combination has been tested.

## Repository workflow / 仓库维护

Work in this repository. Update text source and HDA PythonModule/VEX together. Preserve historical binaries; put a new release in a new versioned asset file. Document the target Houdini build and license edition. Never silently commit `hda/backup/`, temporary exports, credentials or personal paths. Do not publish a Release or change a license unless the user explicitly requests it.

Houdini's binary license restrictions and a source-code license are separate. Follow the repository LICENSE if one is provided; this guide itself does not select or grant an open-source license.

## Default instance name / 默认实例名称

Copy src/on_created.py into the HDA OnCreated event script and set its language to Python. Newly created default instances are named svg_export_v0.2; duplicates use _1, _2, etc. Explicit custom names and existing instances are preserved.

将 src/on_created.py 复制到资产 OnCreated 事件，语言设为 Python。默认新建名称为 svg_export_v0.2，重名追加 _1、_2；不改已有实例及显式自定义名称。
