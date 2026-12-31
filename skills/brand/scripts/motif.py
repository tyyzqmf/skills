"""The block system (guidelines.md, 方块与版式): 8 fixed tiles and 3 fixed layouts, drawn from tokens.

A tile is a square in a tile colour with one glyph in ink or white, whichever reads better on it. The
glyphs grow from the logo's 45° cut and use only right angles and 45° edges. A layout places tiles in a
fixed arrangement, the same in every document, so the blocks are what people learn to recognise:
  - field (拼块): a stepped triangle of 4, 3, 2 and 1 tiles hugging one corner, the mark tile at its tip.
    Covers of decks (top-right) and reports (bottom-right).
  - step (阶梯): 3 tiles from small to large on one baseline, the mark tile first. Deck section pages.
  - diagonal (对角): 2 tiles meeting corner to corner on a 45° line, like the logo's flying tail.
    Deck closing pages.
layout() is the one geometry; svg() draws it for HTML and PDF, and deck_pptx.draw_motif draws the same
shapes as native PowerPoint shapes. figures.py builds its sample illustrations from grid(), _mark() and draw().
"""
from __future__ import annotations

import re

from brandlib import MARK_BODY, MARK_TAIL, MARK_VIEW, contrast, load_tokens


def _points(path: str) -> list[tuple[float, float]]:
    """Corner points of an absolute M/H/V/L/Z path such as the logo's mark."""
    pts: list[tuple[float, float]] = []
    x = y = 0.0
    if re.search(r"[^MHVLZ0-9.\s-]", path):
        raise SystemExit(f"motif: the mark path {path!r} uses commands other than absolute M/H/V/L/Z")
    for cmd, args in re.findall(r"([MHVLZ])([^MHVLZ]*)", path):
        nums = [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", args)]
        if cmd in "ML":
            x, y = nums[0], nums[1]
        elif cmd == "H":
            x = nums[0]
        elif cmd == "V":
            y = nums[0]
        elif cmd == "Z":
            continue
        pts.append((x, y))
    return pts


BODY, TAIL = _points(MARK_BODY), _points(MARK_TAIL)

# ---------------------------------------------------------------- the 8 glyphs, in a 100 x 100 tile
_K = 64 / MARK_VIEW  # the mark tile: the logo mark in the tile's 18..82 box
_S = 64 / 3          # the steps glyph: three squares corner to corner
GLYPHS: list[tuple[str, list[list[tuple[float, float]]]]] = [
    ("标志", [[(18 + x * _K, 18 + y * _K) for x, y in BODY], [(18 + x * _K, 18 + y * _K) for x, y in TAIL]]),
    ("斜角", [[(18, 82), (82, 18), (82, 82)]]),
    ("切角", [[(18, 18), (82, 18), (82, 54), (54, 82), (18, 82)]]),
    ("对开", [[(18, 18), (50, 50), (18, 82)], [(82, 18), (50, 50), (82, 82)]]),
    ("台阶", [[(18 + i * _S, 82 - (i + 1) * _S), (18 + (i + 1) * _S, 82 - (i + 1) * _S),
              (18 + (i + 1) * _S, 82 - i * _S), (18 + i * _S, 82 - i * _S)] for i in range(3)]),
    ("半方", [[(18, 18), (82, 18), (18, 82)]]),
    ("折角", [[(18, 18), (82, 18), (82, 82), (56, 82), (56, 44), (18, 44)]]),
    ("菱形", [[(50, 18), (82, 50), (50, 82), (18, 50)]]),
]
MARK, SLANT, CUT, SPLIT, STEPS, HALF, FOLD, DIAMOND = range(8)

# ---------------------------------------------------------------- the 3 layouts
# (column, row, size in units, glyph, colour) with the field's right angle in the top-right corner.
# A colour is a key of color.tile, or "primary" for the signature colour (color.brand.primary).
FIELD = [
    (0, 0, 1, SPLIT, "violet-1"), (1, 0, 1, FOLD, "gold-1"), (2, 0, 1, SLANT, "coral-1"), (3, 0, 1, HALF, "blue-2"),
    (1, 1, 1, STEPS, "green-1"), (2, 1, 1, CUT, "primary"), (3, 1, 1, FOLD, "gold-2"),
    (2, 2, 1, HALF, "blue-1"), (3, 2, 1, DIAMOND, "coral-2"),
    (3, 3, 1, MARK, "primary"),
]
STEP = [(0, 1.6 ** 2 - 1, 1, MARK, "primary"), (1, 1.6 ** 2 - 1.6, 1.6, CUT, "gold-1"),
        (2.6, 0, 1.6 ** 2, STEPS, "blue-2")]
DIAGONAL = [(0, 0, 1, CUT, "primary"), (1, 1, 1, SLANT, "gold-1")]
LAYOUTS = {"field": (FIELD, 4, 4), "step": (STEP, 1 + 1.6 + 1.6 ** 2, 1.6 ** 2), "diagonal": (DIAGONAL, 2, 2)}


def colour(key: str) -> str:
    c = load_tokens()["color"]
    if key == "primary":
        return c["brand"]["primary"]
    if key not in c["tile"]:
        raise SystemExit(f"motif: {key!r} is not a tile colour; choose from primary, {', '.join(c['tile'])}")
    return c["tile"][key]


def glyph_colour(fill: str) -> str:
    """Ink or white on a tile, whichever has the higher contrast."""
    ink = load_tokens()["color"]["light"]["fg"]
    return ink if contrast(fill, ink) >= contrast(fill, "#FFFFFF") else "#FFFFFF"


def tile(x: float, y: float, size: float, glyph: int, fill: str) -> list[tuple]:
    """One tile with its top-left corner at (x, y)."""
    k, ink = size / 100, glyph_colour(fill)
    return [("rect", x, y, size, size, fill)] + [
        ("poly", [(x + px * k, y + py * k) for px, py in poly], ink) for poly in GLYPHS[glyph][1]]


def layout(name: str, unit: float, corner: str = "tr") -> tuple[list[tuple], float, float]:
    """A layout's shapes in its own box, and the box's width and height. `unit` is one tile's side.

    corner names the corner of the page the layout hugs: tr or br (field), br (step), tr (diagonal).
    Only the arrangement mirrors to fit the corner; tiles always stay upright."""
    if name not in LAYOUTS:
        raise SystemExit(f"motif: unknown layout {name!r}; choose from {sorted(LAYOUTS)}")
    if not unit > 0:
        raise SystemExit(f"motif: a tile must be larger than 0; got {unit}")
    if corner not in ("tr", "br"):
        raise SystemExit(f"motif: corner is tr or br; got {corner!r}")
    cells, w, h = LAYOUTS[name]
    out: list[tuple] = []
    for col, row, size, glyph, key in cells:
        y = row if corner == "tr" or name == "step" else h - row - size
        out += tile(col * unit, y * unit, size * unit, glyph, colour(key))
    return out, w * unit, h * unit


def _mark(x: float, y: float, size: float, fill: str, tail: bool = True) -> list[tuple]:
    """The logo mark with its top-left corner at (x, y); `size` is the whole mark, tail included."""
    k = size / MARK_VIEW
    out = [("poly", [(x + px * k, y + py * k) for px, py in BODY], fill)]
    if tail:
        out.append(("poly", [(x + px * k, y + py * k) for px, py in TAIL], fill))
    return out


def grid(x: float, y: float, w: float, h: float, step: float, bg: str, line: str) -> list[tuple]:
    """Grid paper: a filled box ruled every `step`, with lines 1/40 of the step wide."""
    out: list[tuple] = [("rect", x, y, w, h, bg)]
    gx = x + step
    while gx < x + w - step * 1e-3:
        out.append(("line", gx, y, gx, y + h, line, step / 40))
        gx += step
    gy = y + step
    while gy < y + h - step * 1e-3:
        out.append(("line", x, gy, x + w, gy, line, step / 40))
        gy += step
    return out


def svg(name: str, unit: float, corner: str = "tr", cls: str = "motif") -> str:
    """Inline SVG of layout(); its viewBox is the layout's box, so it scales without cropping a tile."""
    items, w, h = layout(name, unit, corner)
    return draw(items, w, h, cls)


def draw(items: list[tuple], w: float, h: float, cls: str = "motif") -> str:
    """SVG of rect/line/poly shapes in a w x h box (figures.py draws its illustrations with it too)."""
    parts = []
    for sh in items:
        if sh[0] == "rect":
            _, x, y, rw, rh, fill = sh
            parts.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{rw:.2f}" height="{rh:.2f}" fill="{fill}"/>')
        elif sh[0] == "line":
            _, x1, y1, x2, y2, stroke, lw = sh
            parts.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{stroke}" '
                         f'stroke-width="{lw:.3f}"/>')
        else:
            pts = " ".join(f"{px:.2f},{py:.2f}" for px, py in sh[1])
            parts.append(f'<polygon points="{pts}" fill="{sh[2]}"/>')
    return (f'<svg class="{cls}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" '
            f'preserveAspectRatio="xMidYMid slice" aria-hidden="true">{"".join(parts)}</svg>')
