# SVG Export for Houdini · v0.2

![SVG Export for Houdini](docs/images/svg_export_houdini.png)

[English](README.md) | **简体中文** · [下载](https://github.com/hendasheng/svg_export_houdini/releases/tag/v0.2)

将平面多边形导出为 SVG：自动或手动选择投影平面，读取 `Cd` 填充颜色，固定 **1 Houdini 单位 = 1000 px**。仅点击按钮时导出，接线和重新计算不会写文件。

## 兼容与安装

**已验证支持 Houdini 21+；更早版本尚未验证。** 开发环境：Houdini 22.0.466 / Windows。

1. 从 Release 下载，或使用仓库中的 [svg_export_v0.2.hdalc](hda/svg_export_v0.2.hdalc)。
2. 在 **Assets → Install Asset Library…** 中安装；安装范围决定后续会话是否可用。
3. 进入 Geometry 的 SOP 网络，按 **Tab** 搜索 **SVG Export**，连接待导出的几何到第一输入。

资产显示名为 **SVG Export 0.2**，类型标识为 `lnlao::svg_export::0.2`。v0.1 文件保留供历史版本使用。

## 使用

1. 输入共面的 Polygon 几何，如轮廓或多边形文字。
2. 填写完整的 `.svg` 路径，例如 `$HIP/outline.svg`；目录须已存在。
3. 选择 **Auto** 或 **XY / XZ / YZ**，点击 **Export SVG**。
4. 查看状态栏结果，用浏览器或矢量编辑器打开文件。

再次导出会替换同路径文件；校验失败不覆盖文件。

| 参数 | 作用 |
| --- | --- |
| Filename | 保存路径，支持 `$HIP` 等变量，默认留空 |
| Projection Plane / Axis | Auto、XY、XZ 或 YZ |
| Export SVG | 校验并导出当前帧 |

### 颜色

按 **Primitive → Vertex → Point → Detail** 优先级读取 `Cd`。顶点或点颜色按每个面的顶点取 RGB 平均值，每条路径使用一种填充色，不生成渐变。缺少或无效的 `Cd` 使用黑色。

RGB 截取到 0–1，量化为 8 位十六进制，不做线性到 sRGB 转换。当前无描边；固定线宽 1 在无描边时不影响显示。

### 尺寸与投影

宽 2、高 1 的几何导出为 **2000 × 1000 px**。画布及 `viewBox` 自动匹配包围盒，长宽比不变；这不是毫米尺寸，打印或切割前需确认物理尺寸。

| 平面 | SVG 水平轴 | 纵向来源 |
| --- | --- | --- |
| XY | X | Y |
| XZ | X | Z |
| YZ | Y | Z |

纵向翻转以适配 SVG 坐标，几何平移到画布内，不保留原场景绝对位置。Auto 仅识别轴向平面；倾斜平面需手动投影，可能产生尺寸缩短，不等同于展开。

## 输入检查与限制

- 所有点须共面；多个共面图形可一起导出，不同高度的平行面不可以。手动投影也不跳过检查。
- 空输入、点数不足、退化直线、无效坐标及非共面输入会被拦截。容差为包围盒对角线的 `1e-6`，最小 `1e-9`。
- 仅处理 Polygon。打包几何先解包，NURBS / Bezier 先转换为多边形。
- 每个面独立输出路径；不支持复合路径、孔洞合并、材质着色器或图层分组。带孔文字与嵌套轮廓需在目标软件中检查、处理。
- 文字导出为轮廓，不保留可编辑字体。主要面向闭合轮廓，开放折线的填充可能不符合预期。
- 不支持相机投影、遮挡判断、三维轮廓提取或自动展开。

未生成文件时，先检查扩展名、目录及状态栏提示；孔洞被填满时，需在矢量编辑器中处理路径关系。

## 示例

[查看或下载实际导出的 SVG](examples/svg_export_cd_example.svg)

![Cd 颜色导出示例](examples/svg_export_cd_example.svg)

## 源码与重建

```text
输入 → CHECK_PLANAR（Detail VEX）→ output0
```

VEX 负责检查；按钮调用 PythonModule 的 `export_svg`，负责投影和写文件。检查结果可在 Geometry Spreadsheet 的 Detail 页查看：

| 属性 | 含义 |
| --- | --- |
| is_planar | 是否通过 |
| planar_error / planar_tolerance | 最大离面距离 / 容差 |
| plane_normal | 非退化输入的参考法线 |
| check_message | 结果或失败原因 |

| 目录 / 文件 | 内容 |
| --- | --- |
| `hda/` | 按版本保存的资产 |
| `src/svg_export.py` | Python 导出模块 |
| `src/check_planar.vfl` | VEX 平面检查 |
| `examples/` / `docs/images/` | 导出示例 / 文档图片 |

源码不会自动加载，修改后须同步到 HDA 的 PythonModule 或 Wrangle。非 Indie 用户可按 [AGENTS.md 中英文重建指南](AGENTS.md)，在自己的许可环境中从源码创建对应格式的资产。

## 许可

`.hdalc` 受 SideFX Indie 许可约束，公开发布不会将其变为商业版 `.hda`。源码授权与资产许可独立；仓库尚未指定开源许可证，再分发与修改条款以未来的 `LICENSE` 为准。

新建节点默认名称：`svg_export_v0.2`（重名追加编号）。
