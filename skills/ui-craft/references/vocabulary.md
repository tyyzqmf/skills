# From everyday words to the exact change

Users describe UI problems in feelings; code changes need properties and values. Map the words first, then confirm the reading with the user when two rows could fit. The same table works the other way: when you hand a change to another agent, write the right-hand columns, not the feeling.

| What the user says | What it usually is | What to change |
|---|---|---|
| 太挤、喘不过气、密密麻麻 | Spacing levels collapsed, Chinese line-height too tight | Gaps per level (`visual.md` §1), body `line-height` 1.6–1.75 |
| 太空、散、不像一个整体 | Gaps inside groups as big as gaps between groups | Shrink the inner gap, keep the outer one |
| 没对齐、有点歪 | Unequal tracks, boxes aligned instead of baselines, icon not optically centred | Equal grid tracks, align first lines, centre icons in a fixed box |
| 卡片高低不一 | Fixed heights, or content of different length | Let the grid stretch, `min-height`, clamp long text |
| 字和框贴太近 / 元素背景框不对 | Box size measured from glyphs, not `line-height × lines`; icon box without padding | Size from the box: padding, `line-height`, icon box 24–40 |
| 颜色太花、乱 | More than about three accent spots, saturated status colours | One accent, soft status badges, neutral chart series |
| 塑料感、廉价、AI 味 | Gradient backgrounds, glow, coloured borders, emoji, pill cards | The removal list in `visual.md` §2, emoji → icons |
| 层级不清、看不出重点 | Size, weight and colour all similar; secondary text too bright | One bold level, secondary text colour, bigger KPI |
| 字发虚、发糊 | Thin weight on a low-DPI screen, fractional `transform` on text | Weight 400 minimum, whole-pixel positions, no scale on text at rest |
| 中文不好看、挤 | Latin typography on Chinese | `cjk-typography.md`, the first table |
| 数字一跳一跳的 | Proportional figures | `tabular-nums` |
| 点下去没反应、没手感 | No press feedback | `:active { transform: scale(0.97) }` |
| 弹出来很突兀 | No enter animation, a popover growing from its centre, or anything from `scale(0)` | `scale(0.95)` + fade, `transform-origin` at the trigger (modals stay centred) |
| 动画拖沓、慢半拍 | `ease-in`, too long, or animation on a frequent action | ease-out, ≤ 300ms, none on keyboard shortcuts |
| 跳一下、闪一下 | Layout shift: font, image or data arriving; width changing with a number | Reserve space (fixed aspect ratio, skeleton), `tabular-nums` |
| 切页面很生硬 | No transition, or the whole screen slides | Shared element or crossfade, 200–300ms, chrome stays still |
| 一顿一顿、卡 | Animating `width`, `height`, `top`, or a big blur | Animate `transform` and `opacity` only |

## Terms worth knowing

| 中文 | Term | Meaning |
|---|---|---|
| 元素背景框 | bounding box | The rectangle an element occupies, including padding; what spacing is measured between |
| 内边距 / 间距 | padding / gap | Space inside a box / between boxes |
| 栅格 | grid | Equal column tracks every block snaps to |
| 基线对齐 | baseline alignment | Text in neighbouring boxes sitting on the same line |
| 行高 | line-height (leading) | Height of one line box |
| 字距 | letter-spacing (tracking) | Extra space between characters |
| 等宽数字 | tabular figures | Digits all the same width |
| 主色 / 强调色 | accent | The one colour that marks what to look at first |
| 缓出 | ease-out | Fast start, slow end |
| 弹簧动画 | spring | Motion driven by physics, keeps velocity when interrupted |
| 交错入场 | stagger | Items entering one after another |
| 共享元素转场 | shared element transition | An element travelling from one screen to the next |
| 交叉淡化 | crossfade | One state fading out while the next fades in |
| 变换原点 | transform-origin | The point an element scales or rotates from |
| 可打断 | interruptible | An animation that can reverse from where it is |
