#!/usr/bin/env python3
"""UI lint: finds the code-visible tells of AI-generated product UI.

  python3 ui_lint.py PATH [PATH...]     files or folders

Reads .html .htm .css .scss .less .jsx .tsx .js .ts .mjs .vue .svelte .astro; in folders it skips
node_modules, build output and minified files. Comments are ignored. Interface text is taken from HTML
text and attributes, JSX text and string literals. The Chinese-typography rules apply to every file
of a run once any file in it shows Chinese text, so a shared stylesheet is checked too.

FAIL  fix it.
WARN  fix it, or keep it on purpose and say why.
A line containing `ui-lint-ignore` is skipped (for text that really is emoji, such as a reaction picker).
Exit 1 when any FAIL, 2 when a path is missing or no file was found.
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path

EXTS = {".html", ".htm", ".css", ".scss", ".less", ".jsx", ".tsx", ".js", ".ts", ".mjs", ".vue", ".svelte", ".astro"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", "out", "coverage", ".next", ".nuxt", ".output", ".svelte-kit",
             ".astro", ".turbo", ".vercel", ".cache", "storybook-static"}
HTML_EXTS = {".html", ".htm", ".vue", ".svelte", ".astro"}
JS_EXTS = {".jsx", ".tsx", ".js", ".ts", ".mjs"}

# Characters that render as emoji by default, plus any character followed by the emoji selector U+FE0F.
# Text symbols such as ★ ☰ ⚠ ✓ ➜ stay allowed unless they carry U+FE0F.
EMOJI_BMP = "⌚⌛⏩⏪⏫⏬⏰⏳◽◾☔☕♈♉♊♋♌♍♎♏♐♑♒♓♿⚓⚡⚪⚫⚽⚾⛄⛅⛎⛔⛪⛲⛳⛵⛺⛽✅✊✋✨❌❎❓❔❕❗➕➖➗➰➿⬛⬜⭐⭕"
EMOJI = re.compile(f"[\U0001F000-\U0001FAFF{EMOJI_BMP}]|\\S\ufe0f")
CJK = re.compile(r"[一-鿿]")
FILLER_ZH = ["赋能", "一站式", "全链路", "全方位", "智能洞察", "数智化", "无缝", "极致", "颠覆", "革命性", "重塑", "引领",
             "助力", "尽在掌握", "全面掌控", "一键开启", "元气满满", "继续加油", "爆火"]
FILLER_EN = ["AI-powered", "AI-driven", "AI-generated", "empower", "empowering", "all-in-one", "holistic", "synergy",
             "seamless", "seamlessly", "supercharge", "next-gen", "cutting-edge", "revolutionary", "game-changing",
             "effortless", "comprehensive insights"]
FILLER = re.compile("|".join([re.escape(w) for w in FILLER_ZH] + [r"AI\s*(?:驱动|智能|生成)"]
                             + [r"\b" + re.escape(w) + r"\b" for w in FILLER_EN]), re.I)
CJK_FONTS = re.compile(r"PingFang|Hiragino|Microsoft YaHei|微软雅黑|Noto (?:Sans|Serif) (?:SC|TC|CJK)|Source Han|思源|"
                       r"HarmonyOS Sans|MiSans|Alibaba PuHuiTi|阿里巴巴普惠体|Heiti|黑体|Songti|SimSun|宋体|LXGW|霞鹜", re.I)
MODAL_WORDS = re.compile(r"modal|dialog|drawer|sheet|toast|弹窗|抽屉", re.I)
MOTION_WORDS = re.compile(r"transition|animate|animation|motion|spring|tween|gsap|easing|keyframes", re.I)
# Chinese next to a Latin letter or digit. Dates, counts and fixed words (K线, T恤, B站) are written without a space.
CJK_LATIN = re.compile(r"(?![年月])[一-鿿][A-Za-z0-9]|[A-Za-z0-9](?![年月日号时分秒万亿])[一-鿿]")
FIXED_WORDS = re.compile(r"[KTAUBXQCN][线恤股盘站光版位次]|[AB]股")


@dataclass
class Text:
    line: int
    text: str
    markup: bool  # True for HTML/JSX text and attributes, False for string literals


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
    "radius": "radius of 20px or more on a rectangle: cards 8-16px, full rounding only on small chips",
    "gradient": "decorative gradient background or text: use a flat neutral surface unless the brand defines it",
    "duration": "animation too long: UI 300ms at most; modals, drawers, sheets and toasts 500ms at most",
    "tabular-nums": "numbers shown but no `tabular-nums` in this file: add it to changing and columned numbers (ignore if a shared stylesheet sets it)",
    "cjk-tracking": "negative letter-spacing where Chinese text is shown: glyphs collide; tighten Latin display text only",
    "cjk-font": "font stack without a Chinese family: add PingFang SC, Microsoft YaHei, Noto Sans SC after the Latin font",
    "cjk-line-height": "page line-height under 1.6 where Chinese text is shown: use 1.6-1.75 for body text",
    "cjk-space": "Chinese next to a Latin letter or digit without a space: write 共 3 个, 使用 Lucide",
}
LEVEL = {r: "FAIL" for r in ("emoji", "transition-all", "ease-in", "scale-0")}


# ------------------------------------------------------------------ comments
def _closes_on_line(src: str, i: int) -> bool:
    """Whether the quote at `i` has a closing partner before the end of its line."""
    j = i + 1
    while j < len(src) and src[j] != "\n":
        if src[j] == "\\":
            j += 2
            continue
        if src[j] == src[i]:
            return True
        j += 1
    return False


def strip_comments(src: str, ext: str) -> str:
    """The source with comments replaced by spaces, keeping line numbers. Quoted strings are left alone,
    so `"*/*"`, `"a // b"` and `url(//cdn…)` survive."""
    html = ext in HTML_EXTS
    line_comments = ext not in (".css",)
    out = list(src)
    n, i, quote = len(src), 0, ""

    def blank(a: int, b: int) -> None:
        for k in range(a, b):
            if out[k] != "\n":
                out[k] = " "

    while i < n:
        c = src[i]
        if quote:
            if c == "\\":
                i += 2
                continue
            if c == quote or (c == "\n" and quote != "`"):
                quote = ""
            i += 1
            continue
        if html and src.startswith("<!--", i):
            j = src.find("-->", i + 4)
            j = n if j < 0 else j + 3
        elif src.startswith("/*", i):
            j = src.find("*/", i + 2)
            j = n if j < 0 else j + 2
        elif line_comments and src.startswith("//", i) and (i == 0 or src[i - 1] not in ":(\\"):
            j = src.find("\n", i)
            j = n if j < 0 else j
        else:
            if c in "\"'" and not (html and c == "'") and _closes_on_line(src, i):
                quote = c  # an apostrophe or quote with no partner on its line is just text
            elif c == "`" and re.search(r"(?:[=(,:\[{?+]|\breturn)\s*$", src[max(0, i - 40):i]):
                quote = c
            i += 1
            continue
        blank(i, j)
        i = j
    return "".join(out)


# ------------------------------------------------------------------ text extraction
def _line_at(src: str, pos: int, base: int = 1) -> int:
    return src.count("\n", 0, pos) + base


def _first_char_line(src: str, start: int, text: str, base: int = 1) -> int:
    """Line of the first non-space character of `text`, which starts at `start` in `src`."""
    lead = len(text) - len(text.lstrip())
    return _line_at(src, start + lead, base)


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
        tag_text = self.get_starttag_text() or ""
        for k, v in attrs:
            if k in self.ATTRS and v:
                at = tag_text.find(v)
                line = self.getpos()[0] + (tag_text.count("\n", 0, at) if at >= 0 else 0)
                self.out.append(Text(line, v, True))

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self._skip = max(0, self._skip - 1)
        if re.fullmatch(r"h[1-6]", tag) and self._heading:
            self.headings.append(Text(self._heading[0], self._heading[1].strip(), True))
            self._heading = None

    def handle_data(self, data):
        if self._skip:
            if self.lasttag == "script":
                self.scripts.append((self._script_line, data))
            return
        if data.strip():
            lead = data[: len(data) - len(data.lstrip())]
            self.out.append(Text(self.getpos()[0] + lead.count("\n"), data, True))
        if self._heading is not None:
            self._heading[1] += data


STRING = re.compile(r"""(["'`])((?:\\.|(?!\1)[^\\\n])*)\1""")
JSX_TEXT = re.compile(r">([^<>]+)<")
JSX_HEADING = re.compile(r"<h[1-6][^>]*>([^<]+)</h[1-6]>")
EXPR = re.compile(r"\{[^{}]*\}")


def _jsx_text(raw: str) -> str | None:
    """JSX text with `{expressions}` removed, or None when the span is code (generics, comparisons)."""
    text, prev = raw, None
    while prev != text:  # innermost first, so {fmt(n, { cur })} goes too
        prev, text = text, EXPR.sub("x", text)  # a stand-in word, so "{name}!" still ends a word
    if not text.strip() or re.search(r"[={}]|&&|\|\|", text):
        return None
    return text


def code_text(code: str, base: int = 1, jsx: bool = False) -> list[Text]:
    """String literals, and JSX text when `jsx`, from comment-stripped JS-like source."""
    out = [Text(_line_at(code, m.start(), base), m.group(2), False) for m in STRING.finditer(code)]
    if jsx:
        for m in JSX_TEXT.finditer(code):
            if (t := _jsx_text(m.group(1))) is not None:
                out.append(Text(_first_char_line(code, m.start(1), m.group(1), base), t, True))
    return out


def interface_text(path: Path, code: str) -> tuple[list[Text], list[Text]]:
    """(texts, headings) the user would read, from comment-stripped source."""
    ext = path.suffix.lower()
    texts: list[Text] = []
    headings: list[Text] = []
    if ext == ".astro" and (fm := re.match(r"---\n.*?\n---", code, re.S)):
        texts += code_text(fm.group())
        code = re.sub(r"[^\n]", " ", fm.group()) + code[fm.end():]
    if ext in HTML_EXTS:
        p = _HTMLText()
        p.feed(code)
        p.close()
        texts += p.out
        headings += p.headings
        for line, script in p.scripts:
            texts += code_text(script, line)
    elif ext in JS_EXTS:
        texts += code_text(code, jsx=ext in (".jsx", ".tsx", ".js"))
        for m in JSX_HEADING.finditer(code):
            if (t := _jsx_text(m.group(1))) is not None:
                headings.append(Text(_line_at(code, m.start()), t.strip(), True))
    return texts, headings


# ------------------------------------------------------------------ checks
def _exclaims(text: str) -> bool:
    if "！" in text:
        return True
    for tok in text.split():
        if re.fullmatch(r"[^\sA-Z]*[-:\[][^\sA-Z]*!", tok):  # a Tailwind important class such as rounded-lg! or md:p-4!
            continue
        if re.search(r"[A-Za-z一-鿿)]!+$", tok):
            return True
    return False


def _px(value: str, unit: str) -> float:
    return float(value) * (16 if unit == "rem" else 1)


def _durations(line: str, window: str) -> list[float]:
    """Durations in ms on one line: the first time of each CSS transition/animation item, Tailwind
    duration-N and duration-[Nms], and JS `duration:` when the surrounding lines are about motion."""
    out: list[float] = []
    if m := re.search(r"(?:transition|animation)(?:-duration)?\s*:([^;]*)", line):
        for part in m.group(1).split(","):
            if t := re.search(r"(?<![\w.])(\d*\.?\d+)(ms|s)\b", part):
                out.append(float(t.group(1)) * (1000 if t.group(2) == "s" else 1))
    out += [float(n) for n in re.findall(r"(?<![\w-])duration-(\d+)\b", line)]
    out += [float(n) * (1000 if u == "s" else 1) for n, u in re.findall(r"(?<![\w-])duration-\[(\d*\.?\d+)(ms|s)\]", line)]
    if MOTION_WORDS.search(window):
        for n in re.findall(r"\bduration\s*:\s*(\d*\.?\d+)\b", line):
            v = float(n)
            out.append(v * 1000 if v < 10 else v)  # Motion and GSAP take seconds; larger values are ms
    return out


def chinese_shown(path: Path) -> bool:
    src = path.read_text(encoding="utf-8", errors="replace")
    texts, _ = interface_text(path, strip_comments(src, path.suffix.lower()))
    return any(CJK.search(t.text) for t in texts)


def lint_file(path: Path, has_cjk: bool | None = None) -> list[Finding]:
    """Findings for one file. `has_cjk` says whether Chinese text is shown anywhere in the run;
    None means decide from this file alone."""
    src = path.read_text(encoding="utf-8", errors="replace")
    code = strip_comments(src, path.suffix.lower())
    lines = code.splitlines()
    ignored = {i + 1 for i, line in enumerate(src.splitlines()) if "ui-lint-ignore" in line}
    found: list[Finding] = []
    seen: set[tuple[str, int]] = set()

    def add(rule: str, line: int, note: str = "") -> None:
        if line not in ignored and (rule, line) not in seen:
            seen.add((rule, line))
            found.append(Finding(LEVEL.get(rule, "WARN"), rule, path, line, note))

    texts, headings = interface_text(path, code)
    if has_cjk is None:
        has_cjk = any(CJK.search(t.text) for t in texts)

    for t in texts:
        if m := EMOJI.search(t.text):
            add("emoji", t.line, m.group())
        if _exclaims(t.text):
            add("exclaim", t.line, t.text.strip()[:30])
        if m := FILLER.search(t.text):
            add("filler", t.line, m.group())
        for m in CJK_LATIN.finditer(t.text):
            pair = m.group() if CJK.match(m.group()[1]) else t.text[m.start() + 1:m.end() + 1]
            if not FIXED_WORDS.fullmatch(pair):
                add("cjk-space", t.line, m.group())
                break
    for h in headings:
        words = re.findall(r"[A-Za-z]+", h.text)
        letters = "".join(words)
        if len(letters) >= 4 and letters.isupper() and any(len(w) > 3 for w in words):  # API / SDK is fine
            add("caps-heading", h.line, h.text[:30])

    selector = ""
    for i, line in enumerate(lines, 1):
        if "{" in line:
            selector = line
        if re.search(r"transition(?:-property)?\s*:\s*all\b|\btransition-all\b", line):
            add("transition-all", i)
        if re.search(r"(?<![\w-])ease-in(?![\w-])|\beaseIn\b", line):
            add("ease-in", i)
        if re.search(r"scale\(\s*0\s*(?:,\s*0\s*)?\)|(?<![\w-])scale-0(?![\w.-])|\bscale\s*:\s*0(?![.\d])", line):
            add("scale-0", i)
        radii = []
        if m := re.search(r"border(?:-[a-z]+)*-radius\s*:([^;}]*)", line):
            radii += [_px(v, u) for v, u in re.findall(r"(\d*\.?\d+)(px|rem)", m.group(1))]
        radii += [_px(v, u) for v, u in re.findall(r"\brounded(?:-[trblse]{1,2})?-\[(\d*\.?\d+)(px|rem)\]", line)]
        radii += [24.0 if s == "3xl" else 32.0
                  for s in re.findall(r"(?<![\w-])rounded(?:-[trblse]{1,2})?-(3xl|4xl)(?![\w-])", line)]
        if big := [r for r in radii if 20 <= r < 999]:
            add("radius", i, f"{max(big):g}px")
        if (re.search(r"background[\w-]*\s*:[^;]*(?:linear|radial|conic)-gradient\(", line)
                or re.search(r"\bbg-(?:gradient-to-[trbl]{1,2}|linear-to-[trbl]{1,2}|radial|conic)\b", line)):
            add("gradient", i)
        if "infinite" not in line:  # spinners and marquees run long on purpose
            limit = 500 if MODAL_WORDS.search(selector + line) else 300
            window = "\n".join(lines[max(0, i - 6):i])
            if long := [ms for ms in _durations(line, window) if ms > limit]:
                add("duration", i, f"{max(long):g}ms")
        if has_cjk and re.search(r"letter-spacing\s*:\s*-|\btracking-(?:tight|tighter)\b|tracking-\[-", line):
            add("cjk-tracking", i)

    if has_cjk:
        decl = re.search(r"font-family\s*:|--font-sans\s*:|fontFamily\s*:", code)
        if decl and not CJK_FONTS.search(code):
            add("cjk-font", _line_at(code, decl.start()))
        page = r"(?:^|[\s,}>])(?:html|body|:root)\s*\{[^}]*?line-height\s*:\s*(\d*\.?\d+)\s*(?:!important)?\s*[;}]"
        if (m := re.search(page, code)) and float(m.group(1)) < 1.6:
            add("cjk-line-height", _line_at(code, m.start(1)), m.group(1))

    if "tabular-nums" not in code and "tnum" not in code:
        for t in texts:
            if t.markup and re.search(r"\d{1,3}(?:,\d{3})+|\d%|[¥$€£]\s?\d", t.text):
                add("tabular-nums", t.line, t.text.strip()[:30])
                break
    return found


# ------------------------------------------------------------------ cli
def iter_files(paths: list[str], missing: list[str] | None = None):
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
            if missing is not None:
                missing.append(str(p))


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if argv else 2
    missing: list[str] = []
    files = list(iter_files(argv, missing))
    run_cjk = any(chinese_shown(f) for f in files)
    findings = [f for path in files for f in lint_file(path, run_cjk)]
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
    if missing or not files:
        return 2
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
