# 演示文稿：页面类型参考

一份 JSON 同时生成 PPT、HTML、PDF：

```bash
$PY scripts/mq.py deck my-deck.json -o out/my-deck            # → .pptx .html .pdf
$PY scripts/mq.py deck my-deck.json -o out/my-deck --formats pptx
```

Spec 结构：

```json
{ "title": "右下角显示的演示标题", "footer": "左下角的短文字（可选）", "slides": [ { "type": "cover", ... } ] }
```

文字只用墨黑或白，`[[...]]` 标记不再变色（旧文档里写了也不影响）。`\n` 表示换行。完整示例见 [example-deck.json](example-deck.json)。

| type | 底色 | 字段 |
|---|---|---|
| `cover` | 墨黑 + 拼块方块（右上角），标志在左下角 | `title` `kicker` `subtitle` `author` `date` `panel_text` |
| `agenda` | 白 | `items[]`（超过 4 项自动分两栏）`title` `kicker` |
| `section` | 米白 + 阶梯方块（右下角） | `number` `title` `subtitle` |
| `bullets` | 白（`dark: true` 为墨黑） | `title` `kicker` `bullets[]`（字符串，或 `{title, text}`）`note: {kicker, text}` |
| `cards` | 白 | `title` `kicker` `cards[]: {label, title, text}`（2–4 张） |
| `chart` | 白（`dark: true` 为墨黑） | 见下方图表字段，另有 `takeaway: {value, label, text}`；墨黑页的图表按墨黑底色序取色 |
| `table` | 白 | `columns[]` `rows[][]` `numeric[]`（右对齐的列序号）`source` |
| `stat` | 墨黑（`dark: false` 为白） | `value` `label` `kicker` `text` |
| `editorial` | 米白（`dark: true` 为墨黑），铺满整页 | 编辑型数据图：`kind` `value` `label`，以及 `items` `share` `name` `rest` `caption` `colour` `source`，见下方 |
| `quote` | 白 | `quote` `by` |
| `closing` | 墨黑 + 对角方块（右上角），标志在左下角 | `title` `subtitle` `contacts[]` |

## 编辑型数据图（`editorial`）

一个大数字，加上按数据画的色块。和报告 Markdown 里 ```` ```editorial ```` 块的写法相同，几何由 `scripts/editorial.py` 算出，PPTX 里是原生形状。

| `kind` | 画法 | 数据字段 |
|---|---|---|
| `compare` | 2 到 3 块等宽色块贴着下边，最后一块是要讲的 | `items: [{name, value}]` |
| `trend` | 3 到 6 级台阶，按时间顺序 | `items: [{name, value}]` |
| `part` | 贴着下边的半圆环，180° 是 100% | `share`（0–100）`name` `rest` |
| `hero` | 大数字压在一块数据说明块上 | `caption`（写在块里）；`label` 写在块的底部 |

- `value` 最多 6 个字符宽，`label` 一行。`dark: true` 换墨黑底；`colour` 换强调色（任一方块色，默认米白底松烟、墨黑底绿 1）。`source` 写在左下角。
- 数值必须大于 0，色块高度从零开始按比例画；数据不合法、字放不下、标签对比不到 4.5:1 时构建停止。

## 图表（shadcn/ui Chart）

`chart` 页的图表字段，与报告 Markdown 里 ```` ```chart ```` 块的写法相同：

| 字段 | 说明 |
|---|---|
| `chart` | `bar` · `hbar`（横向）· `stacked`（堆叠）· `line` · `area` · `pie`（环形）· `radar` |
| `categories` | X 轴标签，饼图为各扇区名称 |
| `series` | `[{"name": "...", "values": [...]}]`，多系列按品牌图表色序取色 |
| `highlight` | 单系列柱状图：`"last"` 高亮最后一根，或填序号（从 0 开始）；其余变浅 |
| `labels` · `unit` · `yAxis` | 显示数值标签 · 数值单位（如 `"%"`）· 显示纵轴。纵轴按 1、2、2.5、5 乘 10 的整次方取整，最多 4 格；一万以上的数在纵轴和数值标签上写成万、亿、万亿，保留 3 位有效数字（`378000` 写成 37.8万），一根纵轴只用一个单位，悬停提示里仍是原数。所以数值给原始数，`unit` 只写 `%`、`元`、`次` 这类基本单位，写 `万元` 会报错 |
| `threshold` | 阈值线 `{"value": 4.5, "label": "正文 4.5:1"}`：柱状、折线、面积图上画一条虚线；单系列柱状图没设 `highlight` 时，没过线的柱子变浅 |
| `note` | 在一个数值上写一句标注 `{"at": 4, "text": "400 是第一个过线的"}`，`at` 是序号或 `"last"`，标在第一个系列上；单系列柱状图会同时高亮这根柱子。和 `highlight` 一起用时要指向同一个值 |
| `conclusion` | 报告里图表框架底部的结论带，一句话；演示稿里不显示（页面标题已经是结论） |
| `center` | 环形图中心文字 `{"value": "370", "label": "万元 / 年"}`。环形图的每一块都用引线在图上写出数值，不用另设 `labels`；不到 3% 的块数值写在图例里 |
| `donut` | 饼图默认是环形；`false` 改成实心饼图 |
| `card` | 图表卡片的标题和说明 `{"title": "...", "description": "..."}`，显示在卡片顶部 |
| `source` | 数据来源，显示在卡片底部 |
| `native` | `true` 时 PPT 里改用可编辑的 PowerPoint 原生图表，但不再是 shadcn 样式。原生图表只用 `chart`、`categories`、`series` 和 `highlight` |

大字有固定的位置，写长了会在 PPT 里压住下一行。按显示宽度计算（一个汉字算 2）：图表页 `takeaway.value` 最多 5，大数字页 `value` 最多 9，封面标题最多 2 行、每行约 8 个汉字。大数字页的字号随字数变：5 个字符以内是 200pt，字越多越小。数字放大字里，单位写进 `label`，比如 `"value": "+14"`、`"label": "检出率提升的百分点"`。

`mq.py` 构建前会检查整份 spec：页面类型或字段写错、缺必填字段、表格某行的格数和列数不一致、图表的数值个数和类别数不一致，都会直接报错，并指出是第几页。

每张图表都按 [ui.shadcn.com/charts](https://ui.shadcn.com/charts) 的官方图表块绘制：外面是 shadcn 的 Card，顶部是 `card` 的标题和说明，底部是 `source`。在报告里，同一张卡片换成配图框架（见品牌规范“配图框架”）：底色画布、居中的标题、白色面板、结论带，底部是图号和来源；`card.title` 写这张图的结论。

三种格式里图表的来源：HTML 里是可交互的 shadcn 图表，PDF 里是矢量图，PPT 里是同一张图表的 3 倍清晰度图片。

**字体**：PPTX 按名字找字体，标题用的是 Inter Display Medium 和 Noto Sans SC Medium。在自己电脑上编辑 PPT，先运行一次 `bash setup.sh`，它会把 `fonts/` 里的字体和思源黑体 Regular、Medium、Bold 装进用户字体目录（macOS 是 `~/Library/Fonts`）。只是给别人看的话，发 PDF 或 HTML 最稳妥。
