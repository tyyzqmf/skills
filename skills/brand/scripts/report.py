"""Markdown -> on-brand MingfeiQ report as HTML (self-contained web page) and/or A4 PDF.

Used through `mq.py report`. Front matter (optional, between --- lines at the top):
  title: 企业 AI 落地路线图          (text is ink or white only; [[...]] marks no longer change colour)
  subtitle / kicker / author / date / client
  footer: short title for the running footer (defaults to title)
  toc: true                             web version only: a numbered contents list on the left of wide
                                        screens (default false; the PDF never has one)
  web: site                             web version only: a site with a left menu, one # chapter per screen
                                        and its ## sections listed under it (default page: one long page;
                                        the brand guidelines use site)

Markdown extras:
  # Heading                              numbered section (01, 02 ...; new page in PDF)
  > **结论** text                         callout box (a bold first word becomes its label)
  ```chart                               shadcn chart; fields in templates/deck/README.md
  {"chart": "bar", "categories": [...], "series": [{"name": "...", "values": [...]}]}
  ```
  ```editorial                           editorial figure (scripts/editorial.py): a big number and blocks
  {"kind": "compare", "value": "+42%", ...}  sized by the data; "source" is required, it is the caption
  ```
  <div class="stats">...</div>           stat row (see templates/report/example-report.md)
  ![说明](chart.png)                      an image on its own line: a figure card with its caption
                                         (plain text: the caption is not Markdown)

Charts and stand-alone images are numbered 图 1, 图 2 ... in reading order, in the card footer. An
image's text in ![...] is both its caption and its alt text, so an image without one stops the build.
A PNG, JPEG, GIF or WebP shows at most half its pixel width, so export at 2x (1680 px fills the card).
Every body figure shares one frame: a chart gets it in its card (card.title states the finding), and an
SVG drawn with scripts/figures.py (Figure) carries it itself, so its card drops the padding. How to draw
each kind of figure: guidelines.md, 数据可视化; samples in templates/figures/.
The cover carries the field of blocks (scripts/motif.py), the same on every report.

Build only sources you trust: HTML inside the Markdown (needed for blocks such as .stats) is
copied into the output as written, scripts included. Images must be files in the report's folder.
Pages render in Chromium with its sandbox on and no network, and may load only data: URLs, the
skill's files and the images the source links: any other file or request stops the build.
The build opens the web page and the PDF and stops when a block is wider than its column.

Token placeholders anywhere in the file, filled from tokens.json at build time:
  {{color.brand.primary}}                the value (hex in lower case)
  {{contrast:color.light.fg|#FFFFFF}}    the contrast ratio, one decimal
  {{var:color.light.bg}}                 the CSS variable, e.g. var(--mq-bg), for style="" attributes
"""
from __future__ import annotations

import html
import json
import re
import tempfile
from pathlib import Path

import markdown

import editorial
import motif
from brandlib import BRAND, load_tokens, logo_dir, token_placeholders, width
from htmlkit import chart_slot, check_overflow, fence, hl, launch, page, strip_hl, wait_for_charts

REPORT_CSS = BRAND / "templates" / "report" / "report.css"
SITE_CSS = BRAND / "templates" / "report" / "site.css"
SITE_JS = BRAND / "templates" / "report" / "site.js"
COVER_TILE_MM = 210 / 8  # one tile of the cover's field: four of them fill half the page width
TITLE_WIDTH = 56  # a chart figure's title on one line: about 28 Chinese characters fit the PDF column and the web card


def parse_front_matter(src: str) -> tuple[dict, str]:
    meta: dict[str, str] = {}
    if src.startswith("---"):
        end = src.find("\n---", 3)
        if end != -1:
            for line in src[3:end].strip().splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip().strip('"')
            src = src[end + 4:].lstrip("\n")
    return meta, src


def chart_blocks(src: str) -> tuple[str, int]:
    count = 0

    def repl(m):
        nonlocal count
        count += 1
        try:
            spec = json.loads(m.group(1))
        except json.JSONDecodeError as e:
            raise SystemExit(f"chart block {count}: not valid JSON ({e})")
        return f"\n{chart_slot(spec, where=f'chart block {count}')}\n"

    return re.sub(r"```chart\n(.*?)```", repl, src, flags=re.S), count


def editorial_blocks(src: str) -> str:
    """```editorial blocks become placeholders that number_figures turns into numbered figures."""
    count = 0

    def repl(m):
        nonlocal count
        count += 1
        where = f"editorial block {count}"
        try:
            spec = json.loads(m.group(1))
        except json.JSONDecodeError as e:
            raise SystemExit(f"{where}: not valid JSON ({e})")
        if not isinstance(spec, dict) or not str(spec.get("source", "")).strip():
            raise SystemExit(f'{where}: add "source": in a report it is the figure caption')
        editorial.shapes(spec, where)  # every check now, with the block's number in the message
        data = json.dumps(spec, ensure_ascii=False).replace("</", "<\\/")
        return f'\n<div class="mq-editorial" data-mq-editorial><script type="application/json">{data}</script></div>\n'

    return re.sub(r"```editorial\n(.*?)```", repl, src, flags=re.S)


IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}


def _local_image(ref: str, base: Path) -> str:
    """A src the report may embed: an image file inside the Markdown file's folder, as a file:// URI.

    The HTML output inlines every local file it references, so anything else (an absolute path,
    ../ out of the folder, a file:// URL, a non-image) could carry a private file into a document
    that gets shared. Those stop the build instead.
    """
    from urllib.parse import unquote, urlparse

    path = Path(unquote(urlparse(ref).path)) if ref.startswith("file:") else base / ref
    f = path.resolve()
    if f.suffix.lower() not in IMAGE_TYPES:
        raise SystemExit(f"image {ref!r}: only {', '.join(sorted(IMAGE_TYPES))} files can be embedded")
    if not f.is_relative_to(base.resolve()):
        raise SystemExit(f"image {ref!r} is outside {base.resolve()}; copy it into the report's folder")
    return f.as_uri()


def body_html(md_src: str, base: Path) -> tuple[str, bool]:
    src, n_charts = chart_blocks(editorial_blocks(md_src))
    md = markdown.Markdown(extensions=["tables", "fenced_code", "attr_list", "md_in_html", "sane_lists"])
    out = md.convert(src)
    # local images become checked file:// URIs, so page() can verify them and the HTML can embed them
    out = re.sub(r'src="(?!(?:https?|data):)([^"]+)"', lambda m: f'src="{_local_image(m.group(1), base)}"', out)
    return number_figures(out), n_charts > 0


def pixel_width(f: Path) -> int | None:
    """Width in pixels of a PNG, GIF, WebP or JPEG, read from its header; None for an SVG.

    The stored width: a photo whose EXIF turns it on its side shows as wide as it is stored tall.
    """
    if f.suffix.lower() == ".svg":
        return None
    if not f.is_file():
        raise SystemExit(f"missing {f}")
    b = f.read_bytes()
    w = _header_width(b)
    if not w:
        raise SystemExit(f"image {f.name}: can't read its size; is it a valid {f.suffix.lstrip('.').upper()} file?")
    return w


def _header_width(b: bytes) -> int | None:
    if b[:8] == b"\x89PNG\r\n\x1a\n" and b[12:16] == b"IHDR":
        return int.from_bytes(b[16:20], "big")
    if b[:6] in (b"GIF87a", b"GIF89a"):
        return int.from_bytes(b[6:8], "little")
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        if b[12:16] == b"VP8 ":
            return int.from_bytes(b[26:28], "little") & 0x3FFF
        if b[12:16] == b"VP8L":
            return (int.from_bytes(b[21:25], "little") & 0x3FFF) + 1
        if b[12:16] == b"VP8X":
            return int.from_bytes(b[24:27], "little") + 1
    if b[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(b):
            if b[i] != 0xFF or b[i + 1] == 0xFF:  # fill bytes before a marker
                i += 1
                continue
            m = b[i + 1]
            if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):  # a start-of-frame segment
                return int.from_bytes(b[i + 7:i + 9], "big")
            i += 2 if m == 0x01 or 0xD0 <= m <= 0xD7 else 2 + int.from_bytes(b[i + 2:i + 4], "big")
    return None


# a chart slot (md_in_html may spell the flag data-mq-chart="data-mq-chart"), or a paragraph of images only
_FIGURES = re.compile(
    r'<div class="mq-chart-slot" data-mq-chart(?:="[^"]*")?>\s*<script type="application/json">(?P<spec>.*?)</script>\s*</div>'
    r'|<div class="mq-editorial" data-mq-editorial(?:="[^"]*")?>\s*<script type="application/json">(?P<ed>.*?)</script>\s*</div>'
    r'|<p>(?P<imgs>(?:\s*<img [^>]*>)+)\s*</p>', re.S)
_IMG = re.compile(r"<img [^>]*>")
_ALT = re.compile(r"""\balt=(["'])(.*?)\1""", re.S)


def number_figures(body: str) -> str:
    """Charts and stand-alone images become figures numbered 图 1, 图 2 ... in reading order.

    A chart gets the number in its card footer; an image on its own line (or several, one per line) is
    wrapped in the same card frame with the number and its ![caption] below. Every image needs a
    caption, it is also the alt text: one without stops the build, wherever it sits. A bitmap is
    capped at half its pixel width, so it is never scaled up past 2x density.
    """
    from urllib.parse import unquote, urlparse

    def name(img: str) -> str:
        src = re.search(r"""\bsrc=(["'])(.*?)\1""", img)
        return Path(unquote(urlparse(src.group(2)).path)).name if src else img[:60]

    for img in _IMG.findall(body):
        alt = _ALT.search(img)
        if not alt or not alt.group(2).strip():
            raise SystemExit(f"image {name(img)}: add a caption, ![说明]({name(img)}); it is the figure caption and the alt text")
    # an image line followed straight by text becomes one paragraph and no figure: ask for the blank line
    for m in re.finditer(r"<p>\s*(<img [^>]*>)\s*(?=[^<\s])", body):
        raise SystemExit(f"image {name(m.group(1))}: leave a blank line after it, or it joins the next line's text "
                         "and is not a figure")
    n = 0

    def number() -> str:
        nonlocal n
        n += 1
        return f"图 {n}"

    def figure(img: str) -> str:
        src = re.search(r"""\bsrc=(["'])(file://.*?)\1""", img)
        f = Path(unquote(urlparse(src.group(2)).path)) if src else None
        px = pixel_width(f) if f else None
        # a figure drawn with figures.Figure carries its own canvas and title, so the card drops its padding
        head = f.read_text(encoding="utf-8")[:4000] if f is not None and f.suffix.lower() == ".svg" and f.is_file() else ""
        framed = 'data-mq-frame="1"' in head
        cap = _ALT.search(img).group(2).strip()
        if framed:  # the caption gives the source; the title inside the figure is what it shows, so alt needs both
            label = re.search(r'aria-label="([^"]*)"', head)
            if label:
                img = _ALT.sub(lambda m: f'alt="{label.group(1)}。{m.group(2).strip()}"', img, count=1)
        if px:  # shown at most half its pixel width: a 2x image fills the card, a smaller one stays sharp
            size = f"max-width: min(100%, {px / 2:g}px)"
            img = (re.sub(r'\bstyle="', f'style="{size}; ', img, count=1) if re.search(r'\bstyle="', img)
                   else img.replace("<img ", f'<img style="{size}" ', 1))
        return (f'<figure class="mq-figure{" framed" if framed else ""}"><div class="mq-figure-img">{img}</div>'
                f'<figcaption><span class="fig-no">{number()}</span>{cap}</figcaption></figure>')

    def repl(m):
        if m.group("ed") is not None:  # an editorial figure carries its own canvas: a framed card, source below
            spec = json.loads(m.group("ed").replace("<\\/", "</"))
            cap = f'来源：{html.escape(spec["source"])}' if spec.get("source") else ""
            return (f'<figure class="mq-figure framed editorial"><div class="mq-figure-img">{editorial.svg(spec)}</div>'
                    f'<figcaption><span class="fig-no">{number()}</span>{cap}</figcaption></figure>')
        if m.group("spec") is None:
            return "".join(figure(img) for img in _IMG.findall(m.group("imgs")))
        spec = json.loads(m.group("spec").replace("<\\/", "</"))
        fig = number()
        title = (spec.get("card") or {}).get("title", "")
        if not title.strip():  # in a report the card is a figure, and its title states the finding
            raise SystemExit(f'{fig}: a chart in a report needs "card": {{"title": "..."}} that states its finding')
        if width(title) > TITLE_WIDTH:
            raise SystemExit(f"{fig}: card title {title!r} is longer than one line ({TITLE_WIDTH // 2} Chinese characters)")
        data = json.dumps({**spec, "figure": fig}, ensure_ascii=False).replace("</", "<\\/")
        return f'<div class="mq-chart-slot" data-mq-chart><script type="application/json">{data}</script></div>'

    out = _FIGURES.sub(repl, body)
    if "data-mq-editorial>" in out or 'class="mq-editorial"' in out:  # a placeholder the pattern missed would vanish
        raise SystemExit("an editorial block was not turned into a figure; write it on its own, outside raw HTML")
    return out


def cover_html(meta: dict, mode: str, web: bool = False) -> str:
    """The cover: logo, titles, meta, and the field of blocks in the bottom-right corner (A4 mm or web px)."""
    art = motif.svg("field", 50 if web else COVER_TILE_MM, "br", cls="art")
    logo = logo_dir() / ("logo-on-dark.svg" if mode == "dark" else "logo.svg")
    labels = {"client": "客户", "author": "作者", "date": "日期"}
    meta_html = "<br>".join(f"<b>{labels[k]}</b>" + (f'<span class="num">{html.escape(meta[k])}</span>' if k == "date"
                                                     else html.escape(meta[k])) for k in labels if meta.get(k))
    sub = f'<div class="subtitle">{hl(meta["subtitle"])}</div>' if meta.get("subtitle") else ""
    return (
        f'<section class="cover {mode}"{' data-theme="dark"' if mode == "dark" else ""}>'
        f'<img class="logo" src="{logo.as_uri()}" alt="MingfeiQ">'
        f'<div class="titles">' + (f'<div class="kicker">{html.escape(meta["kicker"])}</div>' if meta.get("kicker") else "") +
        f'<h1>{hl(meta.get("title", "Untitled"))}</h1>{sub}</div>'
        + (f'<div class="meta">{meta_html}</div>' if meta_html else "") + f"{art}</section>"
    )


def web_page(meta: dict, body: str, cover: str, charts: bool, pdf: str | None = None) -> str:
    """Self-contained web version: cover hero, sticky header, readable column, footer.

    With `web: site` it is a site instead (site_page); `pdf` is the PDF built next to it, linked from the menu."""
    if web_mode(meta) == "site":
        return site_page(meta, body, charts, pdf)
    title = meta.get("title", "Untitled")
    header = (f'<header class="web-header"><img src="{(logo_dir() / "logo.svg").as_uri()}" alt="MingfeiQ">'
              f'<span>{html.escape(meta.get("kicker", ""))}</span></header>')
    footer = (f'<footer class="web-footer"><span>MingfeiQ</span>'
              f'<span>{html.escape(strip_hl(meta.get("footer") or title))}</span></footer>')
    hero = cover_html(meta, cover, web=True) if cover != "none" else ""
    nav = script = ""
    if wants_toc(meta):
        body, nav = contents(body)
        script = TOC_SCRIPT  # after <main>, so the headings exist when it runs
    return page(title, f"{header}{hero}{nav}<main>{body}</main>{footer}{script}", [REPORT_CSS], inline=True, charts=charts,
                body_attrs='class="mq-web"', description=meta.get("subtitle", ""))


TOC_SCRIPT = """<script>
(() => {
  const links = new Map([...document.querySelectorAll('.web-toc a')].map(a => [a.hash.slice(1), a]));
  const seen = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    links.forEach(a => a.removeAttribute('aria-current'));
    links.get(e.target.id)?.setAttribute('aria-current', 'true');
  }), { rootMargin: '0px 0px -70% 0px' });
  links.forEach((_, id) => { const h = document.getElementById(id); if (h) seen.observe(h); });
})();
</script>"""


def web_mode(meta: dict) -> str:
    mode = meta.get("web", "page")
    if mode not in ("page", "site"):
        raise SystemExit(f"front matter web: write page or site; got {mode!r}")
    return mode


def _plain_text(s: str) -> str:
    return re.sub(r"<[^>]+>", "", s).strip()


def site_page(meta: dict, body: str, charts: bool, pdf: str | None) -> str:
    """The web version as a site: a fixed left menu, one # chapter on screen at a time.

    The menu has two left edges only: numbers, the logo, the kicker and the PDF link start on one; chapter
    and section names on the other. In a chapter each ## section puts its heading in the left third and
    its text in the right two thirds, while blocks (div, figure) run across both. #chapter or
    #chapter-section in the address opens that place."""
    title = meta.get("title", "Untitled")
    parts = re.split(r"<h1(?:\s[^>]*)?>(.*?)</h1>", body, flags=re.S)
    if len(parts) < 3:
        raise SystemExit("front matter web: site, but the report has no # chapters to show")
    if parts[0].strip():
        raise SystemExit("front matter web: site: put everything under a # chapter; text before the first # has no page")
    chapters = []
    for n, (head, chunk) in enumerate(zip(parts[1::2], parts[2::2]), 1):
        lead = ""
        m = re.match(r'\s*<p class="lead">(.*?)</p>', chunk, flags=re.S)
        if m:
            lead, chunk = m.group(1), chunk[m.end():]
        bits = re.split(r"<h2(?:\s[^>]*)?>(.*?)</h2>", chunk, flags=re.S)
        secs = [(f"c{n}-{i}", h, c) for i, (h, c) in enumerate(zip(bits[1::2], bits[2::2]), 1)]
        chapters.append((f"c{n}", head, lead, bits[0], secs))
    total = len(chapters)
    menu, pages = [], []
    for k, (cid, head, lead, intro, secs) in enumerate(chapters, 1):
        subs = "".join(f'<a href="#{sid}">{_plain_text(h)}</a>' for sid, h, _ in secs)
        menu.append(f'<div class="grp" data-page="{cid}"><a class="pg" href="#{cid}"><span class="n">{k:02d}</span>'
                    f'<span class="t">{_plain_text(head)}</span></a><div class="subs">{subs}</div></div>')
        art = f'<div class="hero-art">{motif.svg("field", 60, "br", cls="art")}</div>' if k == 1 else ""
        prev_, next_ = (chapters[k - 2] if k > 1 else None), (chapters[k] if k < total else None)
        pn = "".join(
            f'<a class="{cls}" href="#{c[0]}"><small>{label}</small><b>{_plain_text(c[1])}</b></a>' if c else "<span></span>"
            for cls, label, c in (("prev", "上一章", prev_), ("next", "下一章", next_)))
        pages.append(
            f'<article class="pg-body" id="{cid}"><header class="ph{" home" if k == 1 else ""}">{art}'
            f'<p class="eyebrow">{k:02d} / {total:02d}</p><h1>{head}</h1>'
            + (f'<p class="lede">{lead}</p>' if lead else "") + "</header>"
            + (f'<div class="intro">{intro}</div>' if intro.strip() else "")
            + "".join(f'<section class="sec" id="{sid}"><h2>{h}</h2>{c}</section>' for sid, h, c in secs)
            + f'<nav class="pn" aria-label="翻页">{pn}</nav></article>')
    logo = (logo_dir() / "logo.svg").as_uri()
    foot = f'<div class="side-foot"><a href="{html.escape(pdf)}">下载 PDF</a></div>' if pdf else ""
    side = (f'<aside class="side"><a class="brand" href="#c1"><img src="{logo}" alt="MingfeiQ"></a>'
            f'<p class="ver">{html.escape(meta.get("kicker", ""))}</p>'
            f'<nav class="menu" aria-label="章节">{"".join(menu)}</nav>{foot}</aside>')
    bar = (f'<div class="topbar"><button class="menu-btn" type="button" aria-expanded="false">菜单</button>'
           f'<img src="{logo}" alt="MingfeiQ"></div>')
    script = f"<script>{SITE_JS.read_text(encoding='utf-8')}</script>"
    return page(title, f'{bar}{side}<main class="content">{"".join(pages)}</main>{script}', [REPORT_CSS, SITE_CSS],
                inline=True, charts=charts, body_attrs='class="mq-web mq-site"', description=meta.get("subtitle", ""))


def wants_toc(meta: dict) -> bool:
    toc = meta.get("toc", "false")
    if toc not in ("true", "false"):
        raise SystemExit(f"front matter toc: write true or false; got {toc!r}")
    return toc == "true"


def contents(body: str) -> tuple[str, str]:
    """Give each numbered section (h1) an id, unless it has one, and build the web version's contents list."""
    items = []

    def repl(m):
        attrs, inner = m.group(1), m.group(2)
        hid = re.search(r'\bid="([^"]+)"', attrs)
        hid = hid.group(1) if hid else f"s{len(items) + 1}"
        # the heading is already HTML: drop its tags and keep its entities as they are
        items.append((hid, re.sub(r"<[^>]+>", "", inner).strip()))
        return m.group(0) if 'id="' in attrs else f'<h1 id="{hid}"{attrs}>{inner}</h1>'

    body = re.sub(r"<h1((?:\s[^>]*)?)>(.*?)</h1>", repl, body, flags=re.S)
    if not items:
        raise SystemExit("front matter toc: true, but the report has no # sections to list")
    links = "".join(f'<a href="#{hid}"><b>{i:02d}</b>{t}</a>' for i, (hid, t) in enumerate(items, 1))
    return body, f'<nav class="web-toc" aria-label="目录">{links}</nav>'


def header_footer(meta: dict) -> tuple[str, str]:
    tokens = load_tokens()
    t = tokens["color"]
    logo_svg = (logo_dir() / "logo.svg").read_text(encoding="utf-8").strip().replace("<svg ", '<svg height="11" ', 1)
    base = (f"font-family:{tokens['font']['body']['stack']};font-size:7.5px;"
            f"color:{t['light']['muted']};width:100%;margin:0 22mm;display:flex;"
            "justify-content:space-between;align-items:center;-webkit-print-color-adjust:exact;")
    footer_title = html.escape(strip_hl(meta.get("footer") or meta.get("title", "")))
    header = (f'<div style="{base}padding-bottom:3mm;border-bottom:0.5px solid {t["light"]["border"]}">'
              f'{logo_svg}<span>{html.escape(meta.get("kicker", ""))}</span></div>')
    footer = (f'<div style="{base}"><span>{footer_title}</span>'
              f'<span style="color:{t["light"]["muted"]};font-family:{tokens["font"]["mono"]["stack"]}">'
              f'<span class="pageNumber"></span>'
              f' / <span class="totalPages"></span></span></div>')
    # Chromium draws these templates apart from the page and loads no web font in them: their Chinese is the
    # installed Noto Sans SC (setup.sh), by name
    return header, footer


def build(md_path: Path, out_base: Path, formats: set[str], cover: str = "light") -> list[Path]:
    meta, md_src = parse_front_matter(token_placeholders(md_path.read_text(encoding="utf-8")))
    wants_toc(meta), web_mode(meta)  # a bad value stops a PDF-only build too
    body, charts = body_html(md_src, md_path.parent)
    images = linked_files(body)  # the only local files the rendered pages may load, besides the skill's
    out_base.parent.mkdir(parents=True, exist_ok=True)
    written = []
    if "html" in formats:
        p = Path(f"{out_base}.html")
        pdf = f"{out_base.name}.pdf" if "pdf" in formats else None
        p.write_text(web_page(meta, body, cover, charts, pdf), encoding="utf-8")
        try:
            _check_web(p)
        except BaseException:
            p.unlink()  # a page that fails the check (or times out) is not left behind looking finished
            raise
        written.append(p)
    if "pdf" in formats:
        try:
            written.append(_pdf(meta, body, charts, cover, Path(f"{out_base}.pdf"), images))
        except BaseException:
            for p in written:  # the web page of a source the PDF build refused is not left behind either
                p.unlink(missing_ok=True)
            raise
    return written


def linked_files(body: str) -> set[Path]:
    """The local files a report body links to: body_html has checked each one is an image in its folder."""
    from urllib.parse import unquote, urlparse

    return {Path(unquote(urlparse(u).path)).resolve() for u in re.findall(r'src="(file://[^"]+)"', body)}


def _check_web(p: Path) -> None:
    """Open the web page at a desktop width; stop if a chart fails or a block sticks out of its column."""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser = launch(pw)
        pg = browser.new_page(viewport={"width": 1280, "height": 900})
        with fence(pg, files=[p])(f"{p.name} (web)"):  # the web page inlines its images: nothing else to load
            pg.goto(p.resolve().as_uri())
            wait_for_charts(pg)
            check_overflow(pg, f"{p.name} (web, 1280 px)")
        browser.close()


def _pdf(meta: dict, body: str, charts: bool, cover: str, out: Path, images: set[Path]) -> Path:
    from playwright.sync_api import sync_playwright
    from pypdf import PdfReader, PdfWriter

    header, footer = header_footer(meta)
    title = meta.get("title", "")
    with tempfile.TemporaryDirectory() as td, sync_playwright() as pw:
        tdp = Path(td)
        browser = launch(pw)
        # lay out at the printed column width (A4 210mm - 2 x 22mm margins = 166mm = 627px) so charts
        # measure the same width they will print at; print media applies the mm-based sizes
        pg = browser.new_page(viewport={"width": 627, "height": 1000})
        pg.emulate_media(media="print")
        fenced = fence(pg, tdp, files=images)

        def to_pdf(doc: str, name: str, **kw) -> Path:
            src = tdp / f"{name}.html"
            src.write_text(doc, encoding="utf-8")
            with fenced(f"{out.name} (PDF)"):
                pg.goto(src.as_uri())
                wait_for_charts(pg)
                check_overflow(pg, f"{out.name} (PDF page column)")
            dst = tdp / f"{name}.pdf"
            pg.pdf(path=str(dst), format="A4", print_background=True, **kw)
            return dst

        parts = []
        if cover != "none":
            parts.append(to_pdf(page(title, cover_html(meta, cover), [REPORT_CSS], inline=False, charts=False),
                                "cover", margin={"top": "0", "bottom": "0", "left": "0", "right": "0"}))
        parts.append(to_pdf(page(title, f"<main>{body}</main>", [REPORT_CSS], inline=False, charts=charts, static=True),
                            "body", display_header_footer=True, header_template=header, footer_template=footer,
                            margin={"top": "24mm", "bottom": "20mm", "left": "22mm", "right": "22mm"}))
        browser.close()
        w = PdfWriter()
        for p in parts:
            for pg_ in PdfReader(str(p)).pages:
                w.add_page(pg_)
        w.add_metadata({"/Title": strip_hl(title), "/Author": meta.get("author", "MingfeiQ")})
        with out.open("wb") as f:
            w.write(f)
    return out
