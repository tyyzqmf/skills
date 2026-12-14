# Copy and numbers

Interface copy names things and reports facts. AI drafts fill the space with greetings, slogans and adjectives instead; each one costs a reading second and says nothing.

## Rules

- **Names are business nouns, 1–3 words.** `REVENUE PERFORMANCE OVERVIEW` → `Revenue`; `智能 AI 实时订单概览` → `本周订单`. If the card's content explains the title, the title can be shorter.
- **Delete what carries no information:** welcome subtitles, "This is your overview", "一键开启高效未来". A greeting can stay if it is short and plain (`早上好，陈明`, `Morning, Arthur`).
- **No exclamation marks** in labels, titles, buttons and status text. A confirmation reads calmer without one (`已保存`).
- **No "AI" prefix** on things that are just data (`AI 订单总数` → `订单数`). Name the AI feature only where the user chooses or controls it.
- **Status words are standard terms:** `已完成 / 进行中 / 未开始 / 已逾期 / 已取消`; in English `Done`, `In progress`, `Not started`, `Overdue`. Never emoji as status.
- **Buttons start with the verb and name the object:** `导出报表`, `新建订单`, `Export report`. Not `点击这里`, `确定` where a specific word fits (`删除 3 个文件`).
- **Ranges and comparisons beat adjectives:** a heatmap legend `500 · 1,000 · 2,000 · 3,000+` instead of `低 · 中 · 高 · 爆火🔥`; `较上周 +12.4%` instead of `表现优异`.
- **Errors say what happened and what to do:** `网络连接失败，请检查网络后重试`, not `出错了！`.
- **Empty states say what will appear and offer one action:** `还没有订单。新建订单后会显示在这里。` plus a `新建订单` button.
- **One case style per product.** English UI: sentence case by default (`Weekly traffic`), the style most current design systems use. ALL CAPS only for tiny labels (11–12px, tertiary colour, `tracking-wide`).
- **One form of address per product:** `你` or `您`, not both.
- **Only the user's facts.** Comparisons, timestamps, targets and subtitles the user didn't give stay out, or appear as clearly marked placeholders that the reply points out. Sample rows in a table are fine when the user asked for them.

## Filler words

Delete or replace with the fact they stand in for.

**Chinese:** 赋能、一站式、全链路、全方位、智能洞察、智能化、AI 驱动、数智化、无缝、极致、颠覆、革命性、重塑、引领、助力、打造、开启、尽在掌握、全面掌控、一键开启、元气满满、继续加油、超级、爆火。

**English:** AI-powered, AI-driven, empower, all-in-one, holistic, synergy, seamless, supercharge, unlock the power of, next-gen, cutting-edge, revolutionary, game-changing, effortless, comprehensive insights, business intelligence (as a label).

**Before and after:**

| Where | AI draft | Rewritten |
|---|---|---|
| Greeting | `👋 欢迎回来，陈总！！✨ 赋能您的一站式 AI 智能商业洞察` | `早上好，陈明` |
| Card title | `✨ 智能营收表现全览` | `营收趋势` |
| KPI | `TOTAL USERS 🔥 +2.8%!!` | `Users` · `21,230` · `+2.8%` |
| Search | `Search AI workspace...` | `搜索` / `Search` |
| Status | `Done ✅` / `Wait ⏳` | `已完成` / `进行中` |
| Action | `🚀 查看完整 AI 智能报告` | `查看报告` |

## Numbers

- **Tabular figures** (`font-variant-numeric: tabular-nums`, Tailwind `tabular-nums`) on every number that changes (counters, timers, live values) or sits in a column, so digits line up and text beside them doesn't shift when the value updates.
- **Format with `Intl.NumberFormat`** instead of string concatenation: thousands separators (`12,345` in `zh-CN` and `en`), currency (`¥86,420.50`), compact large numbers where precision doesn't matter (`1.2万`, `12K`).
- **Consistent decimals per column and per kind:** within a column or a row of KPIs, percentages to one decimal (`1.8%`, `+12.4%`) and money to two. A column mixing `880` and `1,722.5` looks broken.
- **Signs and arrows** follow one style on the whole screen: `+12.4%` / `-3.1%` (`Intl.NumberFormat` with `signDisplay: "exceptZero"` gives exactly that), or ▲ ▼; colour is a secondary signal, never the only one, and follows good and bad for the business (a falling refund rate is good news).
- **Currency symbol and unit** one step smaller or lighter than the number, so the eye reads the number first.
- **Large KPI numbers** right next to their comparison: `86,420.50` and below it `较昨日 +6.2%`.
- **Plurals in English** with `Intl.PluralRules` (`1 member`, `2 members`), not `1 members`.
- **Time:** relative (`3 分钟前`) for the last week, then an absolute date (`12月7日`, `2026-12-07`); `340 天前` is unreadable.
