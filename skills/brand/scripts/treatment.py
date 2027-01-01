"""Block treatments (guidelines.md, 方块处理): pictures built from many small tiles, and the two layouts
that use them. They take the place of illustrations: article and page headers, social images, covers
on other platforms. Reports and decks keep their own block layouts (motif.py).

Every small tile is motif.tile(): one tile colour and one of the 7 glyphs other than the mark, in ink
or white, so the picture is made of the same blocks as the logo. Nothing is random: the colours follow
a smooth field cut into bands (BANDS, from the signature colour round the tile hues), the glyph follows
the cell's position, and the same arguments always give the same bytes.

kind       what it draws
texture    tiles over the whole canvas
spot       one object (OBJECTS: key, ruler, funnel, lock) built from tiles on paper
connect    (横贯) the texture, with a white bar across the middle: the logo, one line of text, two tiles
launch     (主视觉) the texture beside (wide) or above (square) a white panel with the title and the logo

Text never sits on the texture: it goes on the white bar or panel. Sizes are the export sizes of
guidelines.md: square 1280 x 1280, wide 2000 x 1125. `mq.py art` writes SVG, or PNG through Chromium
with the brand fonts embedded.
"""
from __future__ import annotations

import html
import math
import re

import motif
from brandlib import logo_dir, load_tokens
from figures import text_width, wrap

SIZES = {"square": (1280, 1280), "wide": (2000, 1125)}
KINDS = ("texture", "spot", "connect", "launch")
# the bands of the colour field, in order round the hues; the signature colour is one of them
BANDS = ["primary", "green-1", "gold-1", "coral-1", "coral-2", "violet-2", "blue-2", "blue-1"]
CELLS = 32  # tiles along the short side

# objects for spot illustrations, one per theme (guidelines.md, 方块处理): # is a tile
OBJECTS = {
    "key": [  # permissions
        "..######..............",
        ".########.............",
        "###....###............",
        "##......##############",
        "##......##############",
        "##......###....##..##.",
        "###....###.....##..##.",
        ".########.............",
        "..######..............",
    ],
    "ruler": [  # evaluation: long ticks every 6, short ones between, over a bar
        *("".join("#" if x % 6 == 0 else "." for x in range(25)) for _ in range(3)),
        "".join("#" if x % 3 == 0 else "." for x in range(25)),
        *("#" * 25 for _ in range(4)),
    ],
    "funnel": [  # filtering
        "##################",
        ".################.",
        "..##############..",
        "...############...",
        "....##########....",
        ".....########.....",
        "......######......",
        ".......####.......",
        ".......####.......",
        ".......####.......",
        "........##........",
    ],
    "lock": [  # security
        "....######....",
        "...##....##...",
        "...##....##...",
        "...##....##...",
        ".############.",
        ".############.",
        ".#####..#####.",
        ".#####..#####.",
        ".######.#####.",
        ".############.",
        ".############.",
    ],
}


OBJECT_NAMES = {"key": "钥匙", "ruler": "尺子", "funnel": "漏斗", "lock": "锁"}


def _bad(msg: str):
    raise SystemExit(f"art: {msg}")


def _field(i: int, j: int) -> float:
    """A smooth field over the cells: neighbours get close values, so colours run in bands."""
    return (math.sin(0.16 * i + 1.4 * math.sin(0.09 * j)) + 0.8 * math.cos(0.13 * j - 1.1 * math.sin(0.08 * i))
            + 0.45 * math.sin(0.05 * (i + j)))


def _bands(cols: int, rows: int, mask=None) -> dict[tuple[int, int], str]:
    """Each cell's colour: the field's values ranked and cut into len(BANDS) bands of equal area, so every
    colour, the signature one included, takes the same share of the picture."""
    cells_ = sorted(((_field(i, j), i, j) for j in range(rows) for i in range(cols) if mask is None or mask(i, j)))
    n = len(cells_)
    return {(i, j): BANDS[k * len(BANDS) // n] for k, (_, i, j) in enumerate(cells_)}


def _glyph(i: int, j: int) -> int:
    return 1 + (i * 5 + j * 3 + (i * j) % 7) % 7  # 1..7: every glyph but the mark


def cells(cols: int, rows: int, size: float, x0: float = 0, y0: float = 0, mask=None) -> list[tuple]:
    """Small tiles as ("tile", x, y, size, glyph, fill), row by row."""
    return [("tile", x0 + i * size, y0 + j * size, size, _glyph(i, j), motif.colour(key))
            for (i, j), key in sorted(_bands(cols, rows, mask).items(), key=lambda kv: (kv[0][1], kv[0][0]))]


def _draw(shapes: list[tuple], W: int, H: int, label: str, extra: str) -> str:
    """The SVG. A tile is a rect and a <use> of its glyph, defined once per glyph and colour, so a
    texture of two thousand tiles stays small; motif.tile() would give the same picture."""
    defs, parts, run = {}, [], None  # run: a row of touching tiles in one colour, drawn as one rect

    def flush():
        if run:
            x, y, w, size, fill = run
            parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{size:.1f}" fill="{fill}"/>')

    uses: list[str] = []
    for sh in shapes:
        if sh[0] != "tile":  # what came before stays under it: its tiles and their glyphs
            flush(); run = None
            parts.append("".join(uses)); uses = []
            parts.append(motif.draw([sh], W, H).split(">", 1)[1].rsplit("</svg>", 1)[0])
            continue
        _, x, y, size, glyph, fill = sh
        if run and run[4] == fill and run[1] == y and abs(run[0] + run[2] - x) < 1e-6:
            run = (run[0], y, run[2] + size, size, fill)
        else:
            flush(); run = (x, y, size, size, fill)
        ink = motif.glyph_colour(fill)
        gid = f"g{glyph}{'k' if ink != '#FFFFFF' else 'w'}{size:g}".replace(".", "_")
        if gid not in defs:
            k = size / 100
            polys = "".join(f'<polygon points="{" ".join(f"{px * k:.2f},{py * k:.2f}" for px, py in poly)}"/>'
                            for poly in motif.GLYPHS[glyph][1])
            defs[gid] = f'<g id="{gid}" fill="{ink}">{polys}</g>'
        uses.append(f'<use href="#{gid}" x="{x:.1f}" y="{y:.1f}"/>')
    flush()
    parts.append("".join(uses))  # glyphs over every tile colour
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="{html.escape(label)}"><defs>{"".join(defs.values())}</defs>{"".join(parts)}{extra}</svg>\n')


def _logo(x: float, y: float, h: float) -> str:
    src = (logo_dir() / "logo.svg").read_text(encoding="utf-8")
    vb = re.search(r'viewBox="([^"]+)"', src).group(1)
    w = h * float(vb.split()[2]) / float(vb.split()[3])
    inner = re.sub(r"^<svg[^>]*>|</svg>\s*$", "", src.strip())
    return f'<svg x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" viewBox="{vb}">{inner}</svg>', w


def _text(x, y, s, size, fill) -> str:
    fam = "'Inter Display', 'Inter', 'Noto Sans SC', 'Noto Sans CJK SC', sans-serif"
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{html.escape(fam)}" font-size="{size:g}" font-weight="500" '
            f'fill="{fill}" letter-spacing="{-0.015 * size:.2f}">{html.escape(s)}</text>')


def art(kind: str, size: str = "wide", obj: str | None = None, text: str | None = None) -> str:
    """One block treatment as a stand-alone SVG at its export size."""
    if kind not in KINDS:
        _bad(f"kind is one of {', '.join(KINDS)}; got {kind!r}")
    if size not in SIZES:
        _bad(f"size is square or wide; got {size!r}")
    if kind == "spot" and obj not in OBJECTS:
        _bad(f"a spot illustration needs an object: {', '.join(OBJECTS)}; got {obj!r}")
    if kind != "spot" and obj is not None:
        _bad("only a spot illustration takes an object")
    if kind in ("connect", "launch") and not (text and text.strip()):
        _bad(f"{kind} needs its line of text")
    if kind in ("texture", "spot") and text:
        _bad(f"text never sits on a {kind}: use connect or launch, which put it on a white bar or panel")
    c = load_tokens()["color"]
    W, H = SIZES[size]
    cell = min(W, H) / CELLS
    cols, rows = math.ceil(W / cell), math.ceil(H / cell)
    paper, ink, white = c["light"]["tint"], c["light"]["fg"], "#FFFFFF"
    extra, shapes = "", []
    if kind == "texture":
        shapes = cells(cols, rows, cell)
    elif kind == "spot":
        grid = OBJECTS[obj]
        gw, gh = len(grid[0]), len(grid)
        s = min(W * 0.72 / gw, H * 0.6 / gh)
        x0, y0 = (W - gw * s) / 2, (H - gh * s) / 2
        shapes = [("rect", 0, 0, W, H, paper)] + cells(gw, gh, s, x0, y0, lambda i, j: grid[j][i] == "#")
    elif kind == "connect":
        shapes = cells(cols, rows, cell)
        bar_h = round(H * 0.13 / cell) * cell
        y = round((H - bar_h) / 2 / cell) * cell
        pad = cell * 2
        shapes.append(("rect", pad, y, W - 2 * pad, bar_h, white))
        shapes += [("tile", W - pad - 2 * bar_h, y, bar_h, motif.CUT, motif.colour("primary")),
                   ("tile", W - pad - bar_h, y, bar_h, motif.SLANT, motif.colour("gold-1"))]
        logo, lw = _logo(pad + bar_h * 0.35, y + bar_h * 0.38, bar_h * 0.24)
        fs = bar_h * 0.32
        tx = pad + bar_h * 0.35 + lw + bar_h * 0.45
        room = W - pad - 2 * bar_h - bar_h * 0.35 - tx
        if text_width(text, fs, "display", 500) > room:
            _bad(f"the line {text!r} is too long for the bar; connect holds one short line")
        extra = logo + _text(tx, y + bar_h / 2 + fs * 0.36, text, fs, ink)
    else:  # launch
        if size == "wide":
            pw = round(W * 0.4 / cell) * cell
            shapes = [("rect", 0, 0, pw, H, white)] + cells(cols, rows, cell, pw, 0, lambda i, j: pw + i * cell < W)
            m = H * 0.08
            box_x, box_y, box_w = m, m, pw - 2 * m
            logo_y = H - m - H * 0.032
        else:
            ph = round(H * 0.42 / cell) * cell
            tex_h = H - ph
            shapes = cells(cols, round(tex_h / cell), cell) + [("rect", 0, tex_h, W, ph, white)]
            m = H * 0.06
            box_x, box_y, box_w = m, tex_h + m, W - 2 * m
            logo_y = H - m - H * 0.032
        fs = H * 0.065
        lines = wrap(text, box_w, fs, "display", 500)
        if len(lines) > 3:
            _bad(f"the title {text!r} takes {len(lines)} lines; launch holds 3")
        if box_y + fs * 1.15 * len(lines) > logo_y - H * 0.02:
            _bad(f"the title {text!r} runs into the logo; shorten it")
        logo, _ = _logo(box_x, logo_y, H * 0.032)
        extra = "".join(_text(box_x, box_y + fs * (0.9 + 1.15 * n), ln, fs, ink) for n, ln in enumerate(lines)) + logo
    label = {"texture": "方块纹理", "spot": f"方块插画：{OBJECT_NAMES.get(obj, '')}", "connect": f"横贯：{text}",
             "launch": f"主视觉：{text}"}[kind]
    return _draw(shapes, W, H, label, extra)


def with_fonts(svg: str) -> str:
    """The SVG with the brand faces its text uses embedded (subsets), so it reads the same on any machine."""
    import base64
    import tempfile
    from pathlib import Path

    from htmlkit import svg_with_fonts

    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "art.svg"
        f.write_text(svg, encoding="utf-8")
        uri = svg_with_fonts(f)
    head, data = uri.split(",", 1)
    return base64.b64decode(data).decode("utf-8") if head.endswith(";base64") else svg


def png(svg: str, out) -> None:
    """The SVG as a PNG at its own size, drawn by Chromium with the brand fonts embedded."""
    import tempfile
    from pathlib import Path

    from playwright.sync_api import sync_playwright

    from htmlkit import fence, launch, svg_with_fonts

    W, H = (int(v) for v in re.search(r'width="(\d+)" height="(\d+)"', svg).groups())
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "art.svg"
        f.write_text(svg, encoding="utf-8")
        page = Path(td) / "art.html"
        page.write_text(f'<!doctype html><html><body style="margin:0"><img src="{svg_with_fonts(f)}" width="{W}" '
                        f'height="{H}" style="display:block"></body></html>', encoding="utf-8")
        with sync_playwright() as pw:
            browser = launch(pw)
            pg = browser.new_page(viewport={"width": W, "height": H})
            with fence(pg, Path(td))("art"):
                pg.goto(page.as_uri())
                pg.evaluate("document.fonts.ready")
                pg.screenshot(path=str(out), clip={"x": 0, "y": 0, "width": W, "height": H})
            browser.close()
