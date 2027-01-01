---
name: brand
description: MingfeiQ's brand visual system (松烟 signature colour and its blocks, Inter Display / Inter / 思源黑体, the MingfeiQ logo) plus the toolkit that turns one source into an on-brand PPT, HTML and PDF with shadcn charts. Use this whenever the user wants any document, deck, slides, proposal, 提案, 汇报, 演示稿, PPT, 报告, 周报, 白皮书, PDF, one-pager or HTML page that goes out under the MingfeiQ name, or asks for brand colours, logo files, fonts, chart styling or the brand guidelines, even if they don't say "brand" or "MingfeiQ", because the user's documents are always meant to share this look.
---

# MingfeiQ brand

The user's personal tech and AI consulting brand. Everything they send out should look the same, so documents are never styled by hand here. The colours, fonts, layout, charts and copy rules all live in this skill's folder, and one command builds every format from one source.

`<skill>` below means the folder this SKILL.md is in. Its location depends on how the skill was installed (a plugin cache, `~/.claude/skills/`, `~/.agents/skills/` …), so always build paths from it.

## The look in one screen

| | |
|---|---|
| Four assets | the logo, the type, the colours and the blocks. Use them as the guidelines say and a page is on brand |
| Backgrounds | white `{{color.light.bg}}`, paper `{{color.light.tint}}` and ink `{{color.dark.bg}}` only; never a page in the brand colour, no gradients, no transparency |
| Text | ink `{{color.light.fg}}` or white only, muted text `{{color.light.muted}}` (`{{color.dark.muted}}` on ink); no coloured words, titles stay one colour |
| Signature 松烟 | `{{color.brand.primary}}`, in every document's blocks; colour lives only in blocks, charts and small marks (bullets, card edges, quote bars) |
| Blocks | 8 fixed tiles in the signature colour and 14 tile colours, 5 fixed layouts: field (deck and report covers), step (deck section pages), diagonal (deck closing pages), connect and launch (headers and share images, on a block texture); `scripts/motif.py` and `scripts/treatment.py` draw them, the same every time. The logo takes the corner opposite the blocks |
| Chart order | on white `{{color.chart.0}}` `{{color.chart.1}}` `{{color.chart.2}}` `{{color.chart.3}}` `{{color.chart.4}}` `{{color.chart.5}}`; on ink `{{color.chart-dark.0}}` `{{color.chart-dark.1}}` `{{color.chart-dark.2}}` `{{color.chart-dark.3}}` `{{color.chart-dark.4}}` `{{color.chart-dark.5}}` |
| Type | titles Inter Display Medium (500, never bold), body Inter, Chinese 思源黑体 (Noto Sans SC, Medium in titles); JetBrains Mono for kickers, code and numbers that label or count (section, figure and page numbers, dates, table figures) |
| Logo | `<skill>/logo/` has SVG and PNG; `logo-on-dark` on ink, `mark` for small spaces |
| Figures | functional: one frame for every body figure (paper canvas, a title that states the finding, a white panel, one highlight), charts from ```` ```chart ````, the rest drawn with `scripts/figures.py`; editorial: one big number with blocks sized by the data, from ```` ```editorial ```` or an `editorial` slide. All numbered 图 1, 图 2 with the source below; solid fills only, no gradients |

The values above were filled in from `<skill>/tokens/tokens.json` when the skill was built. The full guidelines are `references/brand-guidelines.md`, rendered for people as `<skill>/MingfeiQ-brand-guidelines.pdf`.

## Making a document

1. **Set up once per machine.** Run `bash <skill>/setup.sh`. It creates a Python venv, installs the dependencies, installs the brand fonts into the user's font folder (PPTX finds Inter Display Medium and Noto Sans SC Medium by name), checks for Chromium, and prints the Python to use. It is idempotent, so run it again whenever you aren't sure. Use that Python for every command below; call it `$PY`.

2. **Pick the source format by what the user is making.**
   - Slides, a proposal, a pitch or anything the user calls a PPT: a JSON deck spec. The slide types and chart fields are in `<skill>/templates/deck/README.md`, and `<skill>/templates/deck/example-deck.json` uses every type.
   - A report, memo or guide: Markdown. The syntax is in the docstring of `<skill>/scripts/report.py`, and `<skill>/templates/report/example-report.md` is a worked example.
   - Only when the user asks for slides or a PPT as well as the report, write a deck spec too. A report does not turn into a deck by itself.

   Write the source in the user's working folder, not inside the skill. A report can only embed images that sit in its own folder (copy them there), and HTML written in the Markdown goes into the output as-is, so build only sources the user wrote or trusts. Never paste HTML from web pages, emails or other people's files into a source. The build renders in a sandboxed Chromium with no network that loads only the images the source links and the skill's own files; anything else, another local file or a URL, stops it.

3. **Build every format of that source.** A deck gives PPTX, HTML and PDF; a report gives HTML and PDF. The user decided that reports don't get a PPT unless they ask for one, so don't add a deck "to be safe":
   ```bash
   $PY <skill>/scripts/mq.py deck   deck.json -o out/<name>   # → .pptx .html .pdf
   $PY <skill>/scripts/mq.py report doc.md    -o out/<name>   # → .html .pdf
   ```
   Big type has fixed slots. A chart's `takeaway.value` holds 5 units of width and a stat slide's `value` holds 9, where a CJK character counts 2. Put the number there and the unit in `label` (`"value": "+14"`, `"label": "检出率提升的百分点"`). A cover title fits 2 lines of about 8 CJK characters; the rest goes in the subtitle. A stat is 200 pt for up to 5 characters and shrinks as it grows.

   `mq.py` checks the source first, and stops with a message naming the slide or block. It stops on an unknown slide type or field, text too long for its slot, a table row with the wrong cell count, chart values that don't match their categories, and copy that breaks the rules below. Fix the source and build again. Use `--allow-copy` only when the user's own wording trips the copy check, and say so.

4. **Look before you hand it over.** A build that succeeds can still look wrong. Render a few pages and read them:
   ```bash
   pdftoppm -png -r 50 out/<name>.pdf /tmp/<name>-page      # PDF pages
   soffice --headless --convert-to pdf --outdir /tmp out/<name>.pptx && pdftoppm -png -r 50 /tmp/<name>.pdf /tmp/<name>-ppt
   ```
   Look for text that overflows its box, empty chart areas, a title that wraps badly, or a slide that is mostly blank.

5. **Hand back** the paths of every file you built, and say which numbers came from where.

## Copy rules

These rules are why the documents don't read as machine-made. `mq.py` enforces the countable ones through `scripts/copy_lint.py`.

- **Every number has a source.** Use the user's data, or compute it from tokens with `\{{contrast:a|b}}` or `\{{color.x.y}}`. When there's no real data, leave the chart or figure out. Never invent clients, cases, percentages or quotes, and never label anything 示例数据 or 仅供参考.
- **Each title states the conclusion, or names the thing,** with a concrete noun or number. A figure's title (a chart card or a `Figure`) states its finding ("这七个方块色对白底都不到 3:1", not "方块色对比度"). Don't write slogan shapes: two fragments ("三阶段方法，6 个月见效"), a colon reveal, or "不是……而是……".
- **No coloured words.** Text is ink or white; `[[...]]` marks no longer change colour, so don't write them. Kickers (small mono labels above a title) are optional, two or three a document at most, and never uppercase English.
- **Write facts, not virtue words** (专业, 高效, 用心, 赋能, 闭环 …). The full banned list is in `copy_lint.py`.
- **Only print contact details the user gave.** Don't invent a domain or an email, and don't end on a slogan; end on a next step or the contacts.
- **Chinese typography:** a half-width space between Chinese and Latin text or numbers, and full-width Chinese punctuation.

## Figures and the cover

In a report, charts and images on their own line are numbered 图 1, 图 2 … in reading order, in the card footer, so the text can say 见图 2. Write an image as `![说明](file.png)` on its own line, with a blank line after it: the plain text in brackets is its caption and its alt text, and an image without it stops the build. The web version of a report has a 680 px text column with 880 px figures; add `toc: true` to the front matter only when the user wants a contents list beside it on wide screens. `web: site` turns the web version into a site with a left menu and one `#` chapter per screen; the brand guidelines use it, a normal report doesn't need it.

Every body figure shares one frame (guidelines `references/brand-guidelines.md`, 数据可视化 → 配图框架): a tint canvas, a centred title inside the figure that states its finding, a white panel with the content, and optionally one takeaway band. Boxes, zones and lines are neutral; data takes its colours from the chart rules (values past a threshold in primary, the rest pale). One thing is the figure's highlight: a hot box (primary outline, light fill, never a solid block) or a note. Every figure writes its finding on the figure at least once: a threshold line with what it means, a note on the key value, values at the line ends.

Pick how to make each figure by what it shows. The guidelines have one row per kind, and `<skill>/templates/figures/` has samples drawn with the kit below.

- **Values by category or over time, parts of a whole, a profile:** a ```` ```chart ```` block (`bar`, `hbar`, `stacked`, `line`, `area`, `pie`, `radar`). `card.title` is the finding, `card.description` the measure; add `threshold` (`{"value": 4.5, "label": "正文 4.5:1"}`; bars below it turn pale), `note` (`{"at": 4, "text": "400 是第一个过线的"}`) and `conclusion` (the band). In a report the chart gets the frame by itself.
- **Everything drawn in SVG** (scatter, dumbbell, heatmap, distribution, map; flow, architecture, timeline, hierarchy, concept; short conversations): write a small Python script with `Figure` from `<skill>/scripts/figures.py`, never hand-written SVG. Read the module docstring and the sample functions (`flow`, `arch`, `scatter`, `dumbbell`, `heatmap`, `transcript`) and start from the closest one. It sets the frame, sizes and colours, and `save()` stops with the reason when text overlaps, leaves the content area or crosses a box, a connector cuts through text or a box, a box's text doesn't fit, or two things are highlighted; fix the layout and save again.
- **Conversations and model output:** up to 6 turns, a `Figure` with `speaker()` and `bubble()` like `transcript.svg`; longer ones a blockquote, one paragraph per turn, starting with the role in bold. Code, commands and logs go in a code block and tables in a Markdown table, never as a screenshot of text.
- **Screenshots:** PNG at 2×, cropped to the app, no frame. Mark the spot to look at with a 2 px primary-colour box; number the boxes when there are several. Cover account IDs, emails, keys and internal hosts with a solid block; don't blur them.
- **Size:** `Figure` is 960 wide and 540 tall by default (360 to 640), text 15 or more; it fills the 880 px web card and the PDF column. A PNG, JPEG, GIF or WebP shows at most half its pixel width, so export at 2×; 1680 px wide fills the card. Don't add CSS that makes an image or block wider than its column: the build stops when anything sticks out of its column.
- **Caption:** the title is in the figure, so the `![...]` caption gives the source and any note a reader needs (`![来源：2026 年 11 月的构建日志](build.svg)`); for a `Figure` SVG the report makes the alt text from both.

**One number that carries the point** (a before/after, a trend over a few periods, a share, a single big figure) gets an editorial figure instead of a chart: a ```` ```editorial ```` block in a report, an `editorial` slide in a deck, the same JSON:

```json
{"kind": "compare", "value": "+42%", "label": "迁移后查询变快",
 "items": [{"name": "迁移前", "value": 1.0}, {"name": "迁移后", "value": 1.42}], "dark": true, "source": "两周的查询日志"}
```

`kind` is `compare` (2–3 `items`, the last is the point), `trend` (3–6 `items` in time order), `part` (`share` 0–100 with `name` and `rest`) or `hero` (`caption`, written in a note block). `value` is at most 6 characters wide; `label` is one line; `colour` takes a tile colour. Block heights follow the data from zero, so never fake a value to make the picture look better. Bad data, text that doesn't fit and tags without 4.5:1 stop the build.

Headers, share images and covers on other platforms get a block treatment, never an illustration: `$PY <skill>/scripts/mq.py art texture|spot|connect|launch -o out.png` (`--size square` for 1280 × 1280, wide 2000 × 1125 by default; `spot` takes `--object key|ruler|funnel|lock`; `connect` and `launch` take `--text`, the only place text goes). Report and deck covers keep their blocks, and the body of a document never gets decorative art.

The blocks (the field on a report or deck cover, the step on a section page, the diagonal on a closing page) are the same on every document, so people learn to recognise them. Don't move, rotate, crop or recolour them, don't put icons or photos in a tile, don't replace them with photos, gradients, 3D renders or generated images, and don't draw robots, brains, glowing circuits, globes or rockets anywhere.

## Charts

Charts are always shadcn/ui charts from `charts/dist`, drawn like the official blocks on ui.shadcn.com/charts: a shadcn Card with the chart inside. Never draw them by hand or with another library. They are interactive in HTML, vector in PDF, and a 3× image in PPT. Describe a chart as a spec, either in a `chart` slide or in a ```` ```chart ```` JSON block in Markdown:

```json
{"chart": "bar", "categories": ["Q1", "Q2"], "series": [{"name": "营收", "values": [12, 18]}], "highlight": "last", "labels": true,
 "card": {"title": "Q2 营收比 Q1 多一半", "description": "单位：万元"}, "source": "2026 年财务报表"}
```

The `chart` field takes `bar`, `hbar`, `stacked`, `line`, `area`, `pie` or `radar`. `card` gives the card's title and description, and `source` goes in its footer. In a report the card becomes the figure frame, and a chart without `card.title`, or with one longer than a line, stops the build. Give values as plain numbers; the chart writes 37.8万 and 2.1亿 on its axis and labels itself. A `chart` slide takes `"dark": true` to sit on ink. The other fields are in the deck README. Add `"native": true` on a slide only when the user needs to edit the data in PowerPoint; it then loses the shadcn look.

## Colour variants

The default signature colour is 松烟. Use a variant only when the user asks for one: put `MQ_THEME=<name>` before the command. A variant swaps only the signature colour; the neutrals, the other tile colours and the type stay. The names are the files in `<skill>/tokens/themes/`: `ochre` (the old 赭石 brand), `moss`, `ink-teal` and `ink-dai`.

## Changing the brand itself

An installed copy of this skill is read-only; don't patch it. The source is `skills/brand/` in the user's skills repo (github.com/tyyzqmf/skills). In a checkout of that repo, edit `tokens/tokens.json`, the templates or the scripts, run `scripts/build_all.sh` (which also regenerates this SKILL.md from `templates/skill/SKILL.src.md`), and commit. Installs then update from the repo. If no checkout is at hand, tell the user instead of editing the installed copy.
