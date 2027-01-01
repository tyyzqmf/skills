"""Deck spec (JSON) -> HTML slides (self-contained, keyboard navigable) and 16:9 PDF.

Same spec and slide types as deck_pptx.py; see templates/deck/README.md.
"""
from __future__ import annotations

import html
import tempfile
from pathlib import Path

import editorial
import motif
from brandlib import BRAND, load_tokens, logo_dir, width
from htmlkit import chart_slot, fence, hl, launch, page, strip_hl, wait_for_charts

DECK_CSS = BRAND / "templates" / "deck" / "deck.css"
T = load_tokens()
C = T["color"]
SW, SH = T["layout"]["slide"]["size-in"]
CW = SW - 2 * T["layout"]["slide"]["margin-in"]["x"]
# Which layout of blocks each slide type carries (guidelines.md, 方块与版式): layout, tile side in inches, corner.
BLOCKS = {"cover": ("field", 1.2, "tr"), "section": ("step", 1.0, "br"), "closing": ("diagonal", 1.2, "tr")}
CARD_COLOURS = ("primary", "blue-2", "gold-1", "coral-2")  # cards' top edges, in order


def blocks(kind: str) -> tuple[list[tuple], float, float, float, float]:
    """A slide type's blocks in inches: shapes in their own box, and the box's x, y, width, height on the
    slide, pushed into its corner. deck_pptx draws the same shapes, so all three formats match."""
    name, unit, corner = BLOCKS[kind]
    items, w, h = motif.layout(name, unit, corner)
    return items, SW - w, (0 if corner == "tr" else SH - h), w, h


def blocks_svg(kind: str) -> str:
    items, x, y, w, h = blocks(kind)
    return motif.draw(items, w, h, cls="abs blocks").replace(
        "<svg ", f'<svg style="left:{x * 96:g}px;top:{y * 96:g}px;width:{w * 96:g}px;height:{h * 96:g}px" ', 1)


def stat_pt(value: str) -> float:
    """A stat's size in points: 200 for a few characters, smaller as it grows, so it fits the slide."""
    return min(T["type"]["slide-pt"]["stat"]["size"], round(CW * 72 * 0.9 / (max(width(value), 1) * 0.62)))


def _logo(dark: bool) -> str:
    return (logo_dir() / ("logo-on-dark.svg" if dark else "logo.svg")).as_uri()


class Ctx:
    def __init__(self, spec: dict):
        self.spec = spec
        self.total = len(spec["slides"])
        self.footer = spec.get("footer", "")

    def chrome(self, idx: int, dark: bool) -> str:
        right = f'<span class="meta">{html.escape(strip_hl(self.spec["title"]))}</span>' if self.spec.get("title") else "<span></span>"
        return (f'<img class="abs chrome-logo" src="{_logo(dark)}" alt="MingfeiQ">'
                f'<div class="abs chrome-page meta mono">{idx:02d} / {self.total:02d}</div>'
                f'<div class="abs chrome-foot"><span class="meta">{html.escape(self.footer)}</span>{right}</div>')

    @staticmethod
    def head(d: dict) -> str:
        k = f'<div class="k">{hl(d["kicker"])}</div>' if d.get("kicker") else ""
        return f'<div class="abs head">{k}<h2 class="title">{hl(d["title"])}</h2></div>'


def slide(cls: str, inner: str) -> str:
    dark = "dark" in cls.split()
    cls = cls.replace("dark", "").strip() + (" dark" if dark else "")
    theme = ' data-theme="dark"' if dark else ""
    return f'<section class="slide-wrap"><div class="slide {cls}"{theme}>{inner}</div></section>'


# ---------------------------------------------------------------- slide types
def s_cover(c: Ctx, d, i):
    meta = "".join(f'<span{cls}>{html.escape(x)}</span>'
                   for x, cls in ((d.get("author"), ""), (d.get("date"), ' class="mono"')) if x)
    return slide("t-cover dark", (
        blocks_svg("cover")
        + f'<img class="abs logo" src="{_logo(True)}" alt="MingfeiQ">'
        + '<div class="abs main">'
        + (f'<div class="k">{hl(d["kicker"])}</div>' if d.get("kicker") else "")
        + f'<h1 class="display">{hl(d["title"])}</h1>'
        + (f'<div class="body">{hl(d["subtitle"])}</div>' if d.get("subtitle") else "")
        + "</div>"
        + (f'<div class="abs cover-meta meta">{meta}</div>' if meta else "")
        + (f'<div class="abs panel-text meta">{html.escape(str(d["panel_text"]))}</div>' if d.get("panel_text") else "")))


def s_agenda(c: Ctx, d, i):
    items = d["items"]
    rows = -(-len(items) // (2 if len(items) > 4 else 1))
    lst = "".join(f'<div class="row"><span class="heading num">{n + 1:02d}</span><span class="heading">{hl(t)}</span></div>'
                  for n, t in enumerate(items))
    return slide("t-agenda", c.chrome(i, False) + c.head({"kicker": d.get("kicker"), "title": d.get("title", "目录")})
                 + f'<div class="abs content"><div class="list" style="grid-template-rows:repeat({rows},auto)">{lst}</div></div>')


def s_section(c: Ctx, d, i):
    return slide("t-section paper", (
        blocks_svg("section")
        + f'<img class="abs logo" src="{_logo(False)}" alt="MingfeiQ">'
        f'<div class="abs chrome-page meta mono">{i:02d} / {c.total:02d}</div>'
        f'<div class="abs num">{html.escape(str(d.get("number", f"{i:02d}")))}</div>'
        f'<h2 class="abs title ttl">{hl(d["title"])}</h2>'
        + (f'<div class="abs body sub">{hl(d["subtitle"])}</div>' if d.get("subtitle") else "")))


def s_bullets(c: Ctx, d, i):
    dark = bool(d.get("dark"))
    lis = "".join(
        f'<li><b>{hl(b["title"])}</b><span>{hl(b.get("text", ""))}</span></li>' if isinstance(b, dict) else f"<li>{hl(b)}</li>"
        for b in d["bullets"])
    note = d.get("note")
    note_html = ((f'<div class="note">' + (f'<div class="k">{html.escape(note["kicker"])}</div>' if note.get("kicker") else "")
                 + f'<p class="heading">{hl(note["text"])}</p></div>') if note else "")
    return slide("t-bullets" + (" dark" if dark else ""),
                 c.chrome(i, dark) + c.head(d) + f'<div class="abs content"><ul class="body">{lis}</ul>{note_html}</div>')


def s_cards(c: Ctx, d, i):
    cards = ""
    for n, cd in enumerate(d["cards"]):
        key = CARD_COLOURS[n % len(CARD_COLOURS)]
        col = "var(--mq-primary)" if key == "primary" else f"var(--mq-tile-{key})"  # the tokens.css variables
        # the label sits under the title as its meta line, never above it as an eyebrow
        cards += (f'<div class="card" style="--c:{col}"><h3 class="heading">{hl(cd["title"])}</h3>'
                  f'<p class="card-meta">{html.escape(str(cd.get("label", f"{n + 1:02d}")))}</p>'
                  f'<p class="small">{hl(cd.get("text", ""))}</p></div>')
    return slide("t-cards", c.chrome(i, False) + c.head(d) + f'<div class="abs content">{cards}</div>')


def s_chart(c: Ctx, d, i):
    side = d.get("takeaway")
    side_html = (f'<div class="side"><div class="stat">{html.escape(str(side["value"]))}</div>'
                 f'<h3 class="heading">{hl(side["label"])}</h3>'
                 + (f'<p class="small">{hl(side["text"])}</p>' if side.get("text") else "") + "</div>") if side else ""
    dark = bool(d.get("dark"))
    return slide("t-chart" + (" dark" if dark else ""), c.chrome(i, dark) + c.head(d)
                 + f'<div class="abs content"><div class="plot">{chart_slot(d, where=f"slide {i}")}</div>'
                 f'{side_html}</div>')


def s_table(c: Ctx, d, i):
    num = set(d.get("numeric", []))
    th = "".join(f'<th class="{"num" if n in num else ""}">{html.escape(col)}</th>' for n, col in enumerate(d["columns"]))
    rows = "".join("<tr>" + "".join(f'<td class="{"num" if n in num else ""}">{html.escape(str(v))}</td>'
                                    for n, v in enumerate(r)) + "</tr>" for r in d["rows"])
    src = f'<div class="abs caption source">来源：{html.escape(str(d["source"]))}</div>' if d.get("source") else ""
    return slide("t-table", c.chrome(i, False) + c.head(d)
                 + f'<div class="abs content"><table><thead><tr>{th}</tr></thead><tbody>{rows}</tbody></table></div>{src}')


def s_stat(c: Ctx, d, i):
    dark = d.get("dark", True)
    return slide("t-stat" + (" dark" if dark else ""), c.chrome(i, dark)
                 + (f'<div class="abs k">{hl(d["kicker"])}</div>' if d.get("kicker") else "")
                 + f'<div class="abs stat big" style="font-size:{stat_pt(str(d["value"])) * 4 / 3:g}px">'
                 f'{html.escape(str(d["value"]))}</div>'
                 + f'<h2 class="abs title lbl">{hl(d["label"])}</h2>'
                 + (f'<p class="abs body txt">{hl(d["text"])}</p>' if d.get("text") else ""))


def s_editorial(c: Ctx, d, i):
    spec = {k: v for k, v in d.items() if k != "type"}
    dark = bool(spec.get("dark"))
    # the canvas fills the slide; only the logo and the page number sit on it, the blocks reach the bottom edge
    return slide("t-editorial" + (" dark" if dark else ""), editorial.svg(spec, f"slide {i}", source=True)
                 + f'<img class="abs chrome-logo" src="{_logo(dark)}" alt="MingfeiQ">'
                 f'<div class="abs chrome-page meta mono">{i:02d} / {c.total:02d}</div>')


def s_quote(c: Ctx, d, i):
    return slide("t-quote", c.chrome(i, False) + '<div class="abs bar"></div>'
                 + f'<blockquote class="abs title q"><span>{hl(d["quote"])}</span></blockquote>'
                 + (f'<div class="abs by">{html.escape(str(d["by"]))}</div>' if d.get("by") else ""))


def s_closing(c: Ctx, d, i):
    contacts = "<br>".join(html.escape(x) for x in d.get("contacts", []))
    return slide("t-closing dark",
                 blocks_svg("closing")
                 + f'<img class="abs logo" src="{_logo(True)}" alt="MingfeiQ">'
                 f'<h2 class="abs display">{hl(d.get("title", "谢谢"))}</h2>'
                 + (f'<p class="abs body sub">{hl(d["subtitle"])}</p>' if d.get("subtitle") else "")
                 + f'<div class="abs contacts">{contacts}</div>')


TYPES = {"cover": s_cover, "agenda": s_agenda, "section": s_section, "bullets": s_bullets, "cards": s_cards,
         "chart": s_chart, "stat": s_stat, "quote": s_quote, "table": s_table, "closing": s_closing,
         "editorial": s_editorial}

SCALER = """<script>
(() => {
  const fit = () => document.querySelectorAll('.slide-wrap').forEach(f => f.style.setProperty('--k', f.clientWidth / 1280));
  addEventListener('resize', fit); fit(); new ResizeObserver(fit).observe(document.body);
  const frames = () => [...document.querySelectorAll('.slide-wrap')];
  const current = () => { const y = innerHeight / 2; return Math.max(0, frames().findIndex(f => f.getBoundingClientRect().bottom > y)); };
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  const go = (n) => { const fs = frames(); fs[Math.max(0, Math.min(fs.length - 1, n))].scrollIntoView({ block: 'center', behavior: calm.matches ? 'auto' : 'smooth' }); };
  addEventListener('keydown', (e) => {
    if (['ArrowRight', 'ArrowDown', 'PageDown', ' '].includes(e.key)) { e.preventDefault(); go(current() + 1); }
    if (['ArrowLeft', 'ArrowUp', 'PageUp'].includes(e.key)) { e.preventDefault(); go(current() - 1); }
    if (e.key === 'p' || e.key === 'f') { const i = current(); document.body.classList.toggle('present'); fit(); go(i);
      if (document.body.classList.contains('present')) document.documentElement.requestFullscreen?.(); else document.exitFullscreen?.(); }
  });
})();
</script>"""


def render_slides(spec: dict) -> tuple[str, bool]:
    c = Ctx(spec)
    out, charts = [], False
    for i, sd in enumerate(spec["slides"], start=1):
        fn = TYPES.get(sd["type"])
        if fn is None:
            raise SystemExit(f"slide {i}: unknown type {sd['type']!r}; choose from {sorted(TYPES)}")
        charts |= sd["type"] == "chart"
        out.append(fn(c, sd, i))
    return "".join(out), charts


def _description(spec: dict) -> str:
    cover = next((s for s in spec["slides"] if s["type"] == "cover"), {})
    return strip_hl(cover.get("subtitle") or spec.get("title", ""))


def build(spec: dict, out_base: Path, formats: set[str]) -> list[Path]:
    slides, charts = render_slides(spec)
    title = spec.get("title", "MingfeiQ")
    out_base.parent.mkdir(parents=True, exist_ok=True)
    written = []
    if "html" in formats:
        hint = '<p class="deck-hint">用方向键翻页，按 P 进入全屏演示</p>'
        doc = page(title, f'<div class="deck">{slides}{hint}</div>', [DECK_CSS], inline=True, charts=charts,
                   body_attrs='class="mq-deck"', description=_description(spec))
        doc = doc.replace("</body>", SCALER + "</body>")  # runs after the slides exist
        p = Path(f"{out_base}.html")
        p.write_text(doc, encoding="utf-8")
        written.append(p)
    if "pdf" in formats:
        from playwright.sync_api import sync_playwright

        doc = page(title, f'<div class="deck">{slides}</div>', [DECK_CSS], inline=False, charts=charts, static=True,
                   body_attrs='class="mq-deck"')
        p = Path(f"{out_base}.pdf")
        with tempfile.TemporaryDirectory() as td, sync_playwright() as pw:
            src = Path(td) / "deck.html"
            src.write_text(doc, encoding="utf-8")
            browser = launch(pw)
            pg = browser.new_page(viewport={"width": 1280, "height": 720})
            pg.emulate_media(media="print")
            with fence(pg, Path(td))(p.name):
                pg.goto(src.as_uri())
                wait_for_charts(pg)
            pg.pdf(path=str(p), width="1280px", height="720px", print_background=True, prefer_css_page_size=True)
            browser.close()
        written.append(p)
    return written
