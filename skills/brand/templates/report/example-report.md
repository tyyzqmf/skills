---
title: 品牌色对比度检查
subtitle: 哪些颜色可以画图表，哪些只能做方块
author: MingfeiQ
date: 2026.12
footer: 品牌色对比度检查
---

# 检查方法

<p class="lead">这份报告检查 MingfeiQ 的图表色和方块色在白底和墨黑底上的对比度，用来决定每个颜色能不能画图表。</p>

对比度按 WCAG 2.1 的相对亮度公式计算，范围从 1:1 到 21:1。文字只用墨黑、白和石灰，正文对背景不低于 4.5:1；图表的柱子、线和点这类图形，对背景不低于 3:1。下面所有数值都由 `tokens.json` 里的色值直接算出，改了颜色，重新构建这份报告，数值会跟着更新。

<div class="stats">
<div><b>{{contrast:color.brand.primary|#FFFFFF}}:1</b><span>松烟 {{color.brand.primary}} 对白底</span></div>
<div><b>{{contrast:color.light.muted|color.light.bg}}:1</b><span>石灰 {{color.light.muted}} 对白底</span></div>
<div><b>{{contrast:color.tile.gold-1|#FFFFFF}}:1</b><span>金 1 {{color.tile.gold-1}} 对白底</span></div>
</div>

# 检查结果

<p class="lead">结果分三部分：白底的六个图表色，十四个方块色，以及墨黑底上的文字和图表色。</p>

## 白底图表色

白底图表按松烟、蓝 2、珊瑚 2、金 3、紫 2、石灰的顺序取色。六个颜色对白底都超过 4.5:1，所以图表上的标注直接用系列色也看得清。

```chart
{"chart": "hbar",
 "categories": ["松烟", "蓝 2", "珊瑚 2", "金 3", "紫 2", "石灰"],
 "series": [{"name": "对白底的对比度", "values": [{{contrast:color.chart.0|#FFFFFF}}, {{contrast:color.chart.1|#FFFFFF}}, {{contrast:color.chart.2|#FFFFFF}}, {{contrast:color.chart.3|#FFFFFF}}, {{contrast:color.chart.4|#FFFFFF}}, {{contrast:color.chart.5|#FFFFFF}}]}],
 "labels": true, "threshold": {"value": 3, "label": "图形 3:1"},
 "card": {"title": "六个白底图表色都超过 3:1", "description": "白底图表色对白底的对比度"},
 "source": "按 WCAG 2.1 的相对亮度公式计算"}
```

## 方块色

方块色共十四个，另加松烟。其中七个浅色对白底不到 3:1，画在白底图表上会看不清，只用作方块的底色，方块里的图形用墨黑。

```chart
{"chart": "hbar",
 "categories": ["绿 1", "绿 2", "金 1", "金 2", "蓝 1", "珊瑚 1", "紫 1"],
 "series": [{"name": "对白底的对比度", "values": [{{contrast:color.tile.green-1|#FFFFFF}}, {{contrast:color.tile.green-2|#FFFFFF}}, {{contrast:color.tile.gold-1|#FFFFFF}}, {{contrast:color.tile.gold-2|#FFFFFF}}, {{contrast:color.tile.blue-1|#FFFFFF}}, {{contrast:color.tile.coral-1|#FFFFFF}}, {{contrast:color.tile.violet-1|#FFFFFF}}]}],
 "labels": true, "threshold": {"value": 3, "label": "图形 3:1"},
 "card": {"title": "这七个方块色对白底都不到 3:1", "description": "七个浅色方块色对白底的对比度"},
 "conclusion": "它们只做方块底色，不画白底图表",
 "source": "按 WCAG 2.1 的相对亮度公式计算"}
```

七个浅色方块色正好占十四个方块色的一半：

```editorial
{"kind": "part", "value": "50%", "label": "的方块色对白底不到 3:1", "share": 50, "name": "不到 3:1", "rest": "到 3:1",
 "dark": true, "colour": "gold-1", "source": "tokens.json 的 14 个方块色"}
```

## 墨黑底

深色页面的背景是墨黑 {{color.dark.bg}}。白底的图表色在这里太暗，所以墨黑底图表换一组亮色，从绿 1 开始。

| 用途 | 色值 | 对比度 | 说明 |
|---|---|---:|---|
| 正文 | {{color.dark.fg}} | {{contrast:color.dark.fg|color.dark.bg}} | 所有文字 |
| 次要文字 | {{color.dark.muted}} | {{contrast:color.dark.muted|color.dark.bg}} | 注释、页码 |
| 图表色 1 | {{color.chart-dark.0}} | {{contrast:color.chart-dark.0|color.dark.bg}} | 第一个系列、条目符号 |
| 图表色 2 | {{color.chart-dark.1}} | {{contrast:color.chart-dark.1|color.dark.bg}} | 第二个系列 |

> **结论** 文字只用墨黑、白和石灰。白底图表用松烟开头的六个颜色，墨黑底图表用绿 1 开头的六个颜色。其余颜色只做方块。

# 怎么用到文档里

PPT、HTML 和 PDF 都从同一份 token 取色，所以只要按上面的结论选颜色，三种格式的效果是一致的。图表写在标记为 `chart` 的代码块里。`card.title` 写这张图的结论，`threshold` 画阈值线，`note` 在重点上写一句标注。第一张柱状图只留两个类别，再换上金 1，是这样：

```json
{"chart": "hbar",
 "categories": ["松烟", "金 1"],
 "series": [{"name": "对白底的对比度", "values": [9.6, 1.7]}],
 "labels": true, "threshold": {"value": 3, "label": "图形 3:1"},
 "card": {"title": "金 1 不能画白底图表"}}
```

改品牌色时，先改 `tokens.json`，再运行 `build_all.sh`。这份报告和品牌规范里的数值会一起更新。
