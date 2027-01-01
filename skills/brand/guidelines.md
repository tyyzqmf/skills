---
title: MingfeiQ 品牌规范
subtitle: MingfeiQ 在 PPT、HTML 和 PDF 里使用的颜色、字体、标志、方块、版式和文案规则
kicker: 品牌规范 v2.1
author: MingfeiQ
date: 2026.12
footer: 品牌规范 v2.1
web: site
---

# 品牌核心

<p class="lead">MingfeiQ 是一个技术与 AI 咨询的个人品牌。这份规范定它在 PPT、HTML 和 PDF 里的样子。品牌靠四件识别资产认出来：标志、字体、颜色和方块。照这份规范用对这四件，做出来的东西就是 MingfeiQ 的。</p>

## 四件识别资产

| 资产 | 是什么 | 在哪一节 |
|---|---|---|
| 标志 | 右下角切掉一角的方块，加 MingfeiQ 字标 | 标志 |
| 字体 | 标题 Inter Display Medium，正文 Inter，标签 JetBrains Mono，中文思源黑体 | 字体 |
| 颜色 | 白、米白、墨黑做底和字；招牌色松烟 {{color.brand.primary}} 加 14 个方块色，只用在图形上 | 色彩 |
| 方块 | 8 个从标志切角变出来的方块，按 5 种固定版式摆放，也拼成方块纹理和方块插画 | 方块与版式、方块处理 |

## 颜色出现在哪里

- 背景只用白、米白和墨黑，不整页铺品牌色。
- 文字只用墨黑或白，次要文字用石灰。标题里不给词换色。
- 颜色只出现在方块、方块处理、图表和细小的图形元素上（条目符号、卡片顶边、引文竖线），所以颜色一出现就是重点。
- 每份材料都有松烟：PPT 和报告的封面方块里都有它。
- 不用渐变，不用透明度，图表也一样。

# 标志

<p class="lead">标志由图形标和文字标组成。图形标是一个方块，右下角沿 45° 切掉一个三角形，三角形向右下方移开。文字标是 Space Grotesk Bold 转成的轮廓，字母 Q 用招牌色。标志的形状在 v2 里不变。</p>

<div class="logo-panel">
<div class="bg-light"><img src="logo/logo.svg" alt="标准组合"></div>
<div class="bg-dark"><img src="logo/logo-on-dark.svg" alt="深色组合"></div>
<div class="bg-brand"><img src="logo/logo-white.svg" alt="反白组合"></div>
<div class="tall bg-white"><img src="logo/mark.svg" alt="图形标"></div>
</div>

## 版本与文件

| 版本 | 文件 | 用途 |
|---|---|---|
| 标准组合 | `logo/logo.svg` | 白底和米白底，默认首选 |
| 深色组合 | `logo/logo-on-dark.svg` | 墨黑底（{{color.dark.bg}}） |
| 反白组合 | `logo/logo-white.svg` | 照片或彩色底，比如头像 |
| 单色组合 | `logo/logo-black.svg` | 黑白打印、传真、印章 |
| 图形标 | `logo/mark.svg` | 小尺寸、角标、水印 |
| 头像 | `logo/png/avatar*.png` | 社交媒体头像、favicon |
| 方块 | `logo/blocks/*.svg` | 8 个方块和 3 种版式，见“方块与版式” |

## 使用规则

- **安全距离**：四周留白不小于图形标高度的 50%。
- **最小尺寸**：组合标志屏幕上高度不小于 16 px，印刷不小于 5 mm；更小时只用图形标。
- **文字标里的 Q** 始终是招牌色（或与整体同色的单色版），不单独换色。
- **和方块分占对角**：方块在右上角，标志放左下角；方块在右下角，标志放左上角。

<div class="dont">
<div class="stretch"><img src="logo/logo.svg" alt="拉伸后的标志"><span>× 拉伸变形</span></div>
<div class="rotate"><img src="logo/logo.svg" alt="旋转后的标志"><span>× 旋转</span></div>
<div class="low"><img src="logo/logo.svg" alt="低对比背景上的标志"><span>× 低对比背景</span></div>
<div class="shadow"><img src="logo/logo.svg" alt="加了阴影的标志"><span>× 加阴影特效</span></div>
</div>

# 色彩

<p class="lead">中性色做底和字，颜色只给图形。中性色浅色和深色各 5 个，招牌色松烟 1 个，另有方块色 14 个，图表色白底和墨黑底各 6 个。下面的色值都在构建时从 tokens.json 读取。</p>

## 中性色

<div class="swatches compact" style="--cols:5">
<div style="--c:{{var:color.light.bg}}"><b>白</b><code>{{color.light.bg}}</code></div>
<div style="--c:{{var:color.light.tint}}"><b>米白</b><code>{{color.light.tint}}</code></div>
<div style="--c:{{var:color.light.border}}"><b>分隔线</b><code>{{color.light.border}}</code></div>
<div style="--c:{{var:color.light.muted}}"><b>石灰</b><code>{{color.light.muted}}</code></div>
<div style="--c:{{var:color.light.fg}}"><b>墨黑</b><code>{{color.light.fg}}</code></div>
<div style="--c:{{var:color.dark.bg}}"><b>墨黑底</b><code>{{color.dark.bg}}</code></div>
<div style="--c:{{var:color.dark.surface}}"><b>墨黑卡片</b><code>{{color.dark.surface}}</code></div>
<div style="--c:{{var:color.dark.border}}"><b>分隔线</b><code>{{color.dark.border}}</code></div>
<div style="--c:{{var:color.dark.muted}}"><b>浅石灰</b><code>{{color.dark.muted}}</code></div>
<div style="--c:{{var:color.dark.fg}}"><b>白字</b><code>{{color.dark.fg}}</code></div>
</div>

白底放内容页，米白底放章节页、表头和提示框，墨黑底放封面、重点数字和结尾页。

## 招牌色 松烟

<div class="swatches" style="--cols:2">
<div style="--c:{{var:color.brand.primary}}"><b>松烟</b><code>{{color.brand.primary}}</code><span>每份材料的方块里都有它；也用于白底图表的第一个系列、条目符号和标志（对白底 {{contrast:color.brand.primary|#FFFFFF}}:1）</span></div>
<div style="--c:{{var:color.dark.primary}}"><b>墨黑底上的第一色</b><code>{{color.dark.primary}}</code><span>墨黑底上的条目符号、图表第一个系列、深色标志（对墨黑 {{contrast:color.dark.primary|color.dark.bg}}:1）</span></div>
</div>

## 方块色

五个色相，大多分三级，1 级最亮、3 级最深；绿的第 3 级就是松烟。方块里的图形用墨黑或白，构建时按哪个对比度高自动选。

<div class="swatches compact" style="--cols:5">
<div style="--c:{{var:color.tile.green-1}}"><b>绿 1</b><code>{{color.tile.green-1}}</code></div>
<div style="--c:{{var:color.tile.gold-1}}"><b>金 1</b><code>{{color.tile.gold-1}}</code></div>
<div style="--c:{{var:color.tile.blue-1}}"><b>蓝 1</b><code>{{color.tile.blue-1}}</code></div>
<div style="--c:{{var:color.tile.coral-1}}"><b>珊瑚 1</b><code>{{color.tile.coral-1}}</code></div>
<div style="--c:{{var:color.tile.violet-1}}"><b>紫 1</b><code>{{color.tile.violet-1}}</code></div>
<div style="--c:{{var:color.tile.green-2}}"><b>绿 2</b><code>{{color.tile.green-2}}</code></div>
<div style="--c:{{var:color.tile.gold-2}}"><b>金 2</b><code>{{color.tile.gold-2}}</code></div>
<div style="--c:{{var:color.tile.blue-2}}"><b>蓝 2</b><code>{{color.tile.blue-2}}</code></div>
<div style="--c:{{var:color.tile.coral-2}}"><b>珊瑚 2</b><code>{{color.tile.coral-2}}</code></div>
<div style="--c:{{var:color.tile.violet-2}}"><b>紫 2</b><code>{{color.tile.violet-2}}</code></div>
<div style="--c:{{var:color.brand.primary}}"><b>松烟</b><code>{{color.brand.primary}}</code></div>
<div style="--c:{{var:color.tile.gold-3}}"><b>金 3</b><code>{{color.tile.gold-3}}</code></div>
<div style="--c:{{var:color.tile.blue-3}}"><b>蓝 3</b><code>{{color.tile.blue-3}}</code></div>
<div style="--c:{{var:color.tile.coral-3}}"><b>珊瑚 3</b><code>{{color.tile.coral-3}}</code></div>
<div style="--c:{{var:color.tile.violet-3}}"><b>紫 3</b><code>{{color.tile.violet-3}}</code></div>
</div>

## 图表色序

<div class="swatches compact" style="--cols:6">
<div style="--c:{{var:color.chart.0}}"><b>1 松烟</b><code>{{color.chart.0}}</code></div><div style="--c:{{var:color.chart.1}}"><b>2 蓝 2</b><code>{{color.chart.1}}</code></div><div style="--c:{{var:color.chart.2}}"><b>3 珊瑚 2</b><code>{{color.chart.2}}</code></div><div style="--c:{{var:color.chart.3}}"><b>4 金 3</b><code>{{color.chart.3}}</code></div><div style="--c:{{var:color.chart.4}}"><b>5 紫 2</b><code>{{color.chart.4}}</code></div><div style="--c:{{var:color.chart.5}}"><b>6 石灰</b><code>{{color.chart.5}}</code></div>
</div>

<div class="swatches compact" style="--cols:6">
<div style="--c:{{var:color.chart-dark.0}}"><b>1 绿 1</b><code>{{color.chart-dark.0}}</code></div><div style="--c:{{var:color.chart-dark.1}}"><b>2 金 1</b><code>{{color.chart-dark.1}}</code></div><div style="--c:{{var:color.chart-dark.2}}"><b>3 蓝 1</b><code>{{color.chart-dark.2}}</code></div><div style="--c:{{var:color.chart-dark.3}}"><b>4 珊瑚 1</b><code>{{color.chart-dark.3}}</code></div><div style="--c:{{var:color.chart-dark.4}}"><b>5 紫 1</b><code>{{color.chart-dark.4}}</code></div><div style="--c:{{var:color.chart-dark.5}}"><b>6 浅石灰</b><code>{{color.chart-dark.5}}</code></div>
</div>

- 上面一行是白底图表的色序，下面一行是墨黑底图表的色序。每个颜色对它的背景都到 3:1，构建时的测试会检查。
- 所有图表都按 [shadcn/ui Chart](https://ui.shadcn.com/charts) 的官方图表块（基于 Recharts）绘制：图表放在 shadcn 的 Card 里，顶部写标题和说明，底部写数据来源；报告里这张卡片换成配图框架（见“数据可视化”）。支持柱状、折线、面积、环形、雷达五种，都用实色填充。HTML 里可以交互，PDF 里是矢量图，PPT 里是同一张图表的高清图片。
- 多系列按 1→6 顺序取色，超过 6 个系列请合并为“其他”。
- 单系列图表用 **中性灰打底 + 第一色高亮关键项**，让读者一眼看到结论。
- 网格线用分隔线色，坐标文字用石灰；图下方注明“来源：…”。
- 坐标、图例和数值标签用等宽字，标题、说明和标注用正文字体。
- 数字写短：一万以上写成万、亿、万亿，保留 3 位有效数字，比如 37.8万、4570万、2.1亿；一万以下照写，比如 4500。一根纵轴只用一个单位（0、0.5万、1万）。纵轴从 0 起，按 1、2、2.5、5 乘 10 的整次方取整，最多 4 格。悬停提示里仍是原数。数据给原始数，`unit` 只写 %、元、次这类基本单位。
- 图表可以放在墨黑页上（PPT 图表页 `dark: true`），这时按墨黑底的色序取色。
- **图卡标题写结论**：写“松烟对白底的对比度最高”，不写“图表色对比度”。说明行写范围和单位。

## 主色色阶

<div class="swatches compact" style="--cols:10">
<div style="--c:{{var:color.primary-scale.50}}"><b>50</b></div><div style="--c:{{var:color.primary-scale.100}}"><b>100</b></div><div style="--c:{{var:color.primary-scale.200}}"><b>200</b></div><div style="--c:{{var:color.primary-scale.300}}"><b>300</b></div><div style="--c:{{var:color.primary-scale.400}}"><b>400</b></div><div style="--c:{{var:color.primary-scale.500}}"><b>500</b></div><div style="--c:{{var:color.primary-scale.600}}"><b>600</b></div><div style="--c:{{var:color.primary-scale.700}}"><b>700</b></div><div style="--c:{{var:color.primary-scale.800}}"><b>800</b></div><div style="--c:{{var:color.primary-scale.900}}"><b>900</b></div>
</div>

色阶只在图里用：热力图的分档、配图里重点框的底色和图解的分组线。页面背景和文字不用色阶。

## 对比度规则

| 组合 | 对比度 | 允许用法 |
|---|---:|---|
| 墨黑 {{color.light.fg}} / 白 {{color.light.bg}} | {{contrast:color.light.fg|color.light.bg}} | 所有文字 |
| 石灰 {{color.light.muted}} / 白 | {{contrast:color.light.muted|color.light.bg}} | 次要文字、注释、页码 |
| 石灰 {{color.light.muted}} / 米白 {{color.light.tint}} | {{contrast:color.light.muted|color.light.tint}} | 章节页和表头上的次要文字 |
| 白字 {{color.dark.fg}} / 墨黑 {{color.dark.bg}} | {{contrast:color.dark.fg|color.dark.bg}} | 墨黑页上的所有文字 |
| 浅石灰 {{color.dark.muted}} / 墨黑 | {{contrast:color.dark.muted|color.dark.bg}} | 墨黑页上的次要文字 |
| 松烟 {{color.brand.primary}} / 白 | {{contrast:color.brand.primary|#FFFFFF}} | 图形、图表第一个系列；不写字 |
| 金 1 {{color.tile.gold-1}} / 白 | {{contrast:color.tile.gold-1|#FFFFFF}} | 只做方块底色，不画白底图表 |

正文文字对背景不低于 4.5:1，图形和图表不低于 3:1（WCAG 2.1）。

## 要和不要

- 要：用白、米白或墨黑做底，把颜色留给方块和图表。
- 要：每份材料的封面上有一组带松烟的方块。
- 不要：整页铺品牌色，或把品牌色当作文字底色。
- 不要：彩色字，包括标题里的一个关键词和彩色大数字。
- 不要：渐变、透明度、半透明叠色，图表也不例外：面积图有几个系列就堆叠，雷达图有两个系列就只画线。
- 不要：把对白底不到 3:1 的方块色（比如金 1）用在白底图表上。

# 字体

<p class="lead">一个字族分三种角色：标题、正文和标签。都是开源字体（SIL OFL，可免费商用、可嵌入文档），中文统一用思源黑体。</p>

| 角色 | 西文 | 中文 | 字重 | 用途 |
|---|---|---|---:|---|
| 标题 Display | Inter Display Medium | 思源黑体 Medium | 500 | 封面、页标题、小标题、大数字 |
| 正文 Text | Inter Regular | 思源黑体 Regular | 400 | 正文、表格、说明；表头 500，强调 Bold |
| 标签 Mono | JetBrains Mono Regular | 思源黑体 | 400 | 眉题、日期、页码、章节号、图号、卡片标签、图表的坐标和图例、表格里的数值列和代码 |

- 标题只用 Medium，不加粗、不换色，不用全大写英文。字距收紧 1.5%，大数字收紧 3%。
- 大数字（数据条、大数字页）用标题字体；等宽字只排标签和表格里的数字，不排正文里的数字。
- PPTX 按名字找字体：标题写成 Inter Display Medium 和 Noto Sans SC Medium。`setup.sh` 会把这些字体装进用户字体目录。

## 字号层级

| 层级 | PPT（pt） | PDF A4（pt） | 行高 |
|---|---:|---:|---:|
| 封面 Display | {{type.slide-pt.display.size}} | 34 | {{type.slide-pt.display.line}} |
| 标题 Title / H1 | {{type.slide-pt.title.size}} | 20 | 1.1 至 1.3 |
| 小标题 Heading / H2 | {{type.slide-pt.heading.size}} | 14 | 1.25 至 1.4 |
| 正文 Body | {{type.slide-pt.body.size}} | 10.5 | 1.5 至 1.75 |
| 注释 Caption | {{type.slide-pt.caption.size}} | 8 | 1.4 至 1.5 |
| 眉题 Kicker（可选，等宽） | {{type.slide-pt.kicker.size}} | 8.5 | 1.2 |
| 大数字 Stat | 最大 {{type.slide-pt.stat.size}} | 22 | {{type.slide-pt.stat.line}} |

大数字页一页只放一个数，字符越少字越大：5 个字符以内用 {{type.slide-pt.stat.size}} pt，字越多越小。写 +28%，不写“增长了百分之二十八”。

## 中文排版

- 中文与英文、数字之间加半角空格：“提升 38%”、“使用 AI 工具”。
- 使用全角中文标点；数字、单位、英文用半角。
- 正文两端对齐，每行约 38 个汉字；段间距约 0.3 行。
- 强调用 **加粗**，不用彩色字、下划线、斜体（中文没有真正的斜体）。

# 方块与版式

<p class="lead">方块是 MingfeiQ 的招牌图形。8 个方块都从标志的 45° 切角变出来，按 5 种固定版式摆放，每份材料里都长一样，看多了就认得出。方块由 <code>scripts/motif.py</code> 画，PPTX、HTML 和 PDF 共用一份几何，不需要手画。</p>

## 8 个方块

<div class="blocks-panel"><img src="logo/blocks/tiles.svg" alt="8 个方块，从左到右：标志、斜角、切角、对开、台阶、半方、折角、菱形"></div>

从左到右：标志、斜角、切角、对开、台阶、半方、折角、菱形。

- 只用直角和 45° 斜边，图形画在方块中间 64% 的范围里。
- 方块用方块色或松烟铺底，里面的图形用墨黑或白，按对比度高的那个自动选，对方块至少 3:1。方块本身是招牌图形，不是数据，对页面背景不要求 3:1（比如墨黑底上的松烟方块）。
- 单个图形不代表固定含义，不拿来当图标用。
- 标志方块只放在一组方块的头或尾。

## 5 种版式

前 3 种用在 PPT 和报告，只用几块大方块；后 2 种用方块纹理（见“方块处理”），用在文章头图、社交图和其他平台的封面。


<div class="layouts">
<div class="bg-dark"><img src="logo/blocks/field.svg" alt="拼块：4、3、2、1 块排成贴角的阶梯三角"><b>拼块</b><span>4、3、2、1 块贴着一个角排成阶梯三角，标志方块在尖上。PPT 封面贴右上角，报告封面贴右下角。</span></div>
<div class="bg-light"><img src="logo/blocks/step.svg" alt="阶梯：3 块由小到大，底边对齐"><b>阶梯</b><span>3 块由小到大，底边对齐，贴右下角，标志方块最小、在头上。用在 PPT 章节页。</span></div>
<div class="bg-dark"><img src="logo/blocks/diagonal.svg" alt="对角：2 块顶角相接，沿 45° 排开"><b>对角</b><span>2 块顶角相接，沿 45° 排开，像标志的尾巴飞出去，贴右上角。用在 PPT 结束页。</span></div>
</div>

![横贯：纹理铺满，一条白条穿过中间，左端是标志，右端是两块方块，条里写一行字](templates/figures/connect.svg)

![主视觉：纹理占右侧，左侧白色面板放标题和标志](templates/figures/launch.svg)

| 版式 | 构成 | 用在 |
|---|---|---|
| 拼块 | 4、3、2、1 块贴角排成阶梯三角 | PPT 封面右上角，报告封面右下角 |
| 阶梯 | 3 块由小到大，底边对齐 | PPT 章节页右下角 |
| 对角 | 2 块顶角相接 | PPT 结束页右上角 |
| 横贯 | 纹理铺满，白条横穿中间：左端标志，中间一行字，右端两块方块 | 横幅、头图、社交图 |
| 主视觉 | 纹理占一侧（方图是上方），另一侧白色面板放标题和标志 | 文章头图、活动页、其他平台的封面 |

- 一页只用一种版式、一组方块。
- 标志和方块分占对角：方块在右上，标志在左下；方块在右下，标志在左上。
- 版式里每块的位置、图形和颜色都是固定的，不按内容换。阶梯和对角里每块颜色都不同。
- 方块贴着页面边缘，文字和图表不压在方块上。
- 内容页（目录、要点、卡片、图表、表格、引言）不放方块，颜色留给内容。

## 从功能到表现

方块的分量按场合加减。越往右，方块越多、越大；内容越需要读，越靠左。

| 档 | 页面 | 方块 |
|---|---|---|
| 1 功能 | 内容页：要点、图表、表格 | 不放 |
| 2 | PPT 结束页 | 对角，2 块 |
| 3 | PPT 章节页 | 阶梯，3 块 |
| 4 | PPT 和报告封面 | 拼块，10 块 |
| 5 | 横幅、头图 | 横贯，纹理铺满 |
| 6 表现 | 活动页、其他平台的封面 | 主视觉，纹理占一半 |

## 要和不要

<div class="dont blocks">
<div class="rotate bg-light"><img src="logo/blocks/diagonal.svg" alt="旋转后的方块"><span>× 旋转</span></div>
<div class="crop bg-light"><img src="logo/blocks/field.svg" alt="裁掉一半的方块"><span>× 裁切或放大出界</span></div>
<div class="bg-brand"><img src="logo/blocks/step.svg" alt="放在品牌色底上的方块"><span>× 放在品牌色底上</span></div>
<div class="fade bg-light"><img src="logo/blocks/step.svg" alt="半透明的方块"><span>× 加透明度</span></div>
</div>

- 不要：旋转、拉伸、裁切方块，或让图形离开方块。
- 不要：在方块里放图标、照片或文字。
- 不要：自己拼新的版式，或让阶梯、对角里的方块重复同一个颜色。
- 不要：用照片、渐变、3D 渲染或 AI 生成图代替方块。

# 方块处理

<p class="lead">方块处理是用很多小方块拼成的画面。每个小方块就是一块方块：一个方块色加 7 个图形之一（标志图形只留给标志方块），所以画面一看就是 MingfeiQ 的。它代替插画，用在这套工具以外需要配图的地方：文章和网页的头图、社交图、其他平台上的封面。报告和演示稿的封面仍用拼块。</p>

## 方块纹理

![方块纹理：小方块铺满画布，颜色沿平滑的色带过渡](templates/figures/texture.svg)

- 小方块铺满画布，短边 32 块。颜色由一张平滑的场决定，切成 8 条等面积的色带：松烟、绿 1、金 1、珊瑚 1、珊瑚 2、紫 2、蓝 2、蓝 1。松烟占八分之一，每张纹理里都有它。
- 图形按格子的位置排，颜色按色带排，都是固定算法，没有随机。同样的参数每次画出来逐字节相同，所以每张纹理的色带走向都一样，看多了就认得出。
- 纹理上不放字。要写字就用横贯或主视觉，字写在白条或白色面板上。

## 方块插画

<div class="spots">
<img src="templates/figures/spot-key.svg" alt="方块拼成的钥匙">
<img src="templates/figures/spot-ruler.svg" alt="方块拼成的尺子">
<img src="templates/figures/spot-funnel.svg" alt="方块拼成的漏斗">
<img src="templates/figures/spot-lock.svg" alt="方块拼成的锁">
</div>

从左到右：钥匙、尺子、漏斗、锁。

| 物件 | 主题 | 命令 |
|---|---|---|
| 钥匙 | 权限、授权 | `mq.py art spot --object key` |
| 尺子 | 评测、度量 | `mq.py art spot --object ruler` |
| 漏斗 | 筛选、转化 | `mq.py art spot --object funnel` |
| 锁 | 安全、合规 | `mq.py art spot --object lock` |

- 一张只拼一个物件，放在米白底中间，物件外不放东西。
- 物件和主题一一对应。新物件要先在 `scripts/treatment.py` 的 `OBJECTS` 里画好格子，再补进上表。

## 要和不要

- 要：字放在白色面板或白条上，标志放在面板里。
- 不要：一张图里同时用纹理和方块插画，或把它们叠在照片上。
- 不要：旋转、拉伸方块处理，或把纹理放大到看不清图形。
- 不要：在纹理上直接写字，或在纹理上再叠大方块（横贯右端的两块方块除外，它们画在白条上）。
- 不要：照片拼贴、渐变和发光、3D 渲染、AI 生成图、图库人物和握手、机器人、大脑、电路板光效、地球、火箭、emoji 和卡通图标。
- 我们不用照片，所以不做叠在照片上的方块处理。

## 出图

```bash
mq.py art texture -o hero.png                          # 横图 2000 × 1125
mq.py art spot --object key --size square -o key.svg    # 方图 1280 × 1280
mq.py art connect --text "一份源文件，三种格式" -o banner.png
mq.py art launch --text "一份源文件\n三种格式" -o cover.png
```

SVG 里的字写品牌字体的名字；PNG 由 Chromium 画出，字体嵌在里面，没装字体的机器上也一样。方图和横图分别构图，不从一张裁出另一张。

# 数据可视化

<p class="lead">数据图分两类。功能型是常规的柱、线、环图，求的是读得准，报告和演示的正文里大多是这一类；编辑型用一个大数字配上按数据画的色块，只讲一件事，用在演示的重点页和对外材料上。两类都只用实色，不用渐变和阴影。</p>

## 两类数据图

| | 功能型 | 编辑型 |
|---|---|---|
| 讲什么 | 一组数据，读者自己比较 | 一个结论，一眼看懂 |
| 画法 | shadcn 图表或 `Figure`，套配图框架 | 一个大数字，加贴着下边的色块、台阶或半圆环 |
| 颜色 | 图表色序，其余变浅 | 要讲的一块用强调色，其余用石灰 |
| 写法 | ```` ```chart ```` 代码块，或 `Figure` | ```` ```editorial ```` 代码块，PPT 用 `editorial` 页型 |

## 编辑型数据图

编辑型数据图取法于方块，但不用方块画：色块里没有图形。色块的高度（半圆环的角度）从零开始，和数据成比例，由 `scripts/editorial.py` 算出，不能手调。

```editorial
{"kind": "compare", "value": "{{contrast:color.brand.primary|#FFFFFF}}:1", "label": "松烟对白底的对比度，正文只要 4.5:1",
 "items": [{"name": "正文要求", "value": 4.5}, {"name": "松烟", "value": {{contrast:color.brand.primary|#FFFFFF}}}],
 "dark": true, "source": "按 WCAG 2.1 的相对亮度公式计算"}
```

```editorial
{"kind": "trend", "value": "400", "label": "主色色阶从 400 起对白底超过 4.5:1",
 "items": [{"name": "300", "value": {{contrast:color.primary-scale.300|#FFFFFF}}}, {"name": "400", "value": {{contrast:color.primary-scale.400|#FFFFFF}}},
           {"name": "500", "value": {{contrast:color.primary-scale.500|#FFFFFF}}}, {"name": "600", "value": {{contrast:color.primary-scale.600|#FFFFFF}}},
           {"name": "700", "value": {{contrast:color.primary-scale.700|#FFFFFF}}}],
 "colour": "blue-2", "source": "按 WCAG 2.1 的相对亮度公式计算"}
```

```editorial
{"kind": "part", "value": "50%", "label": "的方块色对白底不到 3:1", "share": 50, "name": "不到 3:1", "rest": "到 3:1",
 "dark": true, "colour": "gold-1", "source": "tokens.json 的 14 个方块色"}
```

```editorial
{"kind": "hero", "value": "15", "label": "tokens.json · color.tile", "caption": "方块色：松烟加 14 个，只用在图形上",
 "source": "tokens.json"}
```

| kind | 画法 | 数据 |
|---|---|---|
| `compare` 比较 | 2 到 3 块等宽色块贴着下边，靠右排；最后一块是要讲的 | `items`：名字和数值 |
| `trend` 趋势 | 3 到 6 级台阶贴着下边，靠右排，按时间顺序 | `items` |
| `part` 占比 | 贴着下边的半圆环，180° 是 100% | `share`（0 到 100），`name` 和 `rest` 是两段的名字 |
| `hero` 大数字 | 大数字压在一块数据说明块上，说明写在块里 | `caption`；`label` 写在块的底部 |

- `value` 是大数字，最多 6 个字符宽，写 +42%，不写“增长了百分之四十二”；`label` 是一行说明。
- 画布是米白，`"dark": true` 时是墨黑。要讲的那块用强调色：米白底默认松烟，墨黑底默认绿 1，`colour` 可以换成任一方块色；其余色块用石灰。
- 色块里只写一个等宽字的小标签，字色按对比度在墨黑和白之间选，必须到 4.5:1。
- 数据说明块是编辑型数据图里唯一能写字的色块。它不是方块：里面没有图形，也不算进方块版式。
- 元素可以叠放：大数字可以压在说明块上。
- 数据不合法（数值不大于 0、占比不在 0 到 100 之间、条目太多或太少）、字放不下、标签对比不够时，构建停止并说明是哪一处。

## 图卡和图号

- 报告里的图表和图片都放进同一种卡片：surface 底色、border 描边、圆角，卡片底部是图注。
- 图按出现顺序自动编号“图 1”“图 2”，图号用等宽字，后面接来源或必要的说明，正文可以写“见图 2”。
- 单独成行的图片写成 `![说明](图片.png)`，方括号里的文字是图注，也是 alt 文本，只写纯文本。用画图函数画的 SVG，alt 文本是图里的标题加上图注。没有说明的图片会让构建停止；图片后面要空一行，紧跟文字也会停止。
- 位图最多按像素宽度的一半显示，最宽到卡片宽：1680 px 宽的 2 倍图铺满卡片，800 px 宽的图显示成 400 px，不会被放大发糊。SVG 按它自己的 width 显示，比卡片宽时缩到卡片宽。
- SVG 里的文字写品牌字体的名字，网页和 PDF 都会把用到的字体子集嵌进图里，没装这些字体的机器上也一样。

## 配图框架

正文配图都用同一个框架：底色画布、图内标题、白色面板，需要时加一条结论带。这套做法来自对 Anthropic Research 正文配图原图的测量：2026 年的正文图有六成用浅色画布，三分之二在图里写标题，图表和图解的宽高比中位数是 16:9，全图用中性色，只有要强调的一处用品牌色。

![这张流程图用到了框架的每个部分：画布、标题、副标题、面板、重点框和结论带](templates/figures/flow.svg)

| 部分 | 规则 |
|---|---|
| 画布 | 整张图铺米白（{{color.light.tint}}），宽 960，默认高 540（16:9），可在 360 到 640 之间调整。面板离画布边 22。 |
| 标题 | 写这张图的结论，不写主题：写“这七个方块色对白底都不到 3:1”，不写“方块色对比度”。标题用标题字体 30 号 Medium，居中，一行写完。 |
| 副标题 | 可选，写口径、样本量或怎么读这张图，正文字体 16 号，fg 色。 |
| 面板 | 白色，圆角 14，图表和图解都画在面板里，离面板边 24。对比两三种情况时，在面板里并排放两三个分栏（`zone`）。 |
| 结论带 | 可选，一句话，放在面板底部，高 52，米白实色做底，19 号 Medium 居中。一张图最多一条。 |
| 颜色 | 框、底色和线用中性色：框填 bg 色、描边色阶 300，字用 fg 和 muted，线用 muted。数据本身按数据图表的规则取色，比如过线的柱子和点用主色、其余变浅。 |
| 重点和标注 | 一张图只有一处重点：一个重点框（主色描边、色阶 50 底，不用实心填充），或一句标注。每张图至少在图上写出一处结论：阈值线和它的含义、重点上的一句标注、线尾或柱旁的数值。 |
| 字号 | 最小 15（PDF 里约 7 pt，网页上约 13 px）；标签 15 到 17，框的名称 18。 |

图注只写图号、来源和必要的说明，结论已经在图里的标题上，不再重复。

**画法**：SVG 图用 `scripts/figures.py` 里的 `Figure` 画，不手写 SVG。它按上表放好画布、标题、面板和结论带，颜色只从 tokens 取；保存时检查布局，字、点和框超出内容区（面板往里 24）、字和字重叠、字压在框线上、连线穿过文字或框、框里的字放不下、重点超过一处、字号太小，都会停下并说明是哪一处。图表用 `chart` 代码块，在报告里自动套上同一个框架。

## 正文配图的类型

正文配图分四大类：数据图表、图解、文字、图像。下面四张表每种图一行，写清什么时候用、用什么做、要点。这些类型来自对 Anthropic Research 889 张正文配图的逐张归类，其中数据图表约占六成。

### 数据图表

| 类型 | 什么时候用 | 用什么做 | 要点 |
|---|---|---|---|
| 柱状、条形 | 比较几个类别的数值 | `chart`：`bar` `hbar` `stacked` | 类别名长或超过 6 个用条形；类别没有先后顺序就按数值排序；直接标数值；有判断标准就加 `threshold`，没过线的柱子自动变浅；堆叠最多 4 段。 |
| 折线、面积 | 数值随时间变化 | `chart`：`line` `area` | 时间放横轴；最多 4 条线；用 `note` 在转折点写一句标注；面积图只画累计量，几个系列就堆叠，实色填充。线是平滑的，但不会弯出两点之间的数据范围。 |
| 环形 | 2 到 5 个部分占整体 | `chart`：`pie` | 超过 5 个部分改用条形图；每一块都用引线写出数值，PDF 和 PPT 里也看得到；不到 3% 的块太窄，数值写在图例里。 |
| 雷达 | 同一对象在 5 到 8 个维度上的轮廓 | `chart`：`radar` | 最多 2 个系列；一个系列实色填充，两个系列只画线。 |
| 散点 | 两个数值之间的关系 | `Figure` + `Axes`，见 `scatter.svg` | 点半径 5 到 7；过线的点用主色，其余用色阶 300；标签最多 10 个，点多时只给极值和重点写；阈值线用 fg 色虚线，线下的区域铺 bg 色并写明含义。 |
| 点图、哑铃图 | 同一类别的两个值对比，比如前后、两组 | `Figure` + `Axes`，见 `dumbbell.svg` | 一端实心主色，一端空心，用框起来的图例说明；数值写在点旁，用等宽字；要讲的那一行铺色阶 50 底色。 |
| 分布 | 看一组数值的离散程度，用直方图或箱线图 | `Figure` + `Axes` | 箱体填色阶 100、描边色阶 400，中位线 2 px 主色；叠加原始点时点半径 2，用色阶 300。 |
| 热力图 | 两组类别交叉的数值 | `Figure`，见 `heatmap.svg` | 只用主色色阶 50 到 500，分 5 到 6 档，按格内显示的数值分档；格内写数值，色阶 400 以上的格子用白字；格间留 2 px 缝；行和列都写名称或色块，不只靠颜色。 |
| 地图 | 按地区比较 | `Figure` | 用等大方块拼的瓦片地图，不画真实地形；主色色阶分 4 档；图例写清每档的区间。 |
| 树图、桑基 | 很多部分占整体，或从一组类别流到另一组 | `Figure` | 少用。树图在部分超过 5 个时代替环形；桑基的流带用色阶 200，要讲的那条用主色。 |

![来源：按 tokens.json 计算](templates/figures/scatter.svg)

![来源：按 tokens.json 计算](templates/figures/dumbbell.svg)

![来源：按 tokens.json 计算](templates/figures/heatmap.svg)

### 图解

| 类型 | 什么时候用 | 用什么做 | 要点 |
|---|---|---|---|
| 流程图 | 有先后顺序的步骤 | `Figure`，见 `flow.svg` | 只走一个方向，从左到右或从上到下；最多 12 个框；框上方可以写“第 1 步”；一起发生的几步用虚线分组框起来。 |
| 架构图 | 系统由哪些部分组成、怎么连接 | `Figure`，见 `arch.svg` | 每一方（你的、我们的、外部的）一栏铺 bg 色，栏名写在上方；连线上写它做什么（读取、写出、调用），同一种连线写一次，协议和文件名用等宽字。AWS 架构图用 AWS 官方图标，其余元素按下表。 |
| 时间线 | 里程碑和计划 | `Figure` | 横向 1 px 时间轴，年份用等宽字；里程碑是半径 6 的圆点，已发生的实心、计划的空心，用竖线标出“今天”。 |
| 层级图 | 分类、组织结构 | `Figure` | 从左到右展开，最多 3 层，框和流程图一样。 |
| 概念示意图 | 解释一个机制，图表和流程图都不合适时 | `Figure` | 用框、分组和少量文字讲一件事；不画写实图标和人物。 |

![来源：scripts/mq.py 和 templates/report/](templates/figures/arch.svg)

| 元素 | 数值 |
|---|---|
| 框 | 圆角 8，填 bg 色，1.2 px 色阶 300 描边；第一行是名称，18 号半粗；下面一句说明，15 号 muted 色；代码名、文件名放最后一行，15 号等宽字。 |
| 重点框 | 1.8 px 主色描边，填色阶 50，名称和代码名用主色；一张图最多 1 个，算作这张图唯一的重点。 |
| 分栏 | 铺 bg 色、圆角 10 的区域，栏名 16 号半粗写在区域上方。 |
| 分组和边界 | 1 px 虚线框，色阶 300，圆角 12；组名写在框内左上角，15 号 muted 色。 |
| 连线 | 1.3 px，muted 色，空心尖角箭头；只画直线和直角折线，不画曲线；连线上的字 15 号 muted 色。 |

### 文字

| 类型 | 什么时候用 | 用什么做 | 要点 |
|---|---|---|---|
| 对话、模型输出 | 展示人和模型的往来，6 轮以内 | `Figure.bubble`，见 `transcript.svg` | 每轮上方写角色（用户、助手、构建）；原话不改，省略处写“……”；要讲的那一轮用重点样式；命令输出用等宽字。超过 6 轮的对话改用引用块，每轮一段，段首加粗写角色。 |
| 代码、命令、日志 | 展示要执行或已经输出的内容 | 代码块 | 不贴终端截图；长输出只留相关的几行。 |
| 表格 | 精确数值、多维对比 | Markdown 表格 | 数值列右对齐，自动用等宽字；变化值写成 ▲0.15、▼1.76，不只靠颜色；最多 7 列。 |
| 文字卡片 | 并列比较两三种做法，或给一个要点 | 表格或提示框 | 并列比较用表格，单个要点用引用块写成提示框。 |
| 文本高亮 | 标出一段文字里的哪些词有特别含义 | `Figure` | 只用主色色阶 100、200、300 三档底色，图注写清每档的含义。 |

![来源：copy_lint 对 example-report.md 的输出](templates/figures/transcript.svg)

### 图像

| 类型 | 什么时候用 | 用什么做 | 要点 |
|---|---|---|---|
| 截图 | 产品和界面 | PNG，2 倍分辨率 | 只截应用内容，不带浏览器边框和桌面；用 2 px 主色矩形框出要看的地方，要说的不止一处时在框旁写 1、2、3；账号 ID、邮箱、密钥、内部域名用 fg 色实心块盖住，不用模糊；不加阴影和设备外框；一份文档里的截图都用浅色界面或都用深色界面。截图不套配图框架，图注写清它说明了什么。 |
| 照片 | 真实的现场和设备 | JPG，长边 2000 px，质量 85 | 保持原色，不加滤镜；拍到人要先征得同意；只放在正文里，不做装饰。 |
| 动图 | 不用 | 2 到 4 张静态截图 | 按步骤各放一张图；PDF 里动图只显示第一帧。 |

## 导出规格

| 类型 | 格式 | 尺寸 |
|---|---|---|
| 方块处理 | SVG，或 PNG（`mq.py art`） | 方图 1280 × 1280，横图 2000 × 1125 |
| 编辑型数据图 | 报告里内嵌 SVG，PPT 里是原生形状 | 960 × 540 |
| 图解和 SVG 图表 | SVG，用 `Figure` 画 | 宽 960，高 360 到 640（默认 540），文字不小于 15 |
| 截图、PNG 图表 | PNG | 宽至少 1680 px（网页卡片内容宽 840 px 的 2 倍，在 PDF 里约 270 dpi） |
| 照片 | JPG | 长边 2000 px |

网页版会把图片嵌进 HTML，每张图最好不超过 1 MB。

# 版式

<p class="lead">PPT 和 HTML 演示稿共用一套 16:9 网格，PDF 报告用 A4。</p>

## PPT（16:9，13.33 × 7.5 英寸）

- 左右边距 0.75 in，顶部 0.6 in，底部 0.5 in；12 栏网格，栏间距 0.25 in。
- 固定元素：左上角标志，右上角页码 `03 / 12`，右下角演示标题。页码用等宽字，标题用正文字体，都用次要文字色。封面和结束页的方块在右上角，标志就放左下角。
- 封面右上角是拼块，章节页右下角是阶梯，结束页右上角是对角，见“方块与版式”。
- 节奏：墨黑封面 → 白底内容页 → 米白章节页 → 墨黑重点页（大数字、编辑型数据图）→ 墨黑结尾页。不整页铺品牌色。
- 每页结构：标题（一句话结论）→ 内容区。标题整句同色，不给词上色。眉题可选，用等宽字，一份演示里最多用两三次。

可用的页面类型：封面、目录、章节、要点、卡片（2 至 4 列）、图表、表格、大数字、编辑型数据图、引言、结尾。编辑型数据图铺满整页，页上只留标志和页码。

## PDF（A4）

- 页边距：上 24 mm、下 20 mm、左右 22 mm。
- 页眉：标志和文档类型；页脚：文档标题和页码 `2 / 8`。
- 每个一级标题新起一页，自动编号 `01`。
- 组件：导语、数据条、提示框（引用块）、图表、图片、表格、代码块。

## 网页版报告

- 正文栏宽 680 px，正文直接放在页面底色上；图表和图片的卡片加宽到 880 px，和封面同宽。
- 目录可选：front matter 写 `toc: true` 时，宽屏左侧显示编号目录，滚动时标出当前一节；默认不显示，PDF 里也没有。
- 站点：front matter 写 `web: site` 时，网页版是一个站点。左侧固定菜单，一章一屏；每节标题在左三分之一，文字在右三分之二，色板和图横跨整宽；页底有上一章、下一章，窄屏时菜单收进「菜单」按钮。本规范的网页版就是这样。
- 站点菜单只有两条左边线：标志、版本号、章节编号和「下载 PDF」在一条，章名和小节名在另一条。正在读的小节，编号列里出现一个松烟小方块。

# 文案

<p class="lead">文案要让读者一眼看出这份文档讲的是什么，凭什么可信。下面这些规则来自 taste-skill 的文案规范，<code>mq.py</code> 构建前会用 <code>copy_lint.py</code> 检查一遍，出现 FAIL 就停止构建。</p>

## 写法

- **标题写结论或名称**；图的标题（图表卡片和 `Figure` 的标题）只写结论，里面要有具体的名词或数字，例如“松烟对白底的对比度是 {{contrast:color.brand.primary|#FFFFFF}}:1”。不写“三阶段方法，6 个月见效”这种两段式口号。
- **数字必须有来源**，写进句子里并带单位。没有来源的百分比、客户数、案例和引言一律不写。
- **不加“示例数据”“仅供参考”之类的标注。** 没有真实数据，就不放这张图表或这个数字。
- **用事实代替形容词。** 不写“专业”“高效”“用心”，改写成它们指向的具体事实。
- **结尾页不写口号**，放联系方式或下一步。
- **只写真实的联系方式。** 网址、邮箱、电话没有确定之前就不写。

## 每份文档的用量上限

| 写法 | 上限 | 例子 |
|---|---:|---|
| 两段式标题 | 1 | “瓶颈不在模型，而在数据与组织” |
| “不是……而是……”“而非”这类对比句 | 2 | “重点不是工具，而是流程” |
| 冒号揭晓式标题 | 1 | “节省来自哪里：客服问答” |
| 眉题 | 2 至 3 | 标题上方的小标签 |
| 数据条 | 只放算出来或有来源的数字 | 本规范的对比度 |

## 禁用词

`赋能` `抓手` `闭环` `底层逻辑` `打通` `全链路` `一站式` `无缝` `极致` `颠覆` `革命性` `重塑` `引领` `助力` `赛道` `沉淀` `心智` `护城河` `降本增效`，以及“在当今……时代”“随着……的快速发展”“让……成为可能”这类开头。完整列表见 `scripts/copy_lint.py`。

# 工具与文件

<p class="lead">颜色、字体和 PPT 字号都定义在 <code>tokens/tokens.json</code>；<code>tokens.css</code>、标志、示例和配色变体由脚本从它生成。本规范里的色值和对比度也从这里读取。<code>templates/</code> 下的 HTML 和 PDF 样式表是手写的，改字号或版式时要同步修改。</p>

## 一份内容，三种格式

每份内容只写一次：演示稿输出 **PPT、HTML、PDF**，报告输出 **HTML 和 PDF**（需要 PPT 时另写一份演示稿）。

| 内容 | 写法 | 输出 |
|---|---|---|
| 演示 / 提案 | JSON 页面描述（参考 `templates/deck/example-deck.json`） | `mq.py deck`，生成 .pptx、.html 和 .pdf |
| 报告 / 文档 | Markdown（参考 `templates/report/example-report.md`） | `mq.py report`，生成 .html 和 .pdf |
| 图表 | 在 JSON 或 Markdown 的 ```` ```chart ```` 里写图表描述 | shadcn 图表，三种格式共用 |
| 编辑型数据图 | Markdown 的 ```` ```editorial ```` 代码块，或 PPT 的 `editorial` 页型 | `scripts/editorial.py`，三种格式共用一份几何 |
| 方块处理 | `mq.py art texture/spot/connect/launch` | SVG 或 PNG |
| 网页组件 | 引用 `tokens/tokens.css`，使用 `--mq-*` 变量 | |
| 头像 / 图标 | `logo/png/` 下的 PNG | |

HTML 是单个文件，CSS、JS、标志和字体都内嵌在里面，中文的思源黑体也按用到的字嵌进去，可以直接发给别人。

## 字体文件

字体文件在 `fonts/`（西文）。运行一次 `bash setup.sh`，它会把这些字体和思源黑体 [Noto Sans SC](https://github.com/notofonts/noto-cjk) 的 Regular、Medium、Bold 装进用户字体目录。构建网页和 PDF 时，思源黑体从这个目录读取，没装会停止构建。`fonts/` 里的 Space Grotesk Bold 只用来生成字标，不排文字。
