import hou


def polygon_fill(geo, prim):
    """Cd priority: primitive, vertex, point, detail; average per path."""
    import math
    values = []
    if geo.findPrimAttrib("Cd") is not None:
        values = [prim.attribValue("Cd")]
    elif geo.findVertexAttrib("Cd") is not None:
        values = [v.attribValue("Cd") for v in prim.vertices()]
    elif geo.findPointAttrib("Cd") is not None:
        values = [v.point().attribValue("Cd") for v in prim.vertices()]
    elif geo.findGlobalAttrib("Cd") is not None:
        values = [geo.attribValue("Cd")]
    if not values:
        return "#000000"
    try:
        rgb = [sum(float(v[i]) for v in values) / len(values) for i in range(3)]
        if not all(math.isfinite(c) for c in rgb):
            return "#000000"
        channels = [int(max(0.0, min(1.0, c)) * 255 + 0.5) for c in rgb]
        return "#{:02x}{:02x}{:02x}".format(*channels)
    except (TypeError, ValueError, IndexError, OverflowError):
        return "#000000"

def export_svg(asset):
    try:
        import hou, os, tempfile
        node = asset
        source = node.inputs()[0] if node.inputs() else None
        if source is None:
            raise hou.Error("Connect geometry before exporting.")
        geo = node.node("CHECK_PLANAR").geometry()
        if not geo.attribValue("is_planar"):
            raise hou.Error(geo.attribValue("check_message"))
        polys = [p for p in geo.prims() if p.type() == hou.primType.Polygon]
        if not polys:
            raise hou.Error("No polygons to export.")
        box = geo.boundingBox()
        lo = box.minvec()
        sizes = list(box.sizevec())
        plane = node.evalParm("projection")
        if isinstance(plane, int):
            plane = ("auto", "xz", "xy", "yz")[plane]
        if plane == "auto":
            spans = [0.0, 0.0, 0.0]
            for prim in polys:
                positions = [v.point().position() for v in prim.vertices()]
                if positions:
                    for axis in range(3):
                        spans[axis] = max(spans[axis], max(p[axis] for p in positions)-min(p[axis] for p in positions))
            tolerance = max(sizes) * 0.001
            candidates = [axis for axis in range(3) if spans[axis] <= tolerance and all(sizes[j] > 1e-12 for j in range(3) if j != axis)]
            if len(candidates) != 1:
                raise hou.Error("Projection is ambiguous. Choose XY, XZ or YZ manually.")
            plane = {0:"yz", 1:"xz", 2:"xy"}[candidates[0]]
        a, b = {"xz":(0,2), "xy":(0,1), "yz":(1,2)}[plane]
        if min(sizes[a], sizes[b]) <= 1e-12:
            raise hou.Error("Projected dimensions must be greater than zero.")
        scale = 1000.0
        width, height = sizes[a]*scale, sizes[b]*scale
        paths = []
        for prim in polys:
            pts = [v.point().position() for v in prim.vertices()]
            if not pts:
                continue
            coords = [((p[a]-lo[a])*scale, height-(p[b]-lo[b])*scale) for p in pts]
            d = "M " + " L ".join("{:.9g} {:.9g}".format(x,y) for x,y in coords)
            if prim.isClosed():
                d += " Z"
            paths.append('<path d="{}" fill="{}" stroke="none" stroke-width="1"/>'.format(d, polygon_fill(geo, prim)))
        filename = hou.expandString(node.evalParm("filename")).strip()
        if not filename.lower().endswith(".svg"):
            raise hou.Error("Choose an output filename ending in .svg.")
        filename = os.path.abspath(filename)
        folder = os.path.dirname(filename)
        if not os.path.isdir(folder):
            raise hou.Error("Output folder does not exist: " + folder)
        svg = '<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="{}px" height="{}px" viewBox="0 0 {} {}">\n{}\n</svg>\n'.format(width,height,width,height,"\n".join(paths))
        fd, tmp = tempfile.mkstemp(prefix=".svg_export_", suffix=".tmp", dir=folder)
        try:
            with os.fdopen(fd,"w",encoding="utf-8") as fp:
                fp.write(svg)
            os.replace(tmp, filename)
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
        node.setUserData("svg_last_export", filename)
        node.setUserData("svg_last_plane", plane)
        hou.ui.setStatusMessage("SVG exported ({}) : {}".format(plane.upper(), filename))
        
    except Exception as exc:
        asset.setUserData('svg_export_error', str(exc))
        hou.ui.setStatusMessage('SVG export stopped: ' + str(exc), severity=hou.severityType.Warning)
    
