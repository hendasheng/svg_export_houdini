# SVG Export for Houdini · v0.2

![SVG Export for Houdini](docs/images/svg_export_houdini.png)

[简体中文](README.md) | **English**

[Download](https://github.com/hendasheng/svg_export_houdini/releases/tag/v0.2)

Export planar polygon geometry from Houdini to SVG. Exporting is manual: connecting geometry, changing upstream nodes, or recooking does not write files.

## Features

- Independent VEX planarity validation before export.
- Automatic axis-plane detection, with manual XY, XZ and YZ options.
- Fixed scale: **1 Houdini unit = 1000 SVG pixels**.
- Canvas and `viewBox` fitted to the projected bounds.
- Cd-colored paths (black without Cd), with closed paths for closed polygons.
- Status-bar feedback; validation failures do not overwrite the output.
- Empty output filename by default; no author-specific local path.

## Download and requirements

Install the local [hda/svg_export_v0.2.hdalc](hda/svg_export_v0.2.hdalc), or download **svg_export_v0.2.hdalc** from [Release v0.2](https://github.com/hendasheng/svg_export_houdini/releases/tag/v0.2). The local versioned file and the existing Release attachment contain the same asset.

**Verified to support Houdini 21 and later (Houdini 21+).** Versions earlier than Houdini 21 have not been verified. Developed with Houdini 22.0.466 on Windows. This is an Indie asset (`.hdalc`), subject to the applicable SideFX license.

The display name is **SVG Export 0.2** and its metadata version is **0.2**. The internal operator identifier remains `lnlao::svg_export::0.2` for compatibility with existing instances; it is not the release version.

## Installation

1. Download `svg_export_v0.2.hdalc`.
2. In Houdini, choose **Assets → Install Asset Library…** and install the file.
3. Inside a Geometry object's SOP network, press **Tab** and search for **SVG Export**.
4. Connect the geometry to the first input.

The installation scope you select determines availability in future sessions.

## Usage

1. Prepare coplanar polygon geometry, such as outlines or text converted to polygons.
2. Connect it to **SVG Export**.
3. Enter a complete output filename ending in `.svg`. The parent folder must already exist.
4. Leave projection on **Auto**, or select **XY**, **XZ**, or **YZ**.
5. Click **Export SVG**.
6. Check Houdini's status bar, then open the file in a browser or vector editor.

Clicking Export again replaces an existing file at the same path. Recooking alone never exports.

### Parameters

| Parameter | Purpose |
| --- | --- |
| Filename | Output SVG path; supports Houdini variables such as `$HIP`; empty by default |
| Projection Plane | Auto, XY, XZ or YZ |
| Export SVG | Validate and export the current frame |

Example path:

```text
$HIP/outline.svg
```

### Scale

There is no Max Size control. The fixed scale is **1000 px per Houdini unit**.

- A 1 × 1 shape exports as 1000 × 1000 px.
- A 2 × 1 shape exports as 2000 × 1000 px.

This is a coordinate-to-pixel mapping, **not a physical millimeter scale**. Check physical dimensions in the target software before printing or cutting.

### Projection

| Plane | SVG horizontal axis | Source for SVG vertical axis |
| --- | --- | --- |
| XY | X | Y |
| XZ | X | Z |
| YZ | Y | Z |

The vertical coordinate is flipped for SVG's downward Y direction. Geometry is translated into the canvas bounds; its original absolute scene position is not retained.

## Planarity validation

All input points must lie on one plane. The check rejects insufficient points, degenerate point/line input, invalid coordinates and nonplanar geometry.

- Separate shapes can be exported together if they are coplanar.
- Parallel faces at different elevations are not coplanar.
- Manual projection does not bypass validation.
- Tolerance is `1e-6` times the bounding-box diagonal, with an absolute minimum of `1e-9`.

A tilted plane can pass validation, but Auto only recognizes axis-aligned planes. Manual projection of a tilted plane can shorten dimensions; this is not automatic unfolding.

## Internal structure

```text
Input → CHECK_PLANAR (Detail VEX) → output0
```

The VEX node only validates geometry. Its Detail attributes are available in the Geometry Spreadsheet:

| Attribute | Meaning |
| --- | --- |
| is_planar | 1 if the planarity check passes |
| planar_error | Maximum distance from the reference plane |
| planar_tolerance | Validation tolerance |
| plane_normal | Reference normal for nondegenerate input |
| check_message | Validation result or failure reason |

Export code lives in the HDA's **PythonModule**. The button calls `export_svg`, which reads the VEX result before projection and file access.

## Current limitations

- The exporter processes Polygon primitives. Unpack and convert NURBS, Bezier and other geometry first.
- Text is exported as geometry outlines, not editable font text.
- Paths use Cd fill colors, defaulting to black, with no stroke. Stroke width is fixed to 1 but has no visible effect while stroke is disabled.
- Polygons are written as separate paths. Compound paths, hole merging, material shaders and layer grouping are not implemented. Inspect letters with holes and nested outlines in the target editor.
- No camera projection, visibility solving, 3D silhouette extraction or automatic unfolding.
- SVG filling of open polylines may be unexpected; closed planar outlines are the intended input.
- Geometry units are not interpreted as meters, centimeters or millimeters.

## Troubleshooting

**Does changing the input export automatically?**  
No. Only the export button writes files.

**Why is nonplanar input rejected?**  
The guard prevents accidental flattening of 3D models. Prepare coplanar 2D geometry first.

**Why was no file created?**  
Check the `.svg` extension, whether the output folder exists, and Houdini's status-bar message.

**Why are holes filled?**  
Compound-path hole relationships are not currently handled. Correct them in a vector editor.

## Licensing

Houdini's asset license format and a source-code license are separate. Publishing an `.hdalc` does not convert it into a commercial `.hda`.

Refer to a future repository `LICENSE` for source redistribution and modification terms. This README does not select or grant an open-source license on the author's behalf.

## Local layout

- `hda/`: versioned assets, currently `svg_export_v0.2.hdalc`.
- `README.md`: Chinese documentation.
- `README.en.md`: English documentation.

Maintain future asset and documentation changes in this repository. Renaming a local file does not rename historical Release attachments.

## v0.2: Cd colors

Local asset: [hda/svg_export_v0.2.hdalc](hda/svg_export_v0.2.hdalc), displayed as SVG Export 0.2. v0.1 is preserved. The top Download link points to v0.2.

Color priority per path: Primitive Cd, Vertex Cd, Point Cd, then Detail Cd. Vertex/point RGB values are averaged over the polygon vertices; no gradients are generated. Missing or invalid Cd uses black. RGB values are clamped to 0–1 and quantized to 8-bit hex, without linear-to-sRGB conversion.

Module source: src/svg_export.py. Source edits must be synchronized to the HDA PythonModule; it is not loaded automatically.

## Export example

[View the Cd color export example](examples/svg_export_cd_example.svg). This is an actual exported SVG; download it to open in a browser or vector editor.

![Cd color export example](examples/svg_export_cd_example.svg)

## Rebuild for another Houdini license

See [AGENTS.md](AGENTS.md) for a source-based rebuild using Python and VEX in your own licensed Houdini environment, without loading the Indie binary.
