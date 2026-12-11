# Default instance name; preserve explicitly supplied custom names.
import re
node = kwargs["node"]
if re.fullmatch(r"svg_export\d*", node.name()):
    base = "svg_export_v0.2"
    name = base
    index = 1
    while node.parent().node(name) not in (None, node):
        name = base + "_" + str(index)
        index += 1
    node.setName(name)
