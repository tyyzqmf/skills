# Chinese and mixed Chinese-English typography

Most UI guidance, and most AI defaults, are written for Latin text. Copied onto Chinese they make the screen look crowded and heavy: the most-liked complaint under a popular "de-AI your UI" video was exactly that the same rules look clean in English and cramped in Chinese. The causes are specific, and so are the fixes.

## Why Chinese looks crowded with Latin values

| Latin habit copied over | What it does to Chinese | Fix |
|---|---|---|
| `line-height: 1.2–1.5` on body text | Han glyphs fill the whole em square; Latin lowercase leaves air above and below. The same line-height leaves Chinese lines touching. | Body 1.6–1.75, headings 1.3–1.4 |
| `letter-spacing: -0.02em` on headings | Glyphs collide; strokes of neighbouring characters merge. | `0` on Chinese. Tighten only Latin display text. |
| Same font size as the English design | A 14px Chinese line is visually denser than a 14px English one. | Keep 14px as the body minimum, 12px only for auxiliary labels; build hierarchy from weight and colour, not just size. |
| `font-weight: 700` everywhere for emphasis | Chinese bold strokes are thick; a screen of bold Chinese is a black wall. | One bold level (600 or 700) for headings and key numbers, 400 for the rest. |
| English-SaaS density (32px table rows, 8px card padding) | Chinese labels are shorter in characters but heavier in ink. | Table rows ≥ 40px, card padding ≥ 16px. |
| Uppercase small labels (`OVERVIEW`) | Chinese has no case; translated, the label loses its only styling. | Small muted text, no letter-spacing. |

## Font stack

Put the Latin face first and let Chinese fall through to a Chinese system font:

```css
:root {
  --font-sans: "Inter", "Geist", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans SC",
    "Source Han Sans SC", system-ui, -apple-system, sans-serif;
}
```

- **Why Latin first:** every Chinese font contains Latin letters and digits, usually less refined than a dedicated Latin face. With the Chinese font first, the numbers and English words render in it. With the Latin font first, the browser uses it for what it covers and falls back per character for Chinese.
- **Chinese families before `system-ui`.** `system-ui` follows the system language: on a Japanese Windows it is Yu Gothic UI, and on Linux often a Japanese CJK font, which then draws the Chinese text with Japanese glyph shapes. Put `<html lang="zh-CN">` on the page for the same reason.
- Keep the project's Latin font if it has one; only make sure a Chinese family follows it. A stack with no Chinese family leaves the choice to the browser, which on some systems is a serif (Song) face.
- **Don't ship a full Chinese web font.** A complete Chinese font is several megabytes. Use system fonts, or a service that splits the font by `unicode-range` (Google Fonts does this for Noto Sans SC), or subset the font to the characters you use.
- **Weights:** PingFang SC has six weights, but Microsoft YaHei (the Windows fallback) has only Light, Regular and Bold, so `font-weight: 500` renders as Regular and 600 as Bold on Windows. Build hierarchy from 400 and one bold level.
- **No italics.** Chinese fonts have no italic; the browser slants the glyphs, which looks broken. Emphasise with weight or colour.

## Sizes, leading, measure

| Text | Size | Line-height | Weight |
|---|---|---|---|
| Page title | 20–24px | 1.3–1.4 | 600 |
| Card title | 15–16px | 1.4 | 600 |
| Body, table cell | 14px | 1.6–1.75 (single-line cells 1.5) | 400 |
| Auxiliary label | 12px | 1.5 | 400, tertiary colour |
| KPI number | 28–36px, Latin face | 1.1–1.2 | 600, `tabular-nums` |

- **Measure:** one Chinese character is about 1em wide, so cap paragraphs at about 35–40 characters a line: `max-width: 38em`. Latin text is capped near 65 characters (`max-width: 65ch`).
- **Headings:** `text-wrap: balance` keeps a two-line title from leaving one character alone on the second line. For paragraphs, `text-wrap: pretty` reduces lone last characters where supported and is harmless elsewhere.
- A number and its unit, or a short name, should not split across lines: wrap them in `white-space: nowrap` or join with `&nbsp;`.

## Mixed Chinese and Latin text

- **Space between Chinese and Latin letters or digits:** `共 3 个项目`, `使用 Lucide 图标`, `提升 38%`, `3 天前`. No space between a number and `%` or `°`.
- CSS `text-autospace: normal` adds this spacing automatically (Baseline 2025). Browsers currently ship `no-autospace` as the initial value, so it is off until you set it, for example on `:root`. Keep writing the space into the strings anyway: it works in every browser, and the property does not double an existing space.
- **Punctuation:** full-width Chinese punctuation in Chinese text (`，。：；？！（）`), half-width inside code, numbers and English. Use `……` and `——`. Pick one quote style per product (`“”` or `「」`).
- **No trailing full stop** on titles, labels, buttons, menu items and table headers. Full sentences in descriptions and messages end with `。`.
- **Numbers stay in the Latin face** with tabular figures; the Chinese unit after them can be one size smaller and muted (`3,002` + `单`).

## Chinese UI copy (layout side)

The words themselves are in `copy.md`. Layout points that differ from English:

- Chinese labels are shorter, so English-sized buttons look empty; let buttons size to their label with horizontal padding (12–16px) instead of fixed widths.
- Translations from English often run longer in a column header (`Revenue` → `营业收入`); test the narrowest column with the longest label.
- Dates: `2026-12-14` in tables, `12月14日` in prose and cards; relative time (`3 天前`) only up to about a week, then the date.
