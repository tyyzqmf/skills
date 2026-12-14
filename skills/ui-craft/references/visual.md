# Visual passes: spacing, surfaces, icons, charts

The values here are defaults for when the project has none. When `DESIGN.md` or the theme tokens set a value, use theirs.

## 1. Spacing and alignment

### The scale

One 4px scale for every margin, padding and gap: `4 8 12 16 20 24 32 40 48 64`. In Tailwind that is `1 2 3 4 5 6 8 10 12 16`. Arbitrary values such as `gap-[14px]` or `padding: 26px` are the usual sign that a gap was nudged until it looked fine on one screen.

| Level | Typical value | Tailwind | Use |
|---|---|---|---|
| Inline | 4–8 | `gap-1` `gap-2` | icon and its label, number and its trend arrow |
| Inside a group | 8–12 | `gap-2` `gap-3` | title and subtitle, label and value, rows of a compact list |
| Card padding | 16–24 | `p-4` `p-6` | the same value for every card of one level |
| Between cards | 16–24 | `gap-4` `gap-6` | the same value horizontally and vertically |
| Between sections | 32–48 | `gap-8` `gap-12` | blocks with their own heading |
| Page padding | ≥ the card gap | `p-6` `p-8` | equal left and right |

The order matters more than the numbers: each level is larger than the one inside it. When a title sits as close to the card above as to its own content, the eye groups it with the wrong thing.

### Widths and edges

- Siblings in a row get equal tracks (`grid-cols-3`, `grid-template-columns: repeat(3, 1fr)`, or a 12-column grid with equal spans). Widths like `412 / 456 / 414px` look accidental because they are.
- Rows stacked on a page share their outer left and right edges. A card that sticks out by 8px reads as a mistake.
- Align text by its baseline or first line, not by the box. Two cards whose titles sit at different heights look misaligned even when the boxes are level.
- Equal-height rows: let the grid stretch the cards (the default `align-items: stretch`) instead of fixing heights.

### The element box (元素背景框)

Every element sits in a box, and most spacing bugs are a box that is not what you think:

- **A text box is `line-height × lines` tall, not `font-size`.** A 14px label with `line-height: 1.5` is a 21px box; spacing measured from the glyphs instead of the box ends up uneven.
- **An icon box includes its padding.** A 16px icon in a 32px button has 8px on each side; pick the box size (24, 32, 36, 40) and centre the icon in it. Hit targets are at least 24×24 (WCAG 2.5.8); on touch-first screens make them 44×44, growing a 32px desktop icon button with padding or a pseudo-element at phone widths.
- **Cards grow with content.** Padding plus gap, `min-height` instead of `height`, and an explicit choice for long text: wrap, clamp to N lines (`line-clamp-2`), or truncate with a tooltip. Decide per field; a name truncates, a description clamps, an error message wraps.
- `flex-shrink: 0` on avatars and icons, or they squash into ovals when the text beside them is long.

## 2. Surfaces and colour

### Neutral surfaces

Use a grey scale with no hue (Tailwind's `neutral`; `slate` and `gray` lean blue, `zinc` slightly cool, `stone` warm) unless the project's neutrals say otherwise.

| Layer | Light | Dark | Use |
|---|---|---|---|
| Canvas | `#F7F7F7` | `#0A0A0A` | page background |
| Surface | `#FFFFFF` | `#171717` | cards, panels |
| Raised | `#F0F0F0` | `#262626` | hovered or selected rows, inputs, tooltips, secondary buttons |
| Hairline | `rgba(0,0,0,.08)` | `rgba(255,255,255,.08)` | only where two equal surfaces touch |
| Text | `#171717` / `#525252` / `#6b6b6b` | `#fafafa` / `#a3a3a3` / `#8f8f8f` | primary, secondary, tertiary |

The lightness step between canvas and surface is what separates them. In light mode a white card on a `#F7F7F7` canvas needs no border; in dark mode the surface is lighter than the canvas.

Secondary text is for supporting information. When a muted label is brighter than the number it describes, the hierarchy is upside down.

Quiet is not faint. Every text colour above keeps at least 4.5:1 contrast on every surface in its column, including 12px captions and axis labels; check it again when you change a value. Only disabled controls go lower.

Controls are the exception to "no borders": inputs, checkboxes, radios and switches need a boundary with at least 3:1 contrast against their surroundings (WCAG 1.4.11), for example `border: 1px solid #8f8f8f` in light mode, and a visible `:focus-visible` ring. The removals below are about decorative card edges, never focus styles.

### What to remove

- Gradient page backgrounds, neon blue-purple glows, glass-morphism blobs, gradient text on headings, coloured `box-shadow` halos. These are the strongest "made by AI" tells and carry no information. Keep a gradient only when the brand defines it.
- Coloured 1px borders around every card and metric tile.
- Boxes inside bordered boxes. If a group inside a card needs separation, use space or a raised background, not a second border.

When an edge is needed, prefer a soft shadow to a solid border: `box-shadow: 0 0 0 1px rgba(0,0,0,.06), 0 1px 2px rgba(0,0,0,.04)` reads as an edge without a hard line.

### One accent

The product's primary colour (keep the project's) marks the first thing to look at: the primary button, the active nav item or tab, the focused chart series, a progress bar. Count the accent spots on a screen. Past about three, the accent stops leading the eye; demote the extras to neutral (secondary buttons, inactive tabs, the other chart series).

A chart where every bar is the accent is one big accent spot: colour the bar or series that matters and keep the rest a neutral or a light tint.

### Status colours

Soft background with darker text, small area:

| Meaning | Light | Dark |
|---|---|---|
| Positive, done | `bg-emerald-50 text-emerald-700` | `bg-emerald-500/15 text-emerald-400` |
| In progress, warning | `bg-amber-50 text-amber-700` | `bg-amber-500/15 text-amber-400` |
| Negative, failed | `bg-rose-50 text-rose-700` | `bg-rose-500/15 text-rose-400` |
| Neutral, draft | `bg-neutral-100 text-neutral-600` | `bg-neutral-800 text-neutral-400` |

Status is never colour alone: the badge also carries the word (已完成, 进行中).

### Radius

Radius scales with the element. When two rounded shapes nest closely (a segmented control's thumb in its track, an image inset 4–8px in a card), make them concentric: outer radius ≈ inner radius + the gap, or the inner corner looks pinched. With ordinary card padding (16px and up) the table below wins.

| Element | Radius | Avoid |
|---|---|---|
| Page frame, large panel | 12–16 | 20 and up on rectangles |
| Card | 8–16 (shadcn's defaults: `rounded-lg` 10px, `rounded-xl` 14px) | 20–40px "pill" cards |
| Button, input, menu item | 6–8 | the same radius as the card around it |
| Badge, tag | 4–6 | |
| Chart bar | 2–4 | fully round bars |
| Pill (`999px`) | small chips and segmented controls up to about 36px tall | large content blocks |

With shadcn, set `--radius` once and derive from it instead of hard-coding.

## 3. Icons

- **One set, one stroke.** With shadcn, `lucide-react`. Keep one stroke width across the screen (Lucide's default 2, or 1.5 for a lighter look at 20px and up). Mixing sets or strokes is visible even when nobody can name it.
- **Size pairs:** 14px icon with 12–13px text, 16px with 14px, 20px with 16px, 20–24px for top-bar tools.
- **Contrast:** icons sit one step lower than the text beside them (secondary text colour) and take the accent only when active.
- **Dots instead of icons** where an icon would just repeat a colour: a 6–8px dot in the series colour before a legend item or a KPI label.
- **No emoji in chrome.** Replace `👋 ✨ 🔥 🚀 💰 ✅ ⏳ ⚠️` with an icon, a dot, or nothing. Usually nothing: a greeting does not need a waving hand.
- **Logos and badges:** a compact mark (32–36px) and a plain product name; drop gradient "PRO" badges and sparkle icons.
- **Icon buttons:** a 32px square or circle with a tooltip, instead of a coloured gradient text button ("View Full AI Report" → an `ArrowUpRight` icon button labelled "查看报告").

## 4. Charts

Follow the project's chart library and its theme (shadcn charts, Recharts, ECharts). These rules fix the default skins.

- **Highlight one series.** The accent goes to the series the chart is about; others are neutral greys or lighter tints of the accent. A legend of five saturated colours is a chart about nothing.
- **Gridlines:** a few faint horizontal lines (`stroke-opacity` ≤ 0.1, or dashed), no vertical lines, no chart border. Axis labels in tertiary text colour, abbreviated (`周一`, `Mon`, `10:00`).
- **Bars:** 2–4px radius, on the top corners or all four; never fully round. Leave a gap of roughly half a bar width between bars. To show a target or the remaining part, use a lighter tint or a 45° hatch pattern instead of another colour:

  ```svg
  <pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <line x1="0" y1="0" x2="0" y2="6" stroke="currentColor" stroke-width="1.5" stroke-opacity=".35"/>
  </pattern>
  ```

- **Lines:** 1.5–2px. Use `monotone` interpolation (Recharts `type="monotone"`, D3 `curveMonotoneX`) for continuous data: it smooths without overshooting the points. Avoid `cardinal` and `natural`, which draw peaks and dips that are not in the data, and `basis`, which misses the points and flattens real peaks. ECharts 5+ `smooth: true` stays within the extremes; add `smoothMonotone: 'x'` to keep it monotone. Keep straight segments for few points (under about six) or discrete events. Hide the point markers and show one on hover or on the last point.
- **Area fill:** a vertical gradient from about 15% opacity at the line to 0 at the base.
- **Tooltip:** raised surface, 8px radius, a soft shadow; inside, the date in small muted text, a colour dot, the label, and the value in semibold tabular figures. No emoji, no exclamation marks.
- **Heatmaps:** one hue in 4–5 steps of opacity (for example 15%, 35%, 55%, 80%, 100% of the accent), empty cells in the raised neutral, 2–4px gaps, 4px radius. The legend shows real ranges (`0–500`, `500–1,000`), not "Low / High / 🔥".
- **Label directly** when there are few series: a label at the end of a line beats a legend the eye has to match.
