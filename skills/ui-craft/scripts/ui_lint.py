#!/usr/bin/env python3
"""UI lint: finds the code-visible tells of AI-generated product UI.

  python3 ui_lint.py PATH [PATH...]     files or folders

Reads .html .htm .css .scss .less .jsx .tsx .js .ts .mjs .vue .svelte .astro; skips node_modules, dist,
build and minified files. Interface text is taken from HTML text and attributes, JSX text and string
literals, so emoji in a code comment are not reported.

FAIL  fix it.
WARN  fix it, or keep it on purpose and say why.
A line containing `ui-lint-ignore` is skipped (for text that really is emoji, such as a reaction picker).
Exit 1 when any FAIL.
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path

EXTS = {".html", ".htm", ".css", ".scss", ".less", ".jsx", ".tsx", ".js", ".ts", ".mjs", ".vue", ".svelte", ".astro"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", ".output", "coverage", "out"}
HTML_EXTS = {".html", ".htm", ".vue", ".svelte", ".astro"}
CODE_EXTS = {".jsx", ".tsx", ".js", ".ts", ".mjs", ".vue", ".svelte", ".astro"}

# Emoji and pictographs; plain text marks such as ✓ ✕ → stay allowed.
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-⛿✀-✒✙-➿⭐⭕⌚⌛⏩-⏳‼⁉️]")
CJK = re.compile(r"[一-鿿]")
FILLER_ZH = ["赋能", "一站式", "全链路", "全方位", "智能洞察", "数智化", "无缝", "极致", "颠覆", "革命性", "重塑", "引领",
             "助力", "尽在掌握", "全面掌控", "一键开启", "元气满满", "继续加油", "爆火"]
FILLER_EN = ["AI-powered", "AI-driven", "AI-generated", "empower", "empowering", "all-in-one", "holistic", "synergy",
             "seamless", "seamlessly", "supercharge", "unlock", "next-gen", "cutting-edge", "revolutionary", "game-changing",
             "effortless", "comprehensive insights"]
FILLER = re.compile("|".join([re.escape(w) for w in FILLER_ZH] + [r"AI\s*(?:驱动|智能|生成)"]
                             + [r"\b" + re.escape(w) + r"\b" for w in FILLER_EN]), re.I)
CJK_FONTS = re.compile(r"PingFang|Hiragino Sans GB|Microsoft YaHei|微软雅黑|Noto Sans (?:SC|CJK)|Source Han Sans|思源黑体|"
                       r"HarmonyOS Sans|MiSans|Alibaba PuHuiTi|阿里巴巴普惠体|Heiti|黑体", re.I)
MODAL_WORDS = re.compile(r"modal|dialog|drawer|sheet|toast|弹窗|抽屉", re.I)
# Chinese next to a Latin letter or digit, except dates, counts and units written without a space by convention.
CJK_LATIN = re.compile(r"(?![年月])[一-鿿][A-Za-z0-9]|[A-Za-z0-9](?![年月日号时分秒万亿])[一-鿿]")


@dataclass
class Text:
    line: int
    text: str


@dataclass
class Finding:
    level: str
    rule: str
    path: Path
    line: int
    note: str


MESSAGES = {
    "emoji": "emoji in interface text: use a line icon, a dot, or nothing",
    "transition-all": "`transition: all` also animates layout properties; list them (transform, opacity)",
    "ease-in": "`ease-in` starts slowly, exactly when the user is watching; use ease-out for enter and exit",
    "scale-0": "entering from scale(0) looks like it comes from nowhere; start at scale(0.95) with opacity 0",
    "exclaim": "exclamation mark in interface text: state the fact calmly",
    "filler": "filler word: replace it with the fact it stands for, or delete it",
    "caps-heading": "ALL-CAPS heading: use sentence case; uppercase only for tiny labels",
    "radius": "radius over 24px on a rectangle: cards 8-16px, pills only on small chips",
    "gradient": "decorative gradient background or text: use a flat neutral surface unless the brand defines it",
    "duration": "UI animation over 300ms: aim for 150-250ms (modals, drawers, sheets, toasts may go to 500ms)",
    "tabular-nums": "numbers shown but no `tabular-nums` in this file: add it to changing and columned numbers (ignore if a shared stylesheet sets it)",
    "cjk-tracking": "negative letter-spacing on a page with Chinese text: glyphs collide; tighten Latin display text only",
    "cjk-font": "font stack without a Chinese family: add PingFang SC, Microsoft YaHei, Noto Sans SC after the Latin font",
    "cjk-line-height": "body line-height under 1.6 on a page with Chinese text: use 1.6-1.75",
    "cjk-space": "Chinese next to a Latin letter or digit without a space: write 共 3 个, 使用 Lucide",
}
LEVEL = {r: "FAIL" for r in ("emoji", "transition-all", "ease-in", "scale-0")}


# ------------------------------------------------------------------ text extraction
class _HTMLText(HTMLParser):
    ATTRS = {"placeholder", "title", "alt", "aria-label", "label"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.out: list[Text] = []
        self.scripts: list[tuple[int, str]] = []
        self.headings: list[Text] = []
        self._skip = 0
        self._heading: list | None = None
        self._script_line = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
            if tag == "script":
                self._script_line = self.getpos()[0]
        if re.fullmatch(r"h[1-6]", tag):
            self._heading = [self.getpos()[0], ""]
        for k, v in attrs:
            if k in self.ATTRS and v:
                self.out.append(Text(self.getpos()[0], v))

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self._skip = max(0, self._skip - 1)
        if re.fullmatch(r"h[1-6]", tag) and self._heading:
            self.headings.append(Text(self._heading[0], self._heading[1].strip()))
            self._heading = None

    def handle_data(self, data):
        if self._skip:
            if self.lasttag == "script":
                self.scripts.append((self._script_line, data))
            return
        if data.strip():
            self.out.append(Text(self.getpos()[0], data))
        if self._heading is not None:
            self._heading[1] += data


STRING = re.compile(r"""(["'`])((?:\\.|(?!\1)[^\\\n])*)\1""")
JSX_TEXT = re.compile(r">([^<>{}=;]*[^\s<>{}=;][^<>{}=;]*)<")
JSX_HEADING = re.compile(r"<h[1-6][^>]*>([^<{]+)</h[1-6]>")


def _blank(m: re.Match) -> str:
    return re.sub(r"[^\n]", " ", m.group())


def strip_comments(src: str, ext: str) -> str:
    """The source with comments blanked out, keeping line numbers, so rules quoted in a comment don't count."""
    out = re.sub(r"/\*.*?\*/", _blank, src, flags=re.S)
    if ext in HTML_EXTS:
        out = re.sub(r"<!--.*?-->", _blank, out, flags=re.S)
    if ext in CODE_EXTS or ext in (".scss", ".less", ".html", ".htm"):
        out = re.sub(r"(?<![:\"'`\\])//[^\n]*", _blank, out)
    return out


def _line_at(src: str, pos: int, base: int = 1) -> int:
    return src.count("\n", 0, pos) + base


def code_text(src: str, base: int = 1) -> list[Text]:
    """String literals and JSX text in JS-like source, with line numbers."""
    no_comments = strip_comments(src, ".ts")
    out = [Text(_line_at(no_comments, m.start(), base), m.group(2)) for m in STRING.finditer(no_comments)]
    out += [Text(_line_at(no_comments, m.start(), base), m.group(1)) for m in JSX_TEXT.finditer(no_comments)]
    return out


def interface_text(path: Path, src: str) -> tuple[list[Text], list[Text]]:
    """(texts, headings) the user would read."""
    texts: list[Text] = []
    headings: list[Text] = []
    ext = path.suffix.lower()
    if ext in HTML_EXTS:
        p = _HTMLText()
        p.feed(src)
        texts += p.out
        headings += p.headings
        for line, script in p.scripts:
            texts += code_text(script, line)
    elif ext in CODE_EXTS:
        texts += code_text(src)
        headings += [Text(_line_at(src, m.start()), m.group(1).strip()) for m in JSX_HEADING.finditer(src)]
    return texts, headings


# ------------------------------------------------------------------ checks
def _exclaims(text: str) -> bool:
    if "！" in text:
        return True
    for tok in text.split():
        if re.fullmatch(r"[a-z0-9:\[\]\-_/.]+!", tok):  # a Tailwind important class such as font-bold!
            continue
        if re.search(r"[A-Za-z一-鿿)]!+$", tok):
            return True
    return False


def lint_file(path: Path) -> list[Finding]:
    src = path.read_text(encoding="utf-8", errors="replace")
    lines = src.splitlines()
    ignored = {i + 1 for i, line in enumerate(lines) if "ui-lint-ignore" in line}
    found: list[Finding] = []

    def add(rule: str, line: int, note: str = "") -> None:
        if line not in ignored:
            found.append(Finding(LEVEL.get(rule, "WARN"), rule, path, line, note))

    texts, headings = interface_text(path, src)
    has_cjk = any(CJK.search(t.text) for t in texts)
    code = strip_comments(src, path.suffix.lower())

    for t in texts:
        if m := EMOJI.search(t.text):
            add("emoji", t.line, t.text[max(0, m.start() - 1):m.end()] if m.group() == "\ufe0f" else m.group())
        if _exclaims(t.text):
            add("exclaim", t.line, t.text.strip()[:30])
        if m := FILLER.search(t.text):
            add("filler", t.line, m.group())
        if m := CJK_LATIN.search(t.text):
            add("cjk-space", t.line, m.group())
    for h in headings:
        letters = re.sub(r"[^A-Za-z]", "", h.text)
        if len(letters) >= 4 and letters.isupper():
            add("caps-heading", h.line, h.text[:30])

    for i, line in enumerate(code.splitlines(), 1):
        if re.search(r"transition(?:-property)?\s*:\s*all\b|\btransition-all\b", line):
            add("transition-all", i)
        if re.search(r"(?<![\w-])ease-in(?![\w-])|\beaseIn\b", line):
            add("ease-in", i)
        if re.search(r"scale\(\s*0\s*(?:,\s*0\s*)?\)|(?<![\w-])scale-0(?![\w.-])|\bscale\s*:\s*0(?![.\d])", line):
            add("scale-0", i)
        for m in re.finditer(r"border-radius\s*:\s*(\d+)px|rounded-\[(\d+)px\]", line):
            px = int(m.group(1) or m.group(2))
            if 24 < px < 999:
                add("radius", i, f"{px}px")
        if re.search(r"(?<![\w-])rounded-4xl(?![\w-])", line):
            add("radius", i, "rounded-4xl")
        if (re.search(r"background[\w-]*\s*:[^;]*(?:linear|radial|conic)-gradient\(", line)
                or re.search(r"\bbg-(?:gradient-to-[trbl]{1,2}|linear-to-[trbl]{1,2}|radial|conic)\b", line)):
            add("gradient", i)
        if not MODAL_WORDS.search(line) and "infinite" not in line:  # spinners and marquees run long on purpose
            for ms in _durations(line):
                if ms > 300:
                    add("duration", i, f"{ms:g}ms")
                    break
        if has_cjk and re.search(r"letter-spacing\s*:\s*-|\btracking-(?:tight|tighter)\b|tracking-\[-", line):
            add("cjk-tracking", i)

    if has_cjk:
        decl = re.search(r"font-family\s*:|--font-sans\s*:|fontFamily\s*:", code)
        if decl and not CJK_FONTS.search(code):
            add("cjk-font", _line_at(code, decl.start()))
        if (m := re.search(r"\bbody\s*\{[^}]*?line-height\s*:\s*([\d.]+)\s*[;}]", code)) and float(m.group(1)) < 1.6:
            add("cjk-line-height", _line_at(code, m.start(1)), m.group(1))

    if "tabular-nums" not in code and "tnum" not in code:
        for t in texts:
            if re.search(r"\d{1,3}(?:,\d{3})+|\d%|[¥$€£]\s?\d", t.text):
                add("tabular-nums", t.line, t.text.strip()[:30])
                break
    return found


def _durations(line: str) -> list[float]:
    """Durations in ms from CSS transition/animation declarations, Tailwind duration-N and JS `duration:`."""
    out: list[float] = []
    if m := re.search(r"(?:transition|animation)(?:-duration)?\s*:([^;]*)", line):
        for n, unit in re.findall(r"(?<![\w.])(\d*\.?\d+)(ms|s)\b", m.group(1)):
            out.append(float(n) * (1000 if unit == "s" else 1))
    out += [float(n) for n in re.findall(r"(?<![\w-])duration-(\d+)\b", line)]
    for n in re.findall(r"\bduration\s*:\s*(\d*\.?\d+)\b", line):
        v = float(n)
        out.append(v * 1000 if v < 10 else v)  # Motion and GSAP take seconds; larger values are ms
    return out


# ------------------------------------------------------------------ cli
def iter_files(paths: list[str]):
    for p in map(Path, paths):
        if p.is_dir():
            for f in sorted(p.rglob("*")):
                if (f.is_file() and f.suffix.lower() in EXTS and ".min." not in f.name
                        and not SKIP_DIRS & set(f.relative_to(p).parts)):
                    yield f
        elif p.is_file():
            yield p
        else:
            print(f"ui_lint: no such file: {p}", file=sys.stderr)


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if argv else 2
    files = list(iter_files(argv))
    findings = [f for path in files for f in lint_file(path)]
    groups: dict[tuple[str, str, Path], list[Finding]] = {}
    for f in findings:
        groups.setdefault((f.level, f.rule, f.path), []).append(f)
    for (level, rule, path), fs in sorted(groups.items(), key=lambda g: (g[0][0] != "FAIL", str(g[0][2]), g[0][1])):
        where = ", ".join(str(f.line) for f in fs[:6]) + (f" (+{len(fs) - 6} more)" if len(fs) > 6 else "")
        notes = "; ".join(dict.fromkeys(f.note for f in fs if f.note))
        print(f"{level} {rule:<16} {path}:{where}")
        print(f"     {MESSAGES[rule]}" + (f"  [{notes[:80]}]" if notes else ""))
    fails = sum(1 for f in findings if f.level == "FAIL")
    print(f"ui_lint: {fails} FAIL, {len(findings) - fails} WARN in {len(files)} files")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
