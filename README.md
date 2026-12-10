# SVG Export for Houdini · v0.2

![SVG Export for Houdini](docs/images/svg_export_houdini.png)

**简体中文** | [English](README.en.md)

[下载](https://github.com/hendasheng/svg_export_houdini/releases/tag/v0.2)

将 Houdini 中的平面多边形几何导出为 SVG 矢量文件。通过按钮手动导出，上游变化、接线和节点重新计算不会自动写文件。

## 功能

- 导出前使用独立 VEX 节点检查整份输入是否共面。
- 自动识别 XY、XZ、YZ 投影平面，也可手动选择。
- 固定比例：**1 Houdini 单位 = 1000 SVG px**，保持长宽比例。
- 根据投影后的包围盒设置画布及 `viewBox`。
- 输出读取 Cd 颜色的 SVG 路径，无 Cd 时默认黑色，闭合多边形输出闭合路径。
- 导出失败时通过 Houdini 状态栏提示，校验失败不覆盖目标文件。
- 导出路径默认为空，不包含作者本地路径。

## 环境与资产文件

**已验证支持 Houdini 21 及以上版本（Houdini 21+）**。Houdini 21 之前的版本尚未验证。开发环境为 Houdini 22.0.466（Windows）。

本地资产：[hda/svg_export_v0.2.hdalc](hda/svg_export_v0.2.hdalc)。Release v0.2 附件名为 `svg_export_v0.2.hdalc`，内容相同。这是使用 Houdini Indie 创建的数字资产，其使用受 SideFX 相应许可约束。

当前发布版本为 **0.2**。本地仓库可直接安装 `hda/svg_export_v0.2.hdalc`；也可从上方 Release 下载附件。

显示名称为 `SVG Export 0.2`。为兼容已有实例，内部类型标识仍为 `lnlao::svg_export::0.2`；发布版本以资产元数据及 Release 标签为准。

## 安装

1. 从 [v0.2 Release](https://github.com/hendasheng/svg_export_houdini/releases/tag/v0.2) 下载 `svg_export_v0.2.hdalc`。
2. 在 Houdini 中选择 **Assets → Install Asset Library…**，选择该文件并安装。
3. 进入 Geometry 对象内部的 SOP 网络，按 **Tab** 搜索 **SVG Export**，创建节点。
4. 将要导出的几何连接到节点的第一个输入口。

安装时选择的安装范围决定资产是否在后续会话中可用。

## 使用

1. 准备平面多边形，例如平面轮廓或已转换为多边形的文字。
2. 将几何连接到 **SVG Export**。
3. 在导出文件参数中填写完整的 `.svg` 文件路径。输出目录必须已经存在。
4. 投影平面保持 **Auto**，或根据几何方向选择 **XY / XZ / YZ**。
5. 点击 **Export SVG**。
6. 查看状态栏中的成功路径或失败原因，再用浏览器或矢量编辑器打开 SVG。

再次点击导出会替换同一路径下的已有文件。仅重新计算节点不会导出。

### 参数

| 参数 | 作用 |
| --- | --- |
| Filename / 导出文件 | SVG 保存路径，支持 `$HIP` 等 Houdini 变量，默认留空 |
| Projection Plane / 投影平面 | Auto、XY、XZ 或 YZ |
| Export SVG / 导出 SVG | 校验输入并导出当前帧 |

文件路径示例：

```text
$HIP/outline.svg
```

### 输出尺寸

固定采用 **1000 px / Houdini 单位**，没有 Max Size 参数。

- 宽 1、高 1 的几何 → 1000 × 1000 px。
- 宽 2、高 1 的几何 → 2000 × 1000 px。

该比例是坐标单位到像素的映射，**不代表真实毫米尺寸**。用于打印或切割前，应在目标软件中确认物理尺寸。

### 投影方向

| 模式 | SVG 水平轴 | SVG 纵向来源 |
| --- | --- | --- |
| XY | X | Y |
| XZ | X | Z |
| YZ | Y | Z |

纵向坐标会翻转以适配 SVG 向下的 Y 轴；几何会平移到画布范围内，原场景中的绝对位置不保留。

## 平面检查

整个输入的所有点必须位于同一平面。检查会排除点数不足、退化成直线、无效坐标和非共面输入。

- 多个相互分离的图形可以导出，前提是它们共面。
- 不同高度的平行面不视为同一平面，不能一起导出。
- 手动选择投影也不能跳过平面检查。
- 容差为输入包围盒对角线长度的 `1e-6`，最小为 `1e-9`。

倾斜平面可能通过共面检查，但 Auto 目前只识别三个轴向平面。手动投影倾斜平面会产生投影缩短，不是自动展开。

## 内部结构

```text
输入 → CHECK_PLANAR（Detail VEX）→ output0
```

`CHECK_PLANAR` 只负责检查，不写文件。它输出以下 Detail 属性，便于在 Geometry Spreadsheet 中查看：

| 属性 | 含义 |
| --- | --- |
| is_planar | 1 表示通过共面检查 |
| planar_error | 点到参考平面的最大距离 |
| planar_tolerance | 检查容差 |
| plane_normal | 非退化输入的参考平面法线 |
| check_message | 检查结果或失败原因 |

导出实现位于 HDA 的 **PythonModule** 中。按钮回调调用 `export_svg`，先读取 VEX 检查结果，再进行投影和文件写入。

## 当前限制

- 导出器处理 Polygon；NURBS、Bezier、打包几何等应先解包并转换为多边形。
- 文字输出为几何轮廓，不保留可编辑字体文本。
- 当前按 Cd 填充（缺省黑色）、无描边；代码中的线宽固定为 1，但无描边模式下不影响显示。
- 每个多边形独立写为路径，尚未实现复合路径、孔洞合并、材质着色器或图层分组。带孔文字及嵌套轮廓需要在目标软件中检查。
- 不提供相机投影、可见性计算、三维模型轮廓提取或自动展开。
- 对开放折线，SVG 的填充显示可能与预期不同；当前主要面向闭合平面轮廓。
- 本工具未将几何单位解释为米、厘米或毫米。

## 常见问题

**接线或调整上游会自动导出吗？**  
不会，只有点击导出按钮才会写文件。

**为什么非平面模型无法导出？**  
这是输入保护，防止误将三维模型压成二维。请先准备共面的二维几何。

**为什么文件没有生成？**  
检查输出路径是否以 `.svg` 结尾、目录是否存在，以及状态栏中的校验提示。

**为什么圆孔或文字孔洞被填满？**  
当前不处理复合路径的孔洞关系，需要在矢量编辑器中处理，或等待后续支持。

## 许可

资产的 Houdini 许可类型与源码的开源许可证是两件事。`.hdalc` 不因公开发布而变为商业版 `.hda`。

源码再分发及修改授权请以仓库后续提供的 `LICENSE` 为准；当前 README 不替作者选择或授予开源许可证。

## 本地目录

- `hda/`：带版本号的数字资产，当前为 `svg_export_v0.2.hdalc`。
- `README.md`：中文说明。
- `README.en.md`：英文说明。

后续资产及文档以本仓库为维护位置；历史 Release 附件不会因本地重命名而自动变化。

## v0.2：Cd 颜色

本地资产：[hda/svg_export_v0.2.hdalc](hda/svg_export_v0.2.hdalc)，显示名称 SVG Export 0.2。v0.1 保留不变；顶部下载链接指向 v0.2。

每条 SVG 路径优先使用 Primitive Cd，其次 Vertex Cd、Point Cd，最后 Detail Cd。点或顶点颜色按每个面的顶点取 RGB 算术平均，不生成渐变。没有 Cd 或颜色无效时输出黑色。RGB 按 0–1 读取，截取到有效范围并量化为 8 位十六进制；不做线性到 sRGB 转换。

导出模块源码位于 src/svg_export.py；修改源码后需要同步到 HDA 的 PythonModule，文件不会自动加载。

## 导出示例

[查看 Cd 颜色导出示例](examples/svg_export_cd_example.svg)。这是实际导出的 SVG，可下载后用浏览器或矢量编辑器打开。

![Cd 颜色导出示例](examples/svg_export_cd_example.svg)

## 非 Indie 用户：从源码重建

参阅 [AGENTS.md 重建指南](AGENTS.md)，在自己的 Houdini 许可环境下，使用 Python 和 VEX 源码创建对应版本的资产，无需加载 Indie 二进制。
