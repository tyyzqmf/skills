---
name: ui-craft
description: Polish, review or build web product UI (apps, admin panels, dashboards, SaaS screens) so it reads as designed rather than AI-generated. Covers spacing and alignment, quiet surfaces with one accent colour, line icons instead of emoji, chart styling, real copy and number formats, Chinese and mixed Chinese-English typography, and interaction motion (easing, duration, press feedback, popover origin, page transitions). Use it whenever the user says a screen looks cheap, plastic, generic, crowded or "AI 味", asks to 精修, 打磨, 优化 or review UI code or its animations, or builds a new app screen, above all a Chinese one, even if they never name this skill. MingfeiQ-branded documents and decks belong to the brand skill instead, and marketing landing pages to a landing-page skill.
---

# UI craft

AI-generated product UI looks cheap for a short list of repeatable reasons: spacing picked per element, neon gradients and glowing borders, several loud colours, emoji used as icons, default chart skins, filler copy, Latin typography rules applied to Chinese text, and animations with the wrong curve or none of the right ones. Each pass below swaps one of those defaults for a decision with a reason, so you can defend every value you write.

`<skill>` means the folder this file is in. Credits for the sources this skill adapts are in `<skill>/CREDITS.md`.

## The project's system comes first

Before changing anything, read what the project already decided: `DESIGN.md`, theme tokens (CSS variables, `tailwind.config`, shadcn's `--radius` and colour variables), the component library in use, and one or two finished screens. Their values win. This skill fills the gaps they leave and fixes values that break the rules below; it never swaps the project's palette, fonts or component library for its own. Keep the page's light or dark polarity as it is.

## Pick the mode

| The user… | Mode | What you do |
|---|---|---|
| asks to review, audit, check, 审一下, 看看哪里有问题, or says "先别改" | **Review** | Report findings in the review table below. Edit nothing. |
| hands over an existing screen to improve (默认) | **Polish** | List the 3–8 worst problems first, one line each, then fix them pass by pass and verify. |
| asks for a new screen | **Build** | Read the references for the passes the screen needs before writing the first line, so the first draft already follows them. |

## The five passes

Run them in this order: structure first, decoration last. Fixing colour before spacing means redoing it once the layout moves. Each pass lists the rules every screen needs; its reference holds the values, the edge cases and the code.

### 1. Spacing and alignment → `references/visual.md`

- Every gap comes from one 4px scale (4, 8, 12, 16, 20, 24, 32, 40, 48, 64). A value off the scale is a value nobody chose.
- Gaps grow outward: inside a group < between groups < between sections, and page padding is at least the gap between cards. Proximity is how the eye reads what belongs together.
- Siblings in a row share one width and one top edge (grid tracks, not hand-set pixel widths), and blocks stacked across rows share their left and right edges.
- Size boxes from content: padding and gap, `min-height` instead of `height`, so a card that gains a line of text grows instead of overflowing.

### 2. Quiet surfaces, one accent → `references/visual.md`

- Surfaces are neutral greys with no hue cast, separated by two or three steps of lightness, not by borders. Decorative gradients, coloured glows and glass blobs go.
- One accent hue marks what the user should look at first: the primary action, the current selection, the series that matters. Count the accent spots on a screen; past about three, demote the rest to neutral.
- Status colours are soft: a tinted background with darker text, never a saturated block competing with the accent.
- Edges, when needed, are hairlines at about 8% opacity or a soft shadow. No box nested in a bordered box.
- Quiet is not faint: text keeps 4.5:1 contrast on its surface, and inputs and other controls keep a 3:1 boundary and a visible focus ring.
- Radius scales with the element: cards stop at 16px and nothing rectangular reaches 20px, unless the project's radius says otherwise.

### 3. Icons and charts → `references/visual.md`

- Zero emoji in interface chrome (navigation, titles, labels, buttons, tooltips, status). Use one line-icon set with one stroke width, one step lower in contrast than the text beside it. Content the user writes (chat, reactions) keeps its emoji.
- Charts highlight one series in the accent and keep the rest neutral, use faint horizontal gridlines only, and show values in tooltips with tabular figures. Pick the curve type that tells the truth about the data (the reference explains which ones invent peaks).

### 4. Copy, numbers and type → `references/copy.md`, `references/cjk-typography.md`

- Labels are short nouns from the business ("营收", "Orders"), not slogans. Drop greetings and subtitles that carry no information, exclamation marks, "AI" prefixes and the filler words listed in the reference.
- Every number that can change or sits in a column uses `font-variant-numeric: tabular-nums`, with consistent decimals per column and a comparison where it helps ("较上周 +12.4%").
- Chinese text gets its own typography: a Latin-first font stack that falls through to a Chinese system font, body line-height 1.6–1.75, no negative letter-spacing, hierarchy from weight and colour, a space between Chinese and Latin letters or digits. Read `references/cjk-typography.md` whenever the screen has Chinese text; most "it looks crowded in Chinese" complaints are Latin values copied onto Chinese.
- No ALL-CAPS titles; uppercase is for tiny Latin labels only.

### 5. Motion and interaction → `references/motion.md`

- First ask whether it should animate at all: actions people repeat many times a day (keyboard shortcuts, command palette toggles, arrow-key navigation) get none.
- Enter and exit use ease-out with a strong custom curve, on-screen movement ease-in-out; `ease-in` makes UI feel late. UI animations take 300ms at most; modals, drawers, sheets and toasts may take up to 500ms.
- Pressable elements scale to about 0.97 on `:active`; popovers grow from their trigger, modals from the centre; nothing enters from `scale(0)`.
- Animate only `transform` and `opacity`, list the properties instead of `transition: all`, gate hover effects behind `@media (hover: hover) and (pointer: fine)`, and honour `prefers-reduced-motion`.

When the user describes a change vaguely ("太挤了", "点下去没感觉", "切页面很生硬") or you need to tell them, or another agent, exactly what to change, map the words with `references/vocabulary.md`.

## Check the work

1. **Lint.** Run `python3 <skill>/scripts/ui_lint.py <files or folders>` on the screens you touched, together with the shared stylesheet or theme file, so the Chinese-typography rules see both. It finds what code can show: emoji in UI text, `transition: all`, `ease-in`, `scale(0)`, exclamation marks, filler words, ALL-CAPS headings, oversized radius, decorative gradients, long durations, missing tabular figures, and Chinese-specific mistakes (negative tracking, no Chinese font in the stack, missing Chinese-Latin spaces). Fix every FAIL. Fix each WARN or keep it on purpose and say why. Vendored component code (shadcn's `components/ui`, a copied library) follows its upstream: report its findings instead of rewriting it, unless the user asks. In Review mode, use the lint output as a starting list, not the whole review.
2. **Look at it.** Render the screen (Playwright, or the browser the environment provides) at a desktop width and a phone width, in both themes if the page has both, and look at the screenshots. Lint cannot see alignment, hierarchy or whether the accent leads the eye; you can.
3. **Walk the checklist.** The work is done when every line holds:
   - every gap is on the 4px scale and sibling cards share widths and edges;
   - surfaces are neutral, the polarity is unchanged, and no more than about three accent spots compete;
   - text contrast is at least 4.5:1, controls have a 3:1 boundary and a focus ring;
   - no emoji or exclamation marks in interface text, one icon set with one stroke width;
   - every changing or columned number uses tabular figures;
   - Chinese text has a Chinese font in its stack, body line-height ≥ 1.6 (single-line table cells 1.5) and no negative tracking;
   - motion follows the frequency, easing and duration rules, with reduced-motion handled;
   - the lint shows no FAIL and every WARN is fixed or explained;
   - you looked at the screenshots.

## Review output

Write findings as one table, ordered by impact, one row per issue, so each fix reads across a single row:

| Pass | Before | After | Why |
|---|---|---|---|
| Motion | `transition: all 400ms ease-in` | `transition: transform 200ms var(--ease-out), opacity 200ms var(--ease-out)` | `ease-in` delays the first frames, the ones the user watches; `all` animates layout properties too |
| Type | 中文正文 `line-height: 1.3` | `line-height: 1.7` | 汉字占满字身，没有西文的上下留白，照搬西文行高就会挤 |

Quote the real code or text in Before and give the exact value in After. After the table, add one short line on what already works, so nobody "fixes" it. Write the table in the user's language.
