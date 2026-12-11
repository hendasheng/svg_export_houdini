# SVG Export for Houdini · v0.2

![SVG Export for Houdini](docs/images/svg_export_houdini.png)

**English** | [简体中文](README.zh-CN.md) · [Download](https://github.com/hendasheng/svg_export_houdini/releases/tag/v0.2)

Export planar polygons to SVG with automatic or manual projection, `Cd` fill colors, and a fixed scale of **1 Houdini unit = 1000 px**. Only the export button writes files; connecting or recooking geometry does not.

## Compatibility and installation

**Verified with Houdini 21+. Earlier versions are unverified.** Developed with Houdini 22.0.466 on Windows.

1. Download the Release asset or use [svg_export_v0.2.hdalc](hda/svg_export_v0.2.hdalc) from this repository.
2. Install via **Assets → Install Asset Library…**. The installation scope determines availability in future sessions.
3. In a Geometry object's SOP network, press **Tab**, find **SVG Export**, and connect geometry to its first input.

Display name: **SVG Export 0.2**. Operator type: `lnlao::svg_export::0.2`. The v0.1 asset is retained for historical use.

## Usage

1. Supply coplanar Polygon geometry, such as outlines or polygon text.
2. Enter a complete `.svg` path, for example `$HIP/outline.svg`. The folder must exist.
3. Choose **Auto** or **XY / XZ / YZ**, then click **Export SVG**.
4. Check the status bar and open the file in a browser or vector editor.

Exporting again replaces the same file. Validation failures do not overwrite it.

| Parameter | Purpose |
| --- | --- |
| Filename | Output path; supports variables such as `$HIP`; empty by default |
| Projection Plane / Axis | Auto, XY, XZ or YZ |
| Export SVG | Validate and export the current frame |

### Colors

`Cd` priority is **Primitive → Vertex → Point → Detail**. Vertex/point RGB values are averaged over each polygon's vertices, producing one solid color per path. Missing or invalid `Cd` defaults to black; gradients are not generated.

RGB values are clamped to 0–1 and quantized to 8-bit hex, without linear-to-sRGB conversion. Paths have no stroke; the fixed stroke width of 1 has no visible effect.

### Scale and projection

A 2 × 1 shape exports as **2000 × 1000 px**. Canvas and `viewBox` fit the projected bounds without changing aspect ratio. This is not a physical millimeter scale; check dimensions before printing or cutting.

| Plane | SVG horizontal axis | Vertical source |
| --- | --- | --- |
| XY | X | Y |
| XZ | X | Z |
| YZ | Y | Z |

The vertical axis is flipped for SVG coordinates, and geometry is translated into the canvas. Absolute scene position is not preserved. Auto recognizes axis-aligned planes only; manually projecting a tilted plane can shorten dimensions and is not unfolding.

## Validation and limitations

- All points must be coplanar. Separate coplanar shapes are allowed; parallel faces at different elevations are not. Manual projection does not bypass validation.
- Empty, insufficient, degenerate, invalid or nonplanar input is blocked. Tolerance is `1e-6` times the bounding-box diagonal, with a minimum of `1e-9`.
- Polygon primitives only. Unpack packed geometry and convert NURBS / Bezier first.
- Each polygon becomes a separate path. Compound paths, hole merging, material shaders and layer grouping are unsupported. Inspect and correct text holes and nested outlines in the target editor.
- Text becomes outlines, not editable font text. Closed outlines are intended; open-polyline filling may be unexpected.
- No camera projection, occlusion solving, 3D silhouette extraction or automatic unfolding.

If no file appears, check the extension, folder and status-bar message. Filled holes require correcting path relationships in a vector editor.

## Example

[View or download an actual SVG export](examples/svg_export_cd_example.svg)

![Cd color export example](examples/svg_export_cd_example.svg)

## Source and rebuilding

```text
Input → CHECK_PLANAR (Detail VEX) → output0
```

VEX validates the input; the button calls PythonModule's `export_svg` for projection and file writing. Inspect these Detail attributes in the Geometry Spreadsheet:

| Attribute | Meaning |
| --- | --- |
| is_planar | Validation result |
| planar_error / planar_tolerance | Maximum plane distance / tolerance |
| plane_normal | Reference normal for nondegenerate input |
| check_message | Result or failure reason |

| Directory / file | Contents |
| --- | --- |
| `hda/` | Versioned assets |
| `src/svg_export.py` | Python export module |
| `src/check_planar.vfl` | VEX planarity check |
| `examples/` / `docs/images/` | Export examples / documentation images |

Source files are not loaded automatically. Synchronize edits to the HDA PythonModule or Wrangle. For another Houdini license edition, follow the [bilingual AGENTS.md rebuild guide](AGENTS.md) to build from source in your own licensed environment.

## Licensing

The `.hdalc` is subject to SideFX Indie licensing; publishing it does not make it a commercial `.hda`. Source licensing is separate. No open-source license has been specified yet; redistribution and modification terms will be defined by a future `LICENSE`.

Default new instance name: `svg_export_v0.2` (numbered suffix on duplicates).
