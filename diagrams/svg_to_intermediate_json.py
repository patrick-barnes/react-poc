from __future__ import annotations

import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Tuple


# ============================================================
# Geometry models
# ============================================================

@dataclass
class Point:
    x: float
    y: float


@dataclass
class PathFeatures:
    path_id: int
    d: str
    stroke: Optional[str]
    fill: Optional[str]
    stroke_width: float
    fill_opacity: float
    stroke_dasharray: Optional[str]

    commands: List[str] = field(default_factory=list)
    points: List[Point] = field(default_factory=list)
    closed: bool = False

    segment_count: int = 0
    line_count: int = 0
    curve_count: int = 0
    horizontal_count: int = 0
    vertical_count: int = 0
    path_length_approx: float = 0.0

    min_x: float = 0.0
    min_y: float = 0.0
    max_x: float = 0.0
    max_y: float = 0.0
    width: float = 0.0
    height: float = 0.0
    bbox_area: float = 0.0

    label: str = "unknown"
    reasons: List[str] = field(default_factory=list)


@dataclass
class GlyphCluster:
    glyph_ids: List[int]
    min_x: float
    min_y: float
    max_x: float
    max_y: float

    @property
    def width(self) -> float:
        return self.max_x - self.min_x

    @property
    def height(self) -> float:
        return self.max_y - self.min_y


# ============================================================
# Path tokenizer / parser
# ============================================================

COMMAND_RE = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]")
TOKEN_RE = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]|[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?")


def tokenize_path_d(d: str) -> List[str]:
    return TOKEN_RE.findall(d)


def dist(a: Point, b: Point) -> float:
    return math.hypot(a.x - b.x, a.y - b.y)


def nearly_equal(a: float, b: float, tol: float = 1e-3) -> bool:
    return abs(a - b) <= tol


def bbox(points: List[Point]) -> Tuple[float, float, float, float]:
    if not points:
        return 0.0, 0.0, 0.0, 0.0
    xs = [p.x for p in points]
    ys = [p.y for p in points]
    return min(xs), min(ys), max(xs), max(ys)


def local_name(tag: str) -> str:
    return tag.split("}", 1)[-1]


def safe_float(value: Optional[str], default: float) -> float:
    if value is None:
        return default
    try:
        return float(value)
    except Exception:
        return default


def is_visible_path(stroke: Optional[str], fill: Optional[str], fill_opacity: float) -> bool:
    has_stroke = stroke is not None and stroke.lower() != "none"
    has_fill = fill is not None and fill.lower() != "none" and fill_opacity > 0.01
    return has_stroke or has_fill


def parse_path_geometry(d: str) -> Tuple[
    List[str], List[Point], bool, int, int, int, int, int, float
]:
    tokens = tokenize_path_d(d)
    if not tokens:
        return [], [], False, 0, 0, 0, 0, 0, 0.0

    i = 0
    cmd = None
    x = y = 0.0
    start_x = start_y = 0.0
    last_pt = Point(0.0, 0.0)

    commands: List[str] = []
    points: List[Point] = []
    closed = False

    segment_count = 0
    line_count = 0
    curve_count = 0
    horizontal_count = 0
    vertical_count = 0
    path_length_approx = 0.0

    def read_num() -> float:
        nonlocal i
        val = float(tokens[i])
        i += 1
        return val

    while i < len(tokens):
        tok = tokens[i]
        if COMMAND_RE.fullmatch(tok):
            cmd = tok
            commands.append(cmd)
            i += 1
        elif cmd is None:
            raise ValueError(f"Malformed path near: {d[:120]}")

        if cmd in ("M", "m"):
            is_rel = cmd == "m"
            first = True
            while i < len(tokens) and not COMMAND_RE.fullmatch(tokens[i]):
                nx = read_num()
                ny = read_num()
                if is_rel:
                    nx += x
                    ny += y
                x, y = nx, ny
                p = Point(x, y)
                points.append(p)
                if first:
                    start_x, start_y = x, y
                    last_pt = p
                    first = False
                else:
                    segment_count += 1
                    line_count += 1
                    path_length_approx += dist(last_pt, p)
                    if nearly_equal(last_pt.y, p.y):
                        horizontal_count += 1
                    if nearly_equal(last_pt.x, p.x):
                        vertical_count += 1
                    last_pt = p

        elif cmd in ("L", "l"):
            is_rel = cmd == "l"
            while i < len(tokens) and not COMMAND_RE.fullmatch(tokens[i]):
                nx = read_num()
                ny = read_num()
                if is_rel:
                    nx += x
                    ny += y
                p = Point(nx, ny)
                segment_count += 1
                line_count += 1
                path_length_approx += dist(last_pt, p)
                if nearly_equal(last_pt.y, p.y):
                    horizontal_count += 1
                if nearly_equal(last_pt.x, p.x):
                    vertical_count += 1
                x, y = nx, ny
                points.append(p)
                last_pt = p

        elif cmd in ("H", "h"):
            is_rel = cmd == "h"
            while i < len(tokens) and not COMMAND_RE.fullmatch(tokens[i]):
                nx = read_num()
                if is_rel:
                    nx += x
                p = Point(nx, y)
                segment_count += 1
                line_count += 1
                horizontal_count += 1
                path_length_approx += dist(last_pt, p)
                x = nx
                points.append(p)
                last_pt = p

        elif cmd in ("V", "v"):
            is_rel = cmd == "v"
            while i < len(tokens) and not COMMAND_RE.fullmatch(tokens[i]):
                ny = read_num()
                if is_rel:
                    ny += y
                p = Point(x, ny)
                segment_count += 1
                line_count += 1
                vertical_count += 1
                path_length_approx += dist(last_pt, p)
                y = ny
                points.append(p)
                last_pt = p

        elif cmd in ("C", "c"):
            is_rel = cmd == "c"
            while i < len(tokens) and not COMMAND_RE.fullmatch(tokens[i]):
                x1 = read_num(); y1 = read_num()
                x2 = read_num(); y2 = read_num()
                nx = read_num(); ny = read_num()
                if is_rel:
                    x1 += x; y1 += y
                    x2 += x; y2 += y
                    nx += x; ny += y
                p = Point(nx, ny)
                segment_count += 1
                curve_count += 1
                path_length_approx += (
                    dist(last_pt, Point(x1, y1)) +
                    dist(Point(x1, y1), Point(x2, y2)) +
                    dist(Point(x2, y2), p)
                )
                x, y = nx, ny
                points.append(p)
                last_pt = p

        elif cmd in ("Q", "q"):
            is_rel = cmd == "q"
            while i < len(tokens) and not COMMAND_RE.fullmatch(tokens[i]):
                x1 = read_num(); y1 = read_num()
                nx = read_num(); ny = read_num()
                if is_rel:
                    x1 += x; y1 += y
                    nx += x; ny += y
                p = Point(nx, ny)
                segment_count += 1
                curve_count += 1
                path_length_approx += dist(last_pt, Point(x1, y1)) + dist(Point(x1, y1), p)
                x, y = nx, ny
                points.append(p)
                last_pt = p

        elif cmd in ("S", "s"):
            is_rel = cmd == "s"
            while i < len(tokens) and not COMMAND_RE.fullmatch(tokens[i]):
                x2 = read_num(); y2 = read_num()
                nx = read_num(); ny = read_num()
                if is_rel:
                    x2 += x; y2 += y
                    nx += x; ny += y
                p = Point(nx, ny)
                segment_count += 1
                curve_count += 1
                path_length_approx += dist(last_pt, Point(x2, y2)) + dist(Point(x2, y2), p)
                x, y = nx, ny
                points.append(p)
                last_pt = p

        elif cmd in ("T", "t"):
            is_rel = cmd == "t"
            while i < len(tokens) and not COMMAND_RE.fullmatch(tokens[i]):
                nx = read_num(); ny = read_num()
                if is_rel:
                    nx += x; ny += y
                p = Point(nx, ny)
                segment_count += 1
                curve_count += 1
                path_length_approx += dist(last_pt, p)
                x, y = nx, ny
                points.append(p)
                last_pt = p

        elif cmd in ("A", "a"):
            is_rel = cmd == "a"
            while i < len(tokens) and not COMMAND_RE.fullmatch(tokens[i]):
                _rx = read_num()
                _ry = read_num()
                _rot = read_num()
                _laf = read_num()
                _sf = read_num()
                nx = read_num()
                ny = read_num()
                if is_rel:
                    nx += x; ny += y
                p = Point(nx, ny)
                segment_count += 1
                curve_count += 1
                path_length_approx += dist(last_pt, p)
                x, y = nx, ny
                points.append(p)
                last_pt = p

        elif cmd in ("Z", "z"):
            closed = True
            p = Point(start_x, start_y)
            segment_count += 1
            line_count += 1
            path_length_approx += dist(last_pt, p)
            if nearly_equal(last_pt.y, p.y):
                horizontal_count += 1
            if nearly_equal(last_pt.x, p.x):
                vertical_count += 1
            points.append(p)
            last_pt = p

        else:
            raise NotImplementedError(f"Unsupported command: {cmd}")

    return (
        commands,
        points,
        closed,
        segment_count,
        line_count,
        curve_count,
        horizontal_count,
        vertical_count,
        path_length_approx,
    )


# ============================================================
# Classification
# ============================================================

def classify_path(feat: PathFeatures) -> str:
    if not feat.points:
        feat.reasons.append("no points")
        return "unknown"

    if not is_visible_path(feat.stroke, feat.fill, feat.fill_opacity):
        feat.reasons.append("invisible/helper duplicate")
        return "unknown"

    w = feat.width
    h = feat.height
    area = feat.bbox_area

    # Rectangle: closed, straight, axis-aligned.
    if (
        feat.closed
        and feat.line_count >= 4
        and feat.curve_count == 0
        and (feat.horizontal_count + feat.vertical_count) >= 4
        and w > 5
        and h > 5
    ):
        feat.reasons.append("closed path with axis-aligned line segments")
        return "rectangle"

    # Small triangle/polygon likely arrowhead.
    if (
        feat.closed
        and feat.segment_count in {3, 4}
        and area < 2000
        and w < 80
        and h < 80
    ):
        feat.reasons.append("small closed polygon")
        return "arrowhead"

    # Ellipse-ish: closed and mostly curves.
    if (
        feat.closed
        and feat.curve_count >= 2
        and feat.line_count <= 1
        and w > 5
        and h > 5
    ):
        feat.reasons.append("closed mostly-curved path")
        return "ellipse_like"

    # Connector: open stroked path, little/no fill.
    if (
        not feat.closed
        and feat.stroke is not None
        and (feat.fill is None or feat.fill.lower() == "none" or feat.fill_opacity < 0.05)
        and feat.path_length_approx >= max(w, h) * 0.8
        and (feat.line_count + feat.curve_count) >= 1
    ):
        feat.reasons.append("open stroked path")
        return "connector"

    # Glyph-like: compact closed filled path.
    if (
        feat.closed
        and area < 15000
        and feat.segment_count >= 3
        and (
            (feat.fill is not None and feat.fill.lower() != "none" and feat.fill_opacity > 0.01)
            or (feat.stroke == "#000000" and feat.stroke_width <= 1.5)
        )
    ):
        feat.reasons.append("compact glyph-like path")
        return "text_glyph"

    feat.reasons.append("no strong match")
    return "unknown"


def dedupe_features(features: List[PathFeatures]) -> List[PathFeatures]:
    """
    Google Drawings often emits a visible stroked path and a matching invisible path.
    Keep visible entries when geometrically identical-ish duplicates exist.
    """
    by_key = {}
    for f in features:
        key = (
            f.label,
            round(f.min_x, 2), round(f.min_y, 2),
            round(f.max_x, 2), round(f.max_y, 2),
            round(f.path_length_approx, 2),
            round(f.stroke_width, 2),
        )
        current = by_key.get(key)
        if current is None:
            by_key[key] = f
            continue

        current_visible = is_visible_path(current.stroke, current.fill, current.fill_opacity)
        f_visible = is_visible_path(f.stroke, f.fill, f.fill_opacity)

        if f_visible and not current_visible:
            by_key[key] = f

    return list(by_key.values())


# ============================================================
# Text clustering
# ============================================================

def cluster_text_glyphs(features: List[PathFeatures], x_gap: float = 8.0, y_overlap_ratio: float = 0.5) -> List[GlyphCluster]:
    glyphs = [f for f in features if f.label == "text_glyph"]
    glyphs.sort(key=lambda g: (round(g.min_y / 4) * 4, g.min_x))

    clusters: List[GlyphCluster] = []

    for g in glyphs:
        matched = False
        for c in clusters:
            vertical_overlap = max(0.0, min(c.max_y, g.max_y) - max(c.min_y, g.min_y))
            min_h = max(1.0, min(c.height, g.height))
            overlap_ratio = vertical_overlap / min_h
            x_close = g.min_x <= c.max_x + x_gap and g.max_x >= c.min_x - x_gap

            if overlap_ratio >= y_overlap_ratio and x_close:
                c.glyph_ids.append(g.path_id)
                c.min_x = min(c.min_x, g.min_x)
                c.min_y = min(c.min_y, g.min_y)
                c.max_x = max(c.max_x, g.max_x)
                c.max_y = max(c.max_y, g.max_y)
                matched = True
                break

        if not matched:
            clusters.append(
                GlyphCluster(
                    glyph_ids=[g.path_id],
                    min_x=g.min_x,
                    min_y=g.min_y,
                    max_x=g.max_x,
                    max_y=g.max_y,
                )
            )

    return clusters


# ============================================================
# Extraction
# ============================================================

def extract_features(svg_file: Path) -> List[PathFeatures]:
    tree = ET.parse(svg_file)
    root = tree.getroot()

    features: List[PathFeatures] = []
    next_id = 0

    for elem in root.iter():
        if local_name(elem.tag) != "path":
            continue

        d = elem.get("d")
        if not d:
            continue

        stroke = elem.get("stroke")
        fill = elem.get("fill")
        stroke_width = safe_float(elem.get("stroke-width"), 1.0)
        fill_opacity = safe_float(elem.get("fill-opacity"), 1.0)
        stroke_dasharray = elem.get("stroke-dasharray")

        (
            commands,
            points,
            closed,
            segment_count,
            line_count,
            curve_count,
            horizontal_count,
            vertical_count,
            path_length_approx,
        ) = parse_path_geometry(d)

        min_x, min_y, max_x, max_y = bbox(points)

        feat = PathFeatures(
            path_id=next_id,
            d=d,
            stroke=stroke,
            fill=fill,
            stroke_width=stroke_width,
            fill_opacity=fill_opacity,
            stroke_dasharray=stroke_dasharray,
            commands=commands,
            points=points,
            closed=closed,
            segment_count=segment_count,
            line_count=line_count,
            curve_count=curve_count,
            horizontal_count=horizontal_count,
            vertical_count=vertical_count,
            path_length_approx=path_length_approx,
            min_x=min_x,
            min_y=min_y,
            max_x=max_x,
            max_y=max_y,
            width=max_x - min_x,
            height=max_y - min_y,
            bbox_area=(max_x - min_x) * (max_y - min_y),
        )
        feat.label = classify_path(feat)
        features.append(feat)
        next_id += 1

    return dedupe_features(features)


# ============================================================
# Convert to intermediate JSON
# ============================================================

def rectangle_to_json(f: PathFeatures) -> dict:
    return {
        "type": "rectangle",
        "id": f"path_{f.path_id}",
        "x": round(f.min_x, 2),
        "y": round(f.min_y, 2),
        "width": round(f.width, 2),
        "height": round(f.height, 2),
        "style": {
            "stroke": f.stroke,
            "strokeWidth": f.stroke_width,
            "fill": f.fill,
            "fillOpacity": f.fill_opacity,
        },
    }


def ellipse_to_json(f: PathFeatures) -> dict:
    return {
        "type": "ellipse_like",
        "id": f"path_{f.path_id}",
        "x": round(f.min_x, 2),
        "y": round(f.min_y, 2),
        "width": round(f.width, 2),
        "height": round(f.height, 2),
        "style": {
            "stroke": f.stroke,
            "strokeWidth": f.stroke_width,
            "fill": f.fill,
            "fillOpacity": f.fill_opacity,
        },
    }


def connector_to_json(f: PathFeatures) -> dict:
    pts = [[round(p.x, 2), round(p.y, 2)] for p in f.points]
    deduped_pts = []
    for p in pts:
        if not deduped_pts or deduped_pts[-1] != p:
            deduped_pts.append(p)

    return {
        "type": "connector",
        "id": f"path_{f.path_id}",
        "points": deduped_pts,
        "bbox": {
            "x": round(f.min_x, 2),
            "y": round(f.min_y, 2),
            "width": round(f.width, 2),
            "height": round(f.height, 2),
        },
        "style": {
            "stroke": f.stroke,
            "strokeWidth": f.stroke_width,
            "dasharray": f.stroke_dasharray,
        },
    }


def text_cluster_to_json(cluster_index: int, c: GlyphCluster) -> dict:
    return {
        "type": "text_cluster",
        "id": f"text_cluster_{cluster_index}",
        "x": round(c.min_x, 2),
        "y": round(c.min_y, 2),
        "width": round(c.width, 2),
        "height": round(c.height, 2),
        "glyphPathIds": [f"path_{pid}" for pid in c.glyph_ids],
        "text": None,
    }


def build_intermediate_json(svg_file: Path) -> dict:
    features = extract_features(svg_file)

    rectangles = [f for f in features if f.label == "rectangle"]
    ellipses = [f for f in features if f.label == "ellipse_like"]
    connectors = [f for f in features if f.label == "connector"]
    glyph_clusters = cluster_text_glyphs(features)

    return {
        "source": str(svg_file),
        "summary": {
            "pathCount": len(features),
            "rectangleCount": len(rectangles),
            "ellipseLikeCount": len(ellipses),
            "connectorCount": len(connectors),
            "textClusterCount": len(glyph_clusters),
        },
        "elements": (
            [rectangle_to_json(f) for f in rectangles] +
            [ellipse_to_json(f) for f in ellipses] +
            [connector_to_json(f) for f in connectors] +
            [text_cluster_to_json(i, c) for i, c in enumerate(glyph_clusters)]
        ),
    }


# ============================================================
# Main
# ============================================================

def main() -> None:
    if len(sys.argv) != 3:
        print("Usage: python svg_to_intermediate_json.py <input.svg> <output.json>")
        raise SystemExit(2)

    svg_file = Path(sys.argv[1])
    out_file = Path(sys.argv[2])

    data = build_intermediate_json(svg_file)

    out_file.write_text(json.dumps(data, indent=2), encoding="utf-8")

    print(f"Wrote {out_file}")
    print(json.dumps(data["summary"], indent=2))


if __name__ == "__main__":
    main()
