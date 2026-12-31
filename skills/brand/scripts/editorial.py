"""Editorial data figures (guidelines.md, 数据可视化 › 编辑型): one big number and blocks sized by the data.

One spec, the same in a report (```editorial block) and a deck (page type "editorial"):

    {"kind": "compare", "value": "+42%", "label": "迁移后查询变快",
     "items": [{"name": "迁移前", "value": 1.0}, {"name": "迁移后", "value": 1.42}],
     "dark": true, "colour": "green-1", "source": "..."}

kind      what it draws (blocks sit on the bottom edge, packed to the right)
compare   2 or 3 blocks of one width; the last item is the one the number talks about
trend     3 to 6 steps, in time order, every step in the emphasis colour
part      a half ring on the bottom edge, 180 degrees = 100 %: "share" (0..100), "name" and "rest"
hero      the number over a data note block in the emphasis colour, "caption" written in it

Block heights and the ring's angle start at zero and follow the data; they come from the geometry here
and can't be set by hand. The canvas is paper, or ink with "dark": true. The emphasis colour defaults to
the chart's first colour on that canvas (the signature colour on paper) and "colour" takes any tile
colour; every other block is stone. A block carries one small mono tag (its name and value) in ink or
white, whichever reaches 4.5:1, and never a glyph: these figures are drawn after the blocks, not with
them. shapes() is the one geometry: svg() draws it for HTML and PDF, deck_pptx draws the same shapes
as native PowerPoint shapes. Bad specs stop the build and say where.
"""
from __future__ import annotations

import html
import math

import motif
from brandlib import contrast, load_tokens
from figures import text_width, wrap  # noqa: F401  (deck_pptx measures text with it too)

W, H = 960, 540          # the canvas: points on a 13.33 x 7.5 in slide, px in a report figure
PAD = 48                 # left edge of the number and the label
NUM, NUM_Y = 168, 196    # the number's size and baseline (compare, trend, part)
LABEL, LABEL_Y = 24, 248
TOP = 290                # blocks never rise above this line, so they stay clear of the label
TAG = 15                 # tag size, mono
ASCENT = 0.97            # baseline below a one-line text box's top, in em (Inter's ascender; PPTX places text by its top)
HERO, HERO_Y = 236, 300  # the hero number; its note block starts on the number's baseline
KINDS = ("compare", "trend", "part", "hero")
FIELDS = {"kind", "value", "label", "items", "share", "name", "rest", "caption", "dark", "colour", "source"}


def _bad(where: str, msg: str):
    raise SystemExit(f"{where}: {msg}")


def _tag_reads(fill: str) -> bool:
    ink = load_tokens()["color"]["light"]["fg"]
    return max(contrast(fill, ink), contrast(fill, "#FFFFFF")) >= 4.5


def palette(dark: bool) -> dict:
    """The canvas colours and the default emphasis: the chart's first colour on that canvas. On paper that
    is the signature colour; where a tag can't reach 4.5:1 on it (the ochre variant), the first darker step
    of the signature scale that does."""
    c = load_tokens()["color"]
    mode = c["dark"] if dark else c["light"]
    accent = (c["chart-dark"] if dark else c["chart"])[0]
    if not dark and not _tag_reads(accent):
        scale = c["primary-scale"]
        accent = next(scale[k] for k in sorted(scale, key=int) if int(k) > 500 and _tag_reads(scale[k]))
    return {"bg": c["dark"]["bg"] if dark else c["light"]["tint"], "fg": mode["fg"], "stone": c["light"]["muted"],
            "accent": accent, "ink": c["light"]["fg"]}


def _tag_colour(fill: str, where: str) -> str:
    ink = load_tokens()["color"]["light"]["fg"]
    best = max((ink, "#FFFFFF"), key=lambda t: contrast(fill, t))
    if contrast(fill, best) < 4.5:
        _bad(where, f"no tag colour reaches 4.5:1 on {fill}; choose another colour")
    return best


def _num(v, what: str, where: str) -> float:
    if not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v):
        _bad(where, f"{what} must be a number; got {v!r}")
    return float(v)


def check(spec: dict, where: str = "editorial") -> dict:
    """Stop on a spec that can't be drawn truthfully; return it with defaults filled in."""
    if not isinstance(spec, dict):
        _bad(where, f"an editorial figure is a JSON object; got {spec!r}")
    extra = set(spec) - FIELDS - {"type"}
    if extra:
        _bad(where, f"unknown field {sorted(extra)[0]!r}; fields are {', '.join(sorted(FIELDS))}")
    kind = spec.get("kind")
    if kind not in KINDS:
        _bad(where, f'"kind" must be one of {", ".join(KINDS)}; got {kind!r}')
    for f in ("value", "label") + (("caption",) if kind == "hero" else ()):
        if not isinstance(spec.get(f), str) or not spec[f].strip():
            _bad(where, f'"{f}" is required text')
    if kind in ("compare", "trend"):
        lo, hi = (2, 3) if kind == "compare" else (3, 6)
        items = spec.get("items")
        if not isinstance(items, list) or not lo <= len(items) <= hi:
            _bad(where, f'a {kind} figure needs {lo} to {hi} "items"; got {items!r}')
        for n, it in enumerate(items, 1):
            if not isinstance(it, dict) or not isinstance(it.get("name"), str) or not it["name"].strip():
                _bad(where, f'item {n} needs a "name"')
            if _num(it.get("value"), f"item {n} value", where) <= 0:
                _bad(where, f"item {n} value must be above 0, since a block's height is its value; got {it['value']}")
    if kind == "part":
        share = _num(spec.get("share"), '"share"', where)
        if not 0 < share < 100:
            _bad(where, f'"share" is a percentage above 0 and below 100; got {share}')
        for f in ("name", "rest"):
            if not isinstance(spec.get(f), str) or not spec[f].strip():
                _bad(where, f'a part figure needs "{f}", the name of each part')
    if "colour" in spec:
        motif.colour(spec["colour"])  # stops on a colour that isn't a tile colour
    dark = spec.get("dark", False)
    if not isinstance(dark, bool):
        _bad(where, f'"dark" is true or false; got {dark!r}')
    size, room = (HERO, W - PAD) if kind == "hero" else (NUM, W - 2 * PAD)
    if text_width(spec["value"], size, "display", 500) > room:
        _bad(where, f'"value" {spec["value"]!r} is too wide for the figure; shorten it (fewer characters make a bolder number)')
    if kind != "hero" and text_width(spec["label"], LABEL, "display", 500) > W - 2 * PAD:
        _bad(where, f'"label" {spec["label"]!r} is longer than one line')
    return {**spec, "dark": dark}


def _fmt(v: float, places: int = 0) -> str:
    return f"{v:.{places}f}"


def _places(*vs: float) -> int:
    """Decimal places of the most precise value, so 1 and 1.42 read as 1.00 and 1.42 (at most 6, which
    also hides float noise such as 0.30000000000000004)."""
    from decimal import Decimal

    return min(6, max(max(0, -Decimal(repr(v)).normalize().as_tuple().exponent) for v in vs))


def _text(x, y, s, size, fill, font="display", anchor="start"):
    return ("text", x, y, s, size, fill, font, anchor)


def _tagged_block(out: list, x, y, w, h, fill, tag, canvas_fg, where):
    """A block and its tag: inside when it fits, otherwise just above it in the canvas colour."""
    out.append(("rect", x, y, w, h, fill))
    if text_width(tag, TAG, "mono") > w - 28:
        _bad(where, f"the tag {tag!r} is wider than its block; shorten the name")
    if h >= 44:
        out.append(_text(x + 14, y + 28, tag, TAG, _tag_colour(fill, where), "mono"))
    else:
        out.append(_text(x + 14, y - 12, tag, TAG, canvas_fg, "mono"))


def _arc(cx, cy, ro, ri, a0, a1, fill, steps=48) -> tuple:
    """A ring segment from angle a0 to a1 (degrees, 180 = left, 0 = right, drawn above the centre)."""
    n = max(2, round(steps * abs(a0 - a1) / 180))
    outer = [(cx + ro * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy - ro * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
             for i in range(n + 1)]
    inner = [(cx + ri * math.cos(math.radians(a1 + (a0 - a1) * i / n)), cy - ri * math.sin(math.radians(a1 + (a0 - a1) * i / n)))
             for i in range(n + 1)]
    return ("poly", outer + inner, fill)


def shapes(spec: dict, where: str = "editorial", source: bool = False) -> list[tuple]:
    """The figure as rect, poly and text shapes on a W x H canvas (the canvas itself first).

    source=True writes 来源：... in the bottom-left corner (a slide); a report puts it in the caption."""
    out = _shapes(spec, where)
    s = spec
    if source and s.get("source"):
        p = palette(s.get("dark", False))
        line = f'来源：{s["source"]}'
        free = min((sh[1] for sh in out[1:] if sh[0] == "rect" and sh[2] + sh[4] >= H - 1), default=W)
        if s["kind"] == "part":
            free = min(sh[1][0][0] for sh in out if sh[0] == "poly")
        if PAD + text_width(line, TAG, "mono") > free - 24:
            _bad(where, f'"source" {s["source"]!r} runs into the blocks; shorten it')
        mode = load_tokens()["color"]["dark" if s.get("dark") else "light"]
        out.append(_text(PAD, H - 28, line, TAG, mode["muted"], "mono"))
    return out


def _shapes(spec: dict, where: str) -> list[tuple]:
    s = check(spec, where)
    p = palette(s["dark"])
    accent = motif.colour(s["colour"]) if "colour" in s else p["accent"]
    out: list[tuple] = [("rect", 0, 0, W, H, p["bg"])]
    kind = s["kind"]
    if kind == "hero":
        bw, bh = 360, H - HERO_Y
        out.append(_text(PAD - 8, HERO_Y, s["value"], HERO, p["fg"]))
        out.append(("rect", W - bw, HERO_Y, bw, bh, accent))
        ink = _tag_colour(accent, where)
        lines = wrap(s["caption"], bw - 56, 28, "display", 500)
        if len(lines) > 3:
            _bad(where, f'"caption" {s["caption"]!r} needs more than 3 lines in the note block; shorten it')
        out += [_text(W - bw + 28, HERO_Y + 52 + i * 38, ln, 28, ink) for i, ln in enumerate(lines)]
        out.append(_text(W - bw + 28, H - 28, s["label"], TAG, ink, "mono"))
        if text_width(s["label"], TAG, "mono") > bw - 56:
            _bad(where, f'"label" {s["label"]!r} is wider than the note block; shorten it')
        return out
    out.append(_text(PAD - 4, NUM_Y, s["value"], NUM, p["fg"]))
    out.append(_text(PAD, LABEL_Y, s["label"], LABEL, p["fg"]))
    room = H - TOP
    if kind in ("compare", "trend"):
        items = s["items"]
        vmax = max(it["value"] for it in items)
        dp = _places(*(it["value"] for it in items))
        bw = (200 if len(items) == 2 else 160) if kind == "compare" else (W - 320) / len(items)
        x0 = W - bw * len(items)
        for i, it in enumerate(items):
            h = room * it["value"] / vmax
            last = i == len(items) - 1
            fill = accent if kind == "trend" or last else p["stone"]
            _tagged_block(out, x0 + i * bw, H - h, bw, h, fill, f'{it["name"]} {_fmt(it["value"], dp)}', p["fg"], where)
        return out
    # part: a half ring on the bottom edge, flush right
    ro, ri = room - 20, room - 110
    cx, cy = W - 24 - ro, H
    cut = 180 - 180 * s["share"] / 100
    out.append(_arc(cx, cy, ro, ri, 180, cut, accent))
    out.append(_arc(cx, cy, ro, ri, cut, 0, p["stone"]))
    dp = _places(s["share"])
    left, right = f'{s["name"]} {_fmt(s["share"], dp)}%', f'{s["rest"]} {_fmt(100 - s["share"], dp)}%'
    out.append(_text(cx - ro, cy - ro - 14, left, TAG, p["fg"], "mono"))
    out.append(_text(cx + ro, cy - ro - 14, right, TAG, p["fg"], "mono", "end"))
    if text_width(left, TAG, "mono") + text_width(right, TAG, "mono") > 2 * ro - 24:
        _bad(where, "the two part names are too long to sit above the ring; shorten them")
    return out


FONT = {"display": "'Inter Display', 'Inter', 'Noto Sans SC', 'Noto Sans CJK SC', sans-serif",
        "mono": "'JetBrains Mono', 'Noto Sans SC', monospace"}


def svg(spec: dict, where: str = "editorial", source: bool = False) -> str:
    """The figure as a stand-alone SVG, W x H, with its number and label as the accessible name."""
    parts = []
    for sh in shapes(spec, where, source):
        if sh[0] == "rect":
            _, x, y, w, h, fill = sh
            parts.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill}"/>')
        elif sh[0] == "poly":
            pts = " ".join(f"{px:.2f},{py:.2f}" for px, py in sh[1])
            parts.append(f'<polygon points="{pts}" fill="{sh[2]}"/>')
        else:
            _, x, y, s, size, fill, font, anchor = sh
            weight = 400 if font == "mono" else 500
            track = f' letter-spacing="{-0.03 * size:.1f}"' if size >= 100 else ""
            parts.append(f'<text x="{x:.2f}" y="{y:.2f}" font-family="{html.escape(FONT[font])}" font-size="{size:g}" '
                         f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{track}>{html.escape(s)}</text>')
    label = html.escape(f'{spec["value"]} {spec["label"]}')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="{label}" data-mq-editorial="1">{"".join(parts)}</svg>')
