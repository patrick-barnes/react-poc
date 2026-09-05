from __future__ import annotations

import json
import math
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple



# ============================================================
# Helpers
# ============================================================

def r2(x: float) -> float:
    return round(float(x), 2)


def xml_escape_attr(value: Optional[str]) -> str:
    if value is None:
        return ""
    return str(value)


def color_or_default(value: Optional[str], default: str) -> str:
    if not value or value == "none":
        return default
    return value


def almost_equal(a: float, b: float, tol: float = 1.5) -> bool:
    return abs(a - b) <= tol


def geom_key(el: Dict[str, Any], tol_round: int = 1) -> Tuple:
    return (
        el["type"],
        round(float(el["x"]), tol_round),
        round(float(el["y"]), tol_round),
        round(float(el["width"]), tol_round),
        round(float(el["height"]), tol_round),
    )




Anchor = Tuple[float, float]  # relative coordinates in [0,1] x [0,1]


def clamp01(v: float) -> float:
    return max(0.0, min(1.0, v))


def candidate_anchors_for_shape(shape: ShapeElement) -> list[Anchor]:
    # 8-point model: corners + side midpoints
    return [
        (0.0, 0.0),   # top-left
        (0.5, 0.0),   # top
        (1.0, 0.0),   # top-right
        (1.0, 0.5),   # right
        (1.0, 1.0),   # bottom-right
        (0.5, 1.0),   # bottom
        (0.0, 1.0),   # bottom-left
        (0.0, 0.5),   # left
    ]


def anchor_to_abs_point(shape: ShapeElement, anchor: Anchor) -> Tuple[float, float]:
    ax, ay = anchor
    return (
        shape.x + shape.width * ax,
        shape.y + shape.height * ay,
    )


def nearest_anchor_on_shape(shape: ShapeElement, px: float, py: float) -> Anchor:
    best_anchor = None
    best_dist = None

    for anchor in candidate_anchors_for_shape(shape):
        ax, ay = anchor_to_abs_point(shape, anchor)
        d = math.hypot(px - ax, py - ay)
        if best_dist is None or d < best_dist:
            best_dist = d
            best_anchor = anchor

    return best_anchor


def find_shape_by_id(shapes: list[ShapeElement], shape_id: Optional[str]) -> Optional[ShapeElement]:
    if not shape_id:
        return None
    for s in shapes:
        if s.id == shape_id:
            return s
    return None




# ============================================================
# Intermediate element wrappers
# ============================================================

@dataclass
class ShapeElement:
    raw: Dict[str, Any]

    @property
    def id(self) -> str:
        return self.raw["id"]

    @property
    def type(self) -> str:
        return self.raw["type"]

    @property
    def x(self) -> float:
        return float(self.raw["x"])

    @property
    def y(self) -> float:
        return float(self.raw["y"])

    @property
    def width(self) -> float:
        return float(self.raw["width"])

    @property
    def height(self) -> float:
        return float(self.raw["height"])

    @property
    def style(self) -> Dict[str, Any]:
        return self.raw.get("style", {})


@dataclass
class ConnectorElement:
    raw: Dict[str, Any]

    @property
    def id(self) -> str:
        return self.raw["id"]

    @property
    def points(self) -> List[Tuple[float, float]]:
        return [(float(x), float(y)) for x, y in self.raw.get("points", [])]

    @property
    def style(self) -> Dict[str, Any]:
        return self.raw.get("style", {})

    @property
    def bbox(self) -> Dict[str, Any]:
        return self.raw.get("bbox", {})


# ============================================================
# Deduping / merging
# ============================================================

def choose_better_shape(a: Dict[str, Any], b: Dict[str, Any]) -> Dict[str, Any]:
    """
    Prefer the version that has both fill and stroke.
    If tied, prefer filled over unfilled.
    """
    sa = a.get("style", {})
    sb = b.get("style", {})

    a_has_fill = sa.get("fill") not in (None, "", "none")
    b_has_fill = sb.get("fill") not in (None, "", "none")
    a_has_stroke = sa.get("stroke") not in (None, "", "none")
    b_has_stroke = sb.get("stroke") not in (None, "", "none")

    a_score = int(a_has_fill) + int(a_has_stroke)
    b_score = int(b_has_fill) + int(b_has_stroke)

    if b_score > a_score:
        return b
    if a_score > b_score:
        return a

    if b_has_fill and not a_has_fill:
        return b
    return a


def merge_duplicate_shapes(elements: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    out: Dict[Tuple, Dict[str, Any]] = {}
    for el in elements:
        key = geom_key(el, tol_round=1)
        if key not in out:
            out[key] = el
        else:
            out[key] = choose_better_shape(out[key], el)
    return list(out.values())


# ============================================================
# Draw.io XML generation
# ============================================================

class DrawIoBuilder:
    def __init__(self) -> None:
        self.root = ET.Element("mxfile", host="app.diagrams.net", modified="2026-04-07T00:00:00.000Z", agent="ChatGPT", version="24.7.17")
        self.diagram = ET.SubElement(self.root, "diagram", name="Page-1", id="page-1")
        self.model = ET.SubElement(
            self.diagram,
            "mxGraphModel",
            dx="1600",
            dy="900",
            grid="1",
            gridSize="10",
            guides="1",
            tooltips="1",
            connect="1",
            arrows="1",
            fold="1",
            page="1",
            pageScale="1",
            pageWidth="850",
            pageHeight="1100",
            math="0",
            shadow="0",
        )
        self.mxroot = ET.SubElement(self.model, "root")
        ET.SubElement(self.mxroot, "mxCell", id="0")
        ET.SubElement(self.mxroot, "mxCell", id="1", parent="0")

        self.next_id_num = 2

    def new_id(self, prefix: str) -> str:
        value = f"{prefix}_{self.next_id_num}"
        self.next_id_num += 1
        return value

    def add_vertex(
        self,
        *,
        value: str,
        x: float,
        y: float,
        width: float,
        height: float,
        style: str,
        cell_id: Optional[str] = None,
        parent: str = "1",
    ) -> str:
        cell_id = cell_id or self.new_id("v")
        cell = ET.SubElement(
            self.mxroot,
            "mxCell",
            {
                "id": cell_id,
                "value": value,
                "style": style,
                "vertex": "1",
                "parent": parent,
            },
        )
        ET.SubElement(
            cell,
            "mxGeometry",
            {
                "x": str(r2(x)),
                "y": str(r2(y)),
                "width": str(r2(width)),
                "height": str(r2(height)),
                "as": "geometry",
            },
        )
        return cell_id


    def add_edge(
        self,
        *,
        value: str,
        style: str,
        source: Optional[str] = None,
        target: Optional[str] = None,
        points: Optional[List[Tuple[float, float]]] = None,
        cell_id: Optional[str] = None,
        parent: str = "1",
    ) -> str:
        cell_id = cell_id or self.new_id("e")
        attrs = {
            "id": cell_id,
            "value": value,
            "style": style,
            "edge": "1",
            "parent": parent,
        }
        if source:
            attrs["source"] = source
        if target:
            attrs["target"] = target

        cell = ET.SubElement(self.mxroot, "mxCell", attrs)
        geom = ET.SubElement(cell, "mxGeometry", {"relative": "1", "as": "geometry"})

        if points:
            arr = ET.SubElement(geom, "Array", {"as": "points"})
            for x, y in points:
                ET.SubElement(arr, "mxPoint", {"x": str(r2(x)), "y": str(r2(y))})

        return cell_id


    def tostring(self) -> str:
        xml_str = ET.tostring(self.root, encoding="unicode")
        return '<?xml version="1.0" encoding="UTF-8"?>\n' + xml_str


# ============================================================
# Style mapping
# ============================================================

def rectangle_style(style: Dict[str, Any]) -> str:
    stroke = color_or_default(style.get("stroke"), "#000000")
    fill = style.get("fill")
    if not fill or fill == "none":
        fill = "none"

    stroke_width = style.get("strokeWidth", 1)

    parts = [
        "rounded=0",
        "whiteSpace=wrap",
        "html=1",
        f"strokeColor={stroke}",
        f"strokeWidth={stroke_width}",
        f"fillColor={fill}",
    ]
    return ";".join(parts) + ";"


def ellipse_style(style: Dict[str, Any]) -> str:
    stroke = color_or_default(style.get("stroke"), "#000000")
    fill = style.get("fill")
    if not fill or fill == "none":
        fill = "none"

    stroke_width = style.get("strokeWidth", 1)

    parts = [
        "ellipse",
        "whiteSpace=wrap",
        "html=1",
        f"strokeColor={stroke}",
        f"strokeWidth={stroke_width}",
        f"fillColor={fill}",
    ]
    return ";".join(parts) + ";"


def edge_style(
    style: Dict[str, Any],
    points: List[Tuple[float, float]],
    source_anchor: Optional[Anchor] = None,
    target_anchor: Optional[Anchor] = None,
) -> str:
    stroke = color_or_default(style.get("stroke"), "#000000")
    stroke_width = style.get("strokeWidth", 1)
    dasharray = style.get("dasharray")

    orthogonalish = True
    for i in range(1, len(points)):
        x1, y1 = points[i - 1]
        x2, y2 = points[i]
        if not (almost_equal(x1, x2, 1.5) or almost_equal(y1, y2, 1.5)):
            orthogonalish = False
            break

    edge_kind = "orthogonalEdgeStyle" if orthogonalish else "none"

    parts = [
        f"edgeStyle={edge_kind}",
        "rounded=0",
        "orthogonalLoop=1",
        "jettySize=auto",
        "html=1",
        "endArrow=classic",
        "endFill=1",
        f"strokeColor={stroke}",
        f"strokeWidth={stroke_width}",
    ]

    if dasharray:
        parts.append("dashed=1")

    if source_anchor is not None:
        sx, sy = source_anchor
        parts.extend([
            f"exitX={sx}",
            f"exitY={sy}",
            "exitDx=0",
            "exitDy=0",
            "exitPerimeter=0",
        ])

    if target_anchor is not None:
        tx, ty = target_anchor
        parts.extend([
            f"entryX={tx}",
            f"entryY={ty}",
            "entryDx=0",
            "entryDy=0",
            "entryPerimeter=0",
        ])

    return ";".join(parts) + ";"


def text_style() -> str:
    return ";".join([
        "text",
        "html=1",
        "strokeColor=none",
        "fillColor=none",
        "align=left",
        "verticalAlign=middle",
        "whiteSpace=wrap",
        "rounded=0",
    ]) + ";"


# ============================================================
# Connection helpers
# ============================================================

def point_in_rect(px: float, py: float, rect: ShapeElement, margin: float = 6.0) -> bool:
    return (
        rect.x - margin <= px <= rect.x + rect.width + margin
        and rect.y - margin <= py <= rect.y + rect.height + margin
    )


def nearest_shape_for_endpoint(
    px: float,
    py: float,
    shapes: List[ShapeElement],
    max_distance: float = 24.0,
) -> Optional[str]:
    best_id = None
    best_score = None

    for s in shapes:
        if point_in_rect(px, py, s, margin=max_distance):
            cx = min(max(px, s.x), s.x + s.width)
            cy = min(max(py, s.y), s.y + s.height)
            d = math.hypot(px - cx, py - cy)
            if best_score is None or d < best_score:
                best_score = d
                best_id = s.id

    return best_id


# ============================================================
# Main conversion
# ============================================================

def load_intermediate(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def convert_intermediate_to_drawio(data: Dict[str, Any]) -> str:
    elements = data.get("elements", [])

    rectangles = [e for e in elements if e.get("type") == "rectangle"]
    ellipses = [e for e in elements if e.get("type") == "ellipse_like"]
    connectors = [e for e in elements if e.get("type") == "connector"]
    text_clusters = [e for e in elements if e.get("type") == "text_cluster"]

    # Merge geometry duplicates. Your uploaded JSON clearly contains duplicated
    # rectangle geometry with separate stroke-only and fill-only versions.
    rectangles = merge_duplicate_shapes(rectangles)
    ellipses = merge_duplicate_shapes(ellipses)

    builder = DrawIoBuilder()

    shape_elements: List[ShapeElement] = []

    # Shapes
    for raw in rectangles:
        s = ShapeElement(raw)
        builder.add_vertex(
            value="",
            x=s.x,
            y=s.y,
            width=s.width,
            height=s.height,
            style=rectangle_style(s.style),
            cell_id=s.id,
        )
        shape_elements.append(s)

    for raw in ellipses:
        s = ShapeElement(raw)
        builder.add_vertex(
            value="",
            x=s.x,
            y=s.y,
            width=s.width,
            height=s.height,
            style=ellipse_style(s.style),
            cell_id=s.id,
        )
        shape_elements.append(s)

    # Optional text cluster placeholders
    # Since original text content was not recovered, emit empty labels or diagnostic names.
    # NOTE: Commenting this out for now.
    # for raw in text_clusters:
    #     s = ShapeElement(raw)
    #     builder.add_vertex(
    #         value="",
    #         x=s.x,
    #         y=s.y,
    #         width=max(8, s.width),
    #         height=max(8, s.height),
    #         style=text_style(),
    #         cell_id=s.id,
    #     )

    # Connectors
    for raw in connectors:
        c = ConnectorElement(raw)
        pts = c.points

        source = None
        target = None
        source_anchor = None
        target_anchor = None
        waypoint_pts = pts

        if len(pts) >= 2:
            source = nearest_shape_for_endpoint(pts[0][0], pts[0][1], shape_elements)
            target = nearest_shape_for_endpoint(pts[-1][0], pts[-1][1], shape_elements)

            source_shape = find_shape_by_id(shape_elements, source)
            target_shape = find_shape_by_id(shape_elements, target)

            if source_shape is not None:
                source_anchor = nearest_anchor_on_shape(source_shape, pts[0][0], pts[0][1])

            if target_shape is not None:
                target_anchor = nearest_anchor_on_shape(target_shape, pts[-1][0], pts[-1][1])

            if len(pts) > 2:
                waypoint_pts = pts[1:-1]
            else:
                waypoint_pts = []

        builder.add_edge(
            value="",
            style=edge_style(
                c.style,
                pts,
                source_anchor=source_anchor,
                target_anchor=target_anchor,
            ),
            source=source,
            target=target,
            points=waypoint_pts,
            cell_id=c.id,
        )
    
    return builder.tostring()

def main() -> None:
    if len(sys.argv) != 3:
        print("Usage: python intermediate_json_to_drawio.py <input.json> <output.drawio>")
        raise SystemExit(2)

    input_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])

    data = load_intermediate(input_path)
    xml = convert_intermediate_to_drawio(data)
    output_path.write_text(xml, encoding="utf-8")

    print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()
