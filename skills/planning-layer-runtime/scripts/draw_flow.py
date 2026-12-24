"""Write an editable draw.io page and a matching local SVG from one grid."""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def render(data, stem):
    nodes = {}
    for key, kind, label, col, row in data["nodes"]:
        if key in nodes or key in ("0", "1") or not label.strip():
            raise ValueError(f"Invalid node: {key}")
        nodes[key] = (kind, label, 130 + col * 274, 65 + row * 160)
    width = max(x for _, _, x, _ in nodes.values()) + 130
    height = max(y for _, _, _, y in nodes.values()) + 65
    file_root = ET.Element("mxfile")
    page = ET.SubElement(file_root, "diagram", name="Flow")
    model = ET.SubElement(page, "mxGraphModel", grid="1", page="0")
    root = ET.SubElement(model, "root")
    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                     viewBox=f"0 0 {width} {height}", width=str(width), height=str(height))
    ET.SubElement(svg, "rect", width="100%", height="100%", fill="white")
    marker = ET.SubElement(svg, "marker", id="arrow", markerWidth="8", markerHeight="8",
                           refX="8", refY="4", orient="auto")
    ET.SubElement(marker, "path", d="M0 0 L8 4 L0 8Z", fill="#536680")

    def caption(x, y, label, size):
        lines = label.splitlines()
        for i, line in enumerate(lines):
            ET.SubElement(svg, "text", x=str(x), y=str(y+size/3+(i-(len(lines)-1)/2)*22),
                          style=f"text-anchor:middle;font:{size}px sans-serif;fill:#14304a;"
                                "stroke:white;stroke-width:3;paint-order:stroke").text = line

    colors = {"step": ("#eff6ff", "#3972ac"), "decision": ("#fff6dc", "#ac741b"),
              "end": ("#e4f8ef", "#19775c")}
    for key, (kind, label, x, y) in nodes.items():
        fill, stroke = colors[kind]
        shape = "rhombus;" if kind == "decision" else "rounded=1;"
        style = (shape + f"whiteSpace=wrap;html=0;fillColor={fill};strokeColor={stroke};"
                 "fontColor=#14304a;fontSize=16;strokeWidth=2;")
        cell = ET.SubElement(root, "mxCell", id=key, vertex="1", parent="1", value=label, style=style)
        ET.SubElement(cell, "mxGeometry", x=str(x-105), y=str(y-48), width="210",
                      height="96", attrib={"as": "geometry"})
        if kind == "decision":
            ET.SubElement(svg, "path", d=f"M{x} {y-48} l105 48 -105 48 -105 -48Z",
                          fill=fill, stroke=stroke, style="stroke-width:2")
        else:
            ET.SubElement(svg, "rect", x=str(x-105), y=str(y-48), width="210", height="96",
                          rx="16", fill=fill, stroke=stroke, style="stroke-width:2")
        caption(x, y, label, 16)
    for i, (a, b, label) in enumerate(data["edges"]):
        x, y = nodes[a][2:]
        u, v = nodes[b][2:]
        if (x == u) == (y == v) or f"edge-{i}" in nodes:
            raise ValueError(f"Use distinct aligned nodes and unique IDs: {a}, {b}")
        dx = 105 * ((u > x) - (u < x))
        dy = 48 * ((v > y) - (v < y))
        edge = ET.SubElement(root, "mxCell", id=f"edge-{i}", edge="1", parent="1",
                             source=a, target=b, value=label,
                             style="endArrow=block;strokeColor=#536680;strokeWidth=2;fontSize=14;")
        ET.SubElement(edge, "mxGeometry", relative="1", attrib={"as": "geometry"})
        ET.SubElement(svg, "path", d=f"M{x+dx} {y+dy} L{u-dx} {v-dy}",
                      style="stroke:#536680;stroke-width:2;marker-end:url(#arrow)")
        caption((x+u)/2 + (0 if dx else 10+7*len(label)), (y+v)/2-(10 if dx else 0), label, 14)
    if any(Path(str(stem)+s).exists() for s in (".drawio", ".svg")):
        raise FileExistsError("Choose a new flow revision")
    for suffix, tree in [(".drawio", file_root), (".svg", svg)]:
        with Path(str(stem)+suffix).open("xb") as output:
            ET.ElementTree(tree).write(output, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    render(json.load(sys.stdin.buffer), sys.argv[1])
