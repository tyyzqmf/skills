"""Fast checks for the brand toolkit (no browser). Run: .venv/bin/python -m unittest discover tests"""
from __future__ import annotations

import itertools
import json
import os
import re
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

BRAND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BRAND / "scripts"))

import brandlib  # noqa: E402
import copy_lint  # noqa: E402
import htmlkit  # noqa: E402
import mq  # noqa: E402


# Tests that start Chromium. The CI runner sets MQ_NO_BROWSER=1: its Chromium can't get a sandbox, and the
# toolkit never runs one without it. scripts/check.py runs them on a dev machine, where setup.sh wants Chromium.
needs_browser = unittest.skipIf(os.environ.get("MQ_NO_BROWSER"), "MQ_NO_BROWSER is set: no sandboxed Chromium here")


def lint_text(text: str, suffix: str = ".md") -> dict[str, list[str]]:
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / f"doc{suffix}"
        f.write_text(text, encoding="utf-8")
        return {x.id: x.hits for x in copy_lint.lint_file(f) if x.level == "FAIL"} | {
            f"warn:{x.id}": x.hits for x in copy_lint.lint_file(f) if x.level == "WARN"}


def png(width: int = 1680, height: int = 900) -> bytes:
    """The start of a PNG: enough for the report to read its size."""
    return b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" + width.to_bytes(4, "big") + height.to_bytes(4, "big") + b"\x08\x02\x00\x00\x00"


def slot_specs(body: str) -> list[dict]:
    """The chart specs in a report body, read back from their slots."""
    import re

    return [json.loads(s.replace("<\\/", "</")) for s in
            re.findall(r'data-mq-chart><script type="application/json">(.*?)</script>', body, re.S)]


class CopyLint(unittest.TestCase):
    def test_shipped_sources_have_no_fail(self):
        for f in ("guidelines.md", "templates/report/example-report.md", "templates/deck/example-deck.json"):
            fails = [x for x in copy_lint.lint_file(BRAND / f) if x.level == "FAIL"]
            self.assertEqual(fails, [], f)

    def test_quoted_banned_word_is_a_mention(self):
        self.assertNotIn("slop-word", lint_text("规则：不写“赋能”。"))
        self.assertIn("slop-word", lint_text("我们赋能客户。"))

    def test_overlapping_virtue_words_count_once(self):
        found = lint_text("我们值得信赖，有温度。")
        self.assertNotIn("virtue", found)  # 2 hits is a WARN, not a FAIL
        self.assertEqual(len(found["warn:virtue"]), 2)

    def test_markdown_image_is_not_an_exclamation(self):
        self.assertNotIn("warn:exclaim", lint_text("![图](a.png)"))

    def test_deck_contacts_and_table_cells_are_read(self):
        deck = {"slides": [{"type": "closing", "contacts": ["hi@fake.com"]},
                           {"type": "table", "title": "t", "columns": ["a"], "rows": [["赋能"]]}]}
        found = lint_text(json.dumps(deck, ensure_ascii=False), ".json")
        self.assertIn("slop-word", found)
        self.assertIn("warn:contact", found)


    def test_chart_card_text_is_read_in_decks_and_reports(self):
        chart = {"chart": "bar", "categories": ["a"], "series": [{"name": "s", "values": [1]}],
                 "card": {"title": "t", "description": "示例数据"}, "source": "赋能"}
        deck = {"slides": [{"type": "chart", "title": "x", **chart}]}
        md = "# x\n\n```chart\n" + json.dumps(chart, ensure_ascii=False).replace("[1]", "[{{contrast:color.chart.0|#FFFFFF}}]") + "\n```\n"
        for found in (lint_text(json.dumps(deck, ensure_ascii=False), ".json"), lint_text(md)):
            self.assertIn("sample-note", found)
            self.assertIn("slop-word", found)


    def test_text_inside_framed_svg_figures_is_read(self):
        import figures

        with tempfile.TemporaryDirectory() as td:
            figures.Figure("我们赋能客户").save(Path(td) / "f.svg")
            (Path(td) / "doc.md").write_text("# x\n\n![来源：x](f.svg)\n", encoding="utf-8")
            fails = {x.id for x in copy_lint.lint_file(Path(td) / "doc.md") if x.level == "FAIL"}
        self.assertIn("slop-word", fails)

    def test_chart_annotations_are_read(self):
        chart = {"chart": "bar", "categories": ["a"], "series": [{"name": "s", "values": [1]}],
                 "note": {"at": 0, "text": "我们赋能客户"}, "conclusion": "示例数据"}
        found = lint_text("# x\n\n```chart\n" + json.dumps(chart, ensure_ascii=False) + "\n```\n")
        self.assertIn("slop-word", found)
        self.assertIn("sample-note", found)


class Placeholders(unittest.TestCase):
    def test_contrast_and_values(self):
        self.assertEqual(brandlib.token_placeholders("{{contrast:#000000|#FFFFFF}}"), "21.0")
        self.assertEqual(brandlib.token_placeholders("{{color.brand.primary}}"),
                         brandlib.load_tokens()["color"]["brand"]["primary"].lower())

    def test_var_maps_to_defined_css_variables(self):
        css = (BRAND / "tokens" / "tokens.css").read_text(encoding="utf-8")
        for path, var in (("color.light.bg", "--mq-bg"), ("color.dark.bg", "--mq-dark-bg"),
                          ("color.chart.0", "--mq-chart-1"), ("color.primary-scale.200", "--mq-primary-200")):
            self.assertEqual(brandlib.token_placeholders(f"{{{{var:{path}}}}}"), f"var({var})")
            self.assertIn(f"{var}:", css)

    def test_bad_paths_stop(self):
        for bad in ("{{color.brand.primay}}", "{{var:color.dark.tint}}", "{{var:font.body}}"):
            with self.assertRaises(SystemExit, msg=bad):
                brandlib.token_placeholders(bad)

    def test_backslash_keeps_a_placeholder_literal(self):
        self.assertEqual(brandlib.token_placeholders(r"\{{contrast:a|b}}"), "{{contrast:a|b}}")

    def test_skill_text_renders(self):
        out = brandlib.token_placeholders((BRAND / "templates" / "skill" / "SKILL.src.md").read_text(encoding="utf-8"))
        self.assertIn(brandlib.load_tokens()["color"]["brand"]["primary"].lower(), out)

    def test_committed_skill_md_matches_tokens(self):
        import render_skill

        for path, text in render_skill.rendered().items():
            self.assertEqual(path.read_text(encoding="utf-8"), text, f"{path.name} is stale: run scripts/build_all.sh")

    def test_contents_list_skips_code_and_needs_front_matter(self):
        import render_skill

        src = "---\ntitle: t\n---\n\n# A\n## a1\n```sh\n# not a heading\n```\n# B\n"
        self.assertIn("目录\n\n- A：a1\n- B\n\n# A", render_skill.with_contents(src))
        with self.assertRaises(SystemExit):
            render_skill.with_contents("# A\n")

    def test_guidelines_leave_no_placeholder(self):
        out = brandlib.token_placeholders((BRAND / "guidelines.md").read_text(encoding="utf-8"))
        self.assertNotIn("{{", out)


class Charts(unittest.TestCase):
    base = {"categories": ["a", "b"], "series": [{"name": "s", "values": [1, 2]}]}

    def test_kinds_map_to_renderer_flags(self):
        self.assertEqual(htmlkit.normalize_chart({**self.base, "chart": "hbar"})["horizontal"], True)
        self.assertEqual(htmlkit.normalize_chart({**self.base, "chart": "stacked"})["type"], "bar")
        spec = htmlkit.normalize_chart({**self.base, "chart": "bar", "highlight": "last", "title": "x", "native": True})
        self.assertEqual(spec, {"type": "bar", **self.base, "highlight": "last"})

    def test_card_text_reaches_the_renderer(self):
        card = {"title": "季度营收", "description": "单位：万元"}
        spec = htmlkit.normalize_chart({**self.base, "chart": "bar", "card": card, "source": "财务报表"})
        self.assertEqual((spec["card"], spec["source"]), (card, "财务报表"))

    def test_bad_specs_stop(self):
        bad = [{**self.base, "chart": "donut"},
               {**self.base, "chart": "bar", "series": [{"name": "s", "values": [1]}]},
               {**self.base, "chart": "bar", "series": [{"name": "s", "values": [1, "2"]}]},
               {**self.base, "chart": "bar", "highlight": 2},
               {**self.base, "chart": "bar", "card": "标题"},
               {**self.base, "chart": "bar", "card": {"title": "x", "footer": "y"}},
               {**self.base, "chart": "bar", "source": 3},
               {**self.base, "chart": "bar", "figure": 2},
               {"chart": "bar", "categories": ["a"]}]
        for spec in bad:
            with self.assertRaises(SystemExit, msg=spec):
                htmlkit.normalize_chart(spec)

    def test_annotation_fields_reach_the_renderer(self):
        extra = {"threshold": {"value": 1.5, "label": "线"}, "note": {"at": "last", "text": "这里"}, "conclusion": "结论"}
        spec = htmlkit.normalize_chart({**self.base, "chart": "line", **extra})
        self.assertEqual({k: spec[k] for k in extra}, extra)

    def test_bad_annotations_stop(self):
        bad = [{"chart": "pie", "threshold": {"value": 1}},
               {"chart": "bar", "threshold": {"value": "1"}},
               {"chart": "bar", "threshold": {"value": 1, "color": "red"}},
               {"chart": "bar", "note": {"at": 2, "text": "x"}},
               {"chart": "bar", "note": {"at": 0, "text": " "}},
               {"chart": "stacked", "note": {"at": 0, "text": "x"}},
               {"chart": "bar", "note": {"at": 0, "text": "x"}, "highlight": 1},
               {"chart": "bar", "note": {"at": 0, "text": "x"}, "series": [{"name": "s", "values": [1, 2]}] * 2},
               {"chart": "bar", "categories": ["a", "a"], "note": {"at": 1, "text": "x"}},
               {"chart": "bar", "conclusion": ""}]
        for extra in bad:
            with self.assertRaises(SystemExit, msg=extra):
                htmlkit.normalize_chart({**self.base, **extra})
        htmlkit.normalize_chart({**self.base, "chart": "bar", "note": {"at": 1, "text": "x"}, "highlight": 1})
        htmlkit.normalize_chart({**self.base, "chart": "bar", "note": {"at": 1, "text": "x"}, "highlight": "last"})

    def test_area_and_radar_are_solid(self):
        import re

        src = (BRAND / "charts" / "src" / "mq-charts.tsx").read_text(encoding="utf-8")
        self.assertNotIn("linearGradient", src)
        self.assertNotIn("linearGradient", (BRAND / "charts" / "dist" / "mq-charts.js").read_text(encoding="utf-8"))
        for v in re.findall(r"fillOpacity=\{([^}]*)\}", src):
            self.assertEqual(v, "1")

    def test_chart_lines_are_solid_and_nothing_casts_a_shadow(self):
        # shadcn draws the card ring, footer, grid and tooltip border translucent, and the tooltip with a shadow
        ui = BRAND / "charts" / "src" / "components" / "ui"
        for f in ("card.tsx", "chart.tsx"):
            src = (ui / f).read_text(encoding="utf-8")
            self.assertEqual(re.findall(r"[\w-]+/\d+\b", src), [], f)
            self.assertNotIn("shadow", src, f)
        css = (BRAND / "charts" / "dist" / "mq-charts.css").read_text(encoding="utf-8")
        # no shadow utility, with or without a variant (a bare word in src/ generates one), and no
        # translucent colour: Tailwind compiles every /NN and arbitrary alpha to color-mix
        self.assertNotRegex(css, r"\.(?:[\w-]+\\:)*(?:drop-)?shadow[\w-]*[:{]")
        self.assertNotIn("color-mix", css)

    def test_lines_never_bend_past_the_data(self):
        # a natural spline overshoots between points; monotone stays inside them
        self.assertNotIn('type="natural"', (BRAND / "charts" / "src" / "mq-charts.tsx").read_text(encoding="utf-8"))

    @needs_browser
    def test_functional_charts_short_numbers_mono_axes_and_slice_values(self):
        import deck_html
        import report
        from playwright.sync_api import sync_playwright

        charts = [
            {"chart": "line", "categories": ["a", "b", "c"], "yAxis": True, "labels": True,
             "series": [{"name": "x", "values": [50000, 378000, 262000]}, {"name": "y", "values": [1, 2, 3]}]},
            {"chart": "stacked", "categories": ["a", "b"], "yAxis": True,
             "series": [{"name": "x", "values": [4103, 1145]}, {"name": "y", "values": [0, 102]}]},
            {"chart": "bar", "categories": ["a", "b"], "yAxis": True, "series": [{"name": "x", "values": [19000, 800]}]},
            {"chart": "pie", "categories": ["a", "b", "c", "d"], "series": [{"name": "x", "values": [60, 25, 15, 0.5]}],
             "center": {"value": "38", "label": "项"}},
        ]
        src = "---\ntitle: t\n---\n\n" + "".join(
            f"```chart\n{json.dumps({**c, 'card': {'title': f'图{i}的结论'}})}\n```\n\n" for i, c in enumerate(charts))
        # the same pie on a slide beside a takeaway, where the ring is drawn small
        slide = {"type": "chart", "title": "墨黑页上的环形图", "dark": True, **charts[3],
                 "takeaway": {"value": "38", "label": "项"}}
        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "c.md").write_text(src, encoding="utf-8")
            report.build(Path(td) / "c.md", Path(td) / "c", {"html"})
            deck_html.build({"slides": [slide]}, Path(td) / "d", {"html"})
            with sync_playwright() as pw:
                browser = htmlkit.launch(pw)
                pg = browser.new_page(viewport={"width": 1280, "height": 800})
                pg.add_init_script("window.MQ_STATIC = true")
                got = []
                for page in ("c.html", "d.html"):
                    pg.goto((Path(td) / page).as_uri())
                    pg.wait_for_function("window.MQ_CHARTS_READY === true", timeout=20000)
                    got += pg.evaluate("""() => [...document.querySelectorAll('[data-mq-chart]')].map(el => {
                        const svg = el.querySelector('svg.recharts-surface').getBoundingClientRect();
                        const ticks = [...el.querySelectorAll('.recharts-yAxis-tick-labels .recharts-cartesian-axis-tick-value')];
                        return {
                          ticks: ticks.map(t => t.textContent),
                          clipped: ticks.filter(t => t.getBoundingClientRect().left < svg.left - 0.5).map(t => t.textContent),
                          labels: [...el.querySelectorAll('.recharts-label-list text')].map(t => t.textContent),
                          slices: [...el.querySelectorAll('.mq-slice')].map(t => t.textContent),
                          legend: [...el.querySelectorAll('.recharts-legend-wrapper > div > div')].map(t => t.textContent),
                          sliceBoxes: [...el.querySelectorAll('.mq-slice')].map(t => { const r = t.getBoundingClientRect();
                            return [r.left - svg.left, r.top - svg.top, r.right - svg.left, r.bottom - svg.top, svg.width, svg.height]; }),
                          hole: (() => {  // how far the centre text's corners reach, as a share of the hole's radius
                            const secs = [...el.querySelectorAll('.recharts-pie-sector')].map(e => e.getBoundingClientRect());
                            const text = el.querySelector('.recharts-pie text:not(.mq-slice)');
                            if (!secs.length || !text) return null;
                            const l = Math.min(...secs.map(r => r.left)), r = Math.max(...secs.map(r => r.right));
                            const t = Math.min(...secs.map(r => r.top)), b = Math.max(...secs.map(r => r.bottom));
                            const cx = (l + r) / 2, cy = (t + b) / 2, inner = (r - l) / 2 * 52 / 74;
                            const box = text.getBoundingClientRect();
                            return Math.max(...[[box.left, box.top], [box.right, box.top], [box.left, box.bottom], [box.right, box.bottom]]
                              .map(([x, y]) => Math.hypot(x - cx, y - cy))) / inner; })(),
                          mono: [...el.querySelectorAll('.recharts-cartesian-axis-tick-value, .recharts-legend-wrapper, .mq-slice')]
                            .map(t => getComputedStyle(t).fontFamily.split(',')[0].replace(/["']/g, '')),
                        }; })""")
                browser.close()
        line, stacked, axis, pie, slide_pie = got
        self.assertEqual(line["ticks"], ["0", "10万", "20万", "30万", "40万"])
        self.assertEqual(stacked["ticks"], ["0", "2000", "4000", "6000"])
        self.assertEqual(line["labels"], ["5万", "37.8万", "26.2万"])  # value labels are short too
        self.assertEqual(axis["ticks"], ["0", "0.5万", "1万", "1.5万", "2万"])  # one unit for the whole axis
        self.assertEqual(pie["slices"], ["60", "25", "15"])  # the slice under 3% has its value in the legend
        self.assertEqual(pie["legend"], ["a", "b", "c", "d 0.5"])
        self.assertEqual(slide_pie["slices"], pie["slices"])
        for p in (pie, slide_pie):
            self.assertLess(p["hole"], 1)  # the centre number and label sit inside the ring
            boxes = p["sliceBoxes"]
            for l, t, r, b, w, h in boxes:  # inside the chart, where nothing clips them
                self.assertTrue(l >= 0 and t >= 0 and r <= w and b <= h, boxes)
            for a, b in itertools.combinations(boxes, 2):  # and clear of each other
                self.assertTrue(a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1], (a, b))
        for chart in got:
            self.assertEqual(chart["clipped"], [])
            self.assertEqual(set(chart["mono"]), {"JetBrains Mono"})

    def test_figures_use_only_the_brand_weights(self):
        import figures

        for w in (400, 500, 700):
            figures.text_width("MingfeiQ", 16, weight=w)
        for font, w in (("body", 600), ("mono", 600), ("display", 400)):
            with self.assertRaises(SystemExit, msg=(font, w)):
                figures.text_width("MingfeiQ", 16, font, w)
        for svg in (BRAND / "templates" / "figures").glob("*.svg"):
            self.assertEqual(set(re.findall(r'font-weight="(\d+)"', svg.read_text(encoding="utf-8"))) - {"400", "500", "700"},
                             set(), svg.name)

    def test_script_close_in_spec_cannot_break_the_page(self):
        slot = htmlkit.chart_slot({**self.base, "chart": "bar", "categories": ["</script><b>", "b"]})
        self.assertEqual(slot.count("</script>"), 1)
        self.assertEqual(htmlkit.hl("<b>[[x]]</b>"), '&lt;b&gt;<span class="hl">x</span>&lt;/b&gt;')


class Deck(unittest.TestCase):
    def test_renderers_and_check_share_slide_types(self):
        import deck_html
        import deck_pptx

        self.assertEqual(set(deck_html.TYPES), set(deck_pptx.TYPES))
        self.assertEqual(set(deck_html.TYPES), set(mq.SLIDE_FIELDS))

    def test_chart_slide_can_sit_on_ink(self):
        import deck_html
        import deck_pptx
        from pptx import Presentation

        d = {"type": "chart", "title": "墨黑页上的图表", "chart": "bar", "dark": True, "native": True,
             "categories": ["a", "b"], "series": [{"name": "x", "values": [1, 2]}, {"name": "y", "values": [2, 1]}]}
        mq.check_deck({"slides": [d]})
        html, _ = deck_html.render_slides({"slides": [d]})
        self.assertIn('class="slide t-chart dark" data-theme="dark"', html)
        with tempfile.TemporaryDirectory() as td:
            prs = Presentation(str(deck_pptx.build({"slides": [d]}, Path(td) / "d.pptx")))
        chart = next(s.chart for s in prs.slides[0].shapes if s.has_chart)
        fills = [str(ser.format.fill.fore_color.rgb) for ser in chart.plots[0].series]
        self.assertEqual(fills, [c.lstrip("#").upper() for c in deck_pptx.C["chart-dark"][:2]])

    def test_native_pie_values_read_on_their_slices(self):
        import deck_pptx
        from pptx import Presentation

        for dark in (False, True):
            d = {"type": "chart", "title": "原生环形图", "chart": "pie", "dark": dark, "native": True, "unit": "%",
                 "categories": ["a", "b", "c", "d"], "series": [{"name": "x", "values": [40, 30, 20, 10]}]}
            with tempfile.TemporaryDirectory() as td:
                prs = Presentation(str(deck_pptx.build({"slides": [d]}, Path(td) / "d.pptx")))
            plot = next(s.chart for s in prs.slides[0].shapes if s.has_chart).plots[0]
            self.assertEqual(plot.data_labels.number_format, 'General"%"')
            for pt in plot.series[0].points:
                fill, text = ("#" + str(c) for c in (pt.format.fill.fore_color.rgb, pt.data_label.font.color.rgb))
                self.assertGreaterEqual(brandlib.contrast(fill, text), 3, (dark, fill, text))

    def test_chart_unit_is_the_base_unit(self):
        for unit in ("万元", "亿次"):
            with self.assertRaises(SystemExit, msg=unit):
                htmlkit.normalize_chart({"chart": "bar", "categories": ["a"], "series": [{"name": "x", "values": [1]}],
                                         "unit": unit})
        htmlkit.normalize_chart({"chart": "bar", "categories": ["a"], "series": [{"name": "x", "values": [1]}], "unit": "元"})

    def test_example_deck_passes_the_check(self):
        spec = json.loads(brandlib.token_placeholders(
            (BRAND / "templates" / "deck" / "example-deck.json").read_text(encoding="utf-8")))
        mq.check_deck(spec)

    def test_typos_and_short_rows_stop(self):
        for slide in ({"type": "cover", "title": "t", "subtitel": "x"},
                      {"type": "table", "title": "t", "columns": ["a", "b"], "rows": [["1"]]},
                      {"type": "stat", "value": "1"}):
            with self.assertRaises(SystemExit, msg=slide):
                mq.check_deck({"slides": [slide]})


class Fit(unittest.TestCase):
    """Text that overflowed its slot in real runs must stop the build before rendering."""

    def deck(self, slide):
        mq.check_deck({"slides": [slide]})

    def test_long_big_numbers_stop(self):
        chart = {"type": "chart", "title": "t", "chart": "bar", "categories": ["a"], "series": [{"name": "s", "values": [1]}]}
        for v in ("+14 个百分点", "−510ms"):
            with self.assertRaises(SystemExit, msg=v):
                self.deck({**chart, "takeaway": {"value": v, "label": "x"}})
        self.deck({**chart, "takeaway": {"value": "+14", "label": "检出率提升的百分点"}})
        with self.assertRaises(SystemExit):
            self.deck({"type": "stat", "value": "+14 个百分点", "label": "x"})
        self.deck({"type": "stat", "value": "4.5 个月", "label": "x"})

    def test_cover_title_fits_two_lines(self):
        with self.assertRaises(SystemExit):
            self.deck({"type": "cover", "title": "检索服务 v2 上线，P95 延迟降到 310ms，调用量增长 43%"})
        self.deck({"type": "cover", "title": "MingfeiQ\n文档系统"})

    def test_closing_title_fits_one_line(self):
        with self.assertRaises(SystemExit):
            self.deck({"type": "closing", "title": "感谢各位的时间，期待下一次合作交流"})
        self.deck({"type": "closing", "title": "谢谢"})

    def test_highlight_marks_are_flagged_everywhere(self):
        import copy_lint

        deck = copy_lint.read_deck({"slides": [{"type": "cover", "title": "MingfeiQ [[文档]]"}]})
        self.assertEqual(deck.accented, ["MingfeiQ [[文档]]"])

    def test_card_labels_are_not_counted_as_eyebrows(self):
        import deck_html

        spec = {"slides": [{"type": "cards", "title": "t", "cards": [{"label": f"L{n}", "title": "x"} for n in range(4)]}]}
        html, _ = deck_html.render_slides(spec)
        self.assertEqual(copy_lint.read_html(html).eyebrows, [])


class Security(unittest.TestCase):
    """A shared HTML report must never carry a private file from the machine that built it."""

    def test_only_images_inside_the_report_folder_embed(self):
        import report

        with tempfile.TemporaryDirectory() as td:
            base = Path(td) / "doc"
            base.mkdir()
            (base / "ok.png").write_bytes(b"png")
            (Path(td) / "secret.txt").write_text("x")
            self.assertTrue(report._local_image("ok.png", base).startswith("file://"))
            for ref in ("../secret.txt", f"{td}/secret.txt", f"file://{td}/secret.txt", "notes.txt", "../ok.png"):
                with self.assertRaises(SystemExit, msg=ref):
                    report._local_image(ref, base)

    def test_markdown_cannot_point_an_image_at_a_private_file(self):
        import report

        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(SystemExit):
                report.body_html("![x](/etc/hostname)", Path(td))


class Figures(unittest.TestCase):
    def test_charts_and_images_share_one_numbering(self):
        import report

        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "a.png").write_bytes(png())
            md = ('```chart\n{"chart": "bar", "categories": ["x"], "series": [{"name": "s", "values": [1]}], "card": {"title": "t"}}\n```\n\n'
                  "![标准组合标志](a.png)\n")
            body, charts = report.body_html(md, Path(td))
        self.assertTrue(charts)
        self.assertEqual(slot_specs(body)[0]["figure"], "图 1")
        self.assertIn('<figcaption><span class="fig-no">图 2</span>标准组合标志</figcaption>', body)
        self.assertIn('alt="标准组合标志"', body)

    def test_numbers_follow_reading_order(self):
        import report

        chart = '```chart\n{"chart": "bar", "categories": ["</script><b>"], "series": [{"name": "s", "values": [1]}], "card": {"title": "t"}}\n```'
        with tempfile.TemporaryDirectory() as td:
            for f in ("a.png", "b.png", "c.png"):
                (Path(td) / f).write_bytes(png())
            body, _ = report.body_html(f"![甲](a.png)\n\n{chart}\n\n![乙](b.png)\n![丙](c.png)\n", Path(td))
        self.assertLess(body.index("图 1</span>甲"), body.index("图 3</span>乙"))
        self.assertIn("图 4</span>丙", body)  # one image per line: each its own figure
        spec = slot_specs(body)[0]
        self.assertEqual((spec["figure"], spec["categories"]), ("图 2", ["</script><b>"]))
        self.assertEqual(body.count("</script>"), 1)

    def test_chart_inside_markdown_html_is_numbered(self):
        import report

        chart = '```chart\n{"chart": "bar", "categories": ["x"], "series": [{"name": "s", "values": [1]}], "card": {"title": "t"}}\n```'
        body, _ = report.body_html(f'<div markdown="1">\n\n{chart}\n\n</div>\n', BRAND)
        self.assertEqual(slot_specs(body)[0]["figure"], "图 1")

    def test_image_without_caption_stops(self):
        import report

        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "a.png").write_bytes(png())
            for md in ("![](a.png)\n", "![ ](a.png)\n", "![甲](a.png) ![](a.png)\n", "[![](a.png)](https://x.y)\n",
                       "- ![](a.png)\n", "![甲](a.png)\n紧跟一行说明\n"):
                with self.assertRaises(SystemExit, msg=md):
                    report.body_html(md, Path(td))

    def test_image_inside_a_sentence_is_not_a_figure(self):
        import report

        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "a.png").write_bytes(png())
            body, _ = report.body_html("图标 ![标志](a.png) 在这里。\n", Path(td))
        self.assertNotIn("mq-figure", body)

    def test_bitmaps_show_at_most_half_their_pixel_width(self):
        import report

        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "wide.png").write_bytes(png(1680))
            (Path(td) / "small.png").write_bytes(png(800, 600))
            (Path(td) / "d.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 200"/>')
            body, _ = report.body_html("![宽](wide.png)\n\n![窄](small.png)\n\n![矢量](d.svg)\n", Path(td))
        self.assertIn('<img style="max-width: min(100%, 840px)" alt="宽"', body)
        self.assertIn('<img style="max-width: min(100%, 400px)" alt="窄"', body)
        self.assertNotIn('style="max-width: min(100%, ', body.split('alt="矢量"')[0].rsplit("<img", 1)[1])

    def test_pdf_page_still_embeds_svg_figures(self):
        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "d.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"><text font-family="Inter">x</text></svg>')
            (Path(td) / "p.png").write_bytes(png())
            body = f'<img src="{(Path(td) / "d.svg").as_uri()}"><img src="{(Path(td) / "p.png").as_uri()}">'
            out = htmlkit.page("t", body, [], inline=False, charts=False)
        self.assertIn('src="data:image/svg+xml;base64,', out)
        self.assertIn(f'src="{(Path(td) / "p.png").as_uri()}"', out)  # a linked page keeps linking bitmaps

    def test_report_chart_needs_a_one_line_title(self):
        import report

        for card in ("", ', "card": {"description": "d"}', ', "card": {"title": "' + "很长的标题" * 7 + '"}'):
            md = '```chart\n{"chart": "bar", "categories": ["x"], "series": [{"name": "s", "values": [1]}]' + card + '}\n```\n'
            with self.assertRaises(SystemExit, msg=card):
                report.body_html(md, BRAND)

    def test_framed_svg_drops_card_padding_and_keeps_its_title_in_alt(self):
        import figures
        import report

        with tempfile.TemporaryDirectory() as td:
            figures.Figure("只有松烟能写小字").save(Path(td) / "f.svg")
            (Path(td) / "d.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 200"/>')
            body, _ = report.body_html("![来源：tokens.json](f.svg)\n\n![矢量](d.svg)\n", Path(td))
        self.assertIn('<figure class="mq-figure framed">', body)
        self.assertIn('alt="只有松烟能写小字。来源：tokens.json"', body)
        self.assertIn("图 1</span>来源：tokens.json</figcaption>", body)
        self.assertEqual(body.count("mq-figure framed"), 1)

    def test_user_style_on_an_image_is_kept(self):
        import report

        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "a.png").write_bytes(png(1000))
            body, _ = report.body_html('![甲](a.png){style="max-height: 200px"}\n', Path(td))
        self.assertIn('style="max-width: min(100%, 500px); max-height: 200px"', body)
        self.assertEqual(body.count("style="), 1)

    def test_pixel_width_reads_each_bitmap_format(self):
        import report

        jpeg = (b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00"
                b"\xff\xff\xc2\x00\x11\x08\x01\x2c\x02\x58\x03\x01\x22\x00\x02\x11\x01\x03\x11\x01")
        vp8 = b"RIFF\x00\x00\x00\x00WEBPVP8 \x00\x00\x00\x00\x00\x00\x00\x9d\x01\x2a\xd2\x04\x10\x00"
        vp8l = b"RIFF\x00\x00\x00\x00WEBPVP8L\x00\x00\x00\x00\x2f" + (1233).to_bytes(4, "little")
        files = {"a.png": png(1234), "a.gif": b"GIF89a\xd2\x04\x10\x00", "a.jpg": jpeg,
                 "a.webp": b"RIFF\x00\x00\x00\x00WEBPVP8X\x0a\x00\x00\x00\x00\x00\x00\x00\xd1\x04\x00\x0f\x00\x00",
                 "b.webp": vp8, "c.webp": vp8l}
        with tempfile.TemporaryDirectory() as td:
            for name, data in files.items():
                (Path(td) / name).write_bytes(data)
            self.assertEqual({n: report.pixel_width(Path(td) / n) for n in files},
                             {"a.png": 1234, "a.gif": 1234, "a.jpg": 600, "a.webp": 1234, "b.webp": 1234, "c.webp": 1234})
            self.assertIsNone(report.pixel_width(Path(td) / "x.svg"))
            (Path(td) / "bad.png").write_bytes(b"not a png")
            (Path(td) / "cut.png").write_bytes(png()[:16])
            for name in ("bad.png", "cut.png", "gone.png"):  # unreadable, truncated, missing
                with self.assertRaises(SystemExit, msg=name):
                    report.pixel_width(Path(td) / name)

    def test_svg_carries_the_brand_fonts_it_names(self):
        import base64

        def fonts(svg: str) -> str:
            with tempfile.TemporaryDirectory() as td:
                f = Path(td) / "f.svg"
                f.write_text(svg, encoding="utf-8")
                uri = htmlkit.svg_with_fonts(f)
            return base64.b64decode(uri.split(",", 1)[1]).decode("utf-8")

        body = brandlib.load_tokens()["font"]["body"]["stack"]
        out = fonts(f'<svg xmlns="http://www.w3.org/2000/svg" font-family="{body}"><text font-weight="500">节点 A</text></svg>')
        self.assertEqual(out.count("@font-face { font-family: 'Inter'"), 3)  # every Inter face (400, 500, 700); the subsets are tiny
        self.assertIn("format('woff2')", out)
        self.assertNotIn("JetBrains Mono", out)
        tricky = fonts('<!-- from <svg> tool --><svg xmlns="http://www.w3.org/2000/svg" aria-label="a > b" '
                       'font-family="Inter"><text>x</text></svg>')
        self.assertIn('aria-label="a > b" font-family="Inter"><style>@font-face', tricky)  # after the whole root tag
        mono = fonts('<svg xmlns="http://www.w3.org/2000/svg"><text font-family="JetBrains Mono">x</text></svg>')
        self.assertIn("font-family: 'JetBrains Mono'", mono)
        self.assertNotIn("'Inter'", mono)
        cjk = fonts(f'<svg xmlns="http://www.w3.org/2000/svg" font-family="{body}"><text>节点</text></svg>')
        self.assertEqual(cjk.count("@font-face { font-family: 'Noto Sans SC'"), 3)  # Regular, Medium, Bold
        self.assertNotIn("font-family: 'Noto Sans SC'", fonts(f'<svg xmlns="http://www.w3.org/2000/svg" font-family="{body}"><text>A</text></svg>'))
        plain = '<svg xmlns="http://www.w3.org/2000/svg"><rect width="1" height="1"/></svg>'
        self.assertEqual(fonts(plain), plain)

    def test_pages_embed_the_chinese_face_instead_of_a_system_font(self):
        # a system may alias Noto Sans SC onto a build without Medium; the page's own faces win over it
        import report

        doc = htmlkit.page("标题", "<p>正文</p>", [report.REPORT_CSS], inline=False, charts=False)
        faces = re.findall(r"@font-face \{ font-family: 'Noto Sans SC'; src: url\(data:font/woff2;base64,[^)]+\) "
                           r"format\('woff2'\); font-weight: (\d+);", doc)
        self.assertEqual(faces, ["400", "500", "700"])
        self.assertEqual(htmlkit.cjk_faces("only latin"), "")
        charts = htmlkit.page("t", "<p>x</p>", [report.REPORT_CSS], inline=False, charts=True)
        self.assertIn("font-family: 'Noto Sans SC'", charts)  # the chart bundle writes 来源： itself
        self.assertIn("'Noto Sans SC'", brandlib.load_tokens()["font"]["mono"]["stack"])  # labels' Chinese is 思源黑体 too

    def test_missing_chinese_face_stops_the_build(self):
        with tempfile.TemporaryDirectory() as td, unittest.mock.patch.dict(os.environ, {"XDG_DATA_HOME": td}), \
                unittest.mock.patch.object(sys, "platform", "linux"):
            with self.assertRaises(SystemExit) as e:
                brandlib.cjk_fonts()
            self.assertIn("setup.sh", str(e.exception))

    def test_contents_lists_the_numbered_sections(self):
        import report

        body, nav = report.contents('<h1>方法</h1><p>x</p><h1 id="res">结果 <em>A</em></h1><h1>R&amp;D</h1>')
        self.assertIn('<h1 id="res">结果 <em>A</em></h1>', body)
        self.assertIn('<h1 id="s3">R&amp;D</h1>', body)
        self.assertIn('<a href="#s1"><b>01</b>方法</a>', nav)
        self.assertIn('<a href="#res"><b>02</b>结果 A</a>', nav)
        self.assertIn('<a href="#s3"><b>03</b>R&amp;D</a>', nav)  # escaped once, as in the heading
        with self.assertRaises(SystemExit):
            report.contents("<p>no sections</p>")

    def test_toc_takes_true_or_false(self):
        import report

        with self.assertRaises(SystemExit):
            report.web_page({"title": "t", "toc": "yes"}, "<h1>a</h1>", "none", False)
        with tempfile.TemporaryDirectory() as td:  # a PDF-only build checks it too, before any browser starts
            src = Path(td) / "r.md"
            src.write_text("---\ntoc: yes\n---\n\n# a\n", encoding="utf-8")
            with self.assertRaises(SystemExit):
                report.build(src, Path(td) / "r", {"pdf"})


class Motif(unittest.TestCase):
    LAYOUTS = (("field", "tr"), ("field", "br"), ("step", "br"), ("diagonal", "tr"))

    def test_layouts_are_fixed(self):
        import motif

        self.assertNotIn("random", vars(motif))  # the same blocks on every document, whatever its title
        for name, corner in self.LAYOUTS:
            self.assertEqual(motif.svg(name, 10, corner), motif.svg(name, 10, corner))

    def test_tiles_stay_inside_and_never_overlap(self):
        import motif

        for name, corner in self.LAYOUTS:
            for unit in (1.2, 26.25, 50):
                items, w, h = motif.layout(name, unit, corner)
                rects = [s for s in items if s[0] == "rect"]
                self.assertEqual(len(rects), len(motif.LAYOUTS[name][0]))
                for _, x, y, rw, rh, _ in rects:
                    self.assertTrue(-1e-9 <= x and x + rw <= w + 1e-9 and -1e-9 <= y and y + rh <= h + 1e-9, (name, x, y))
                for a, b in itertools.combinations(rects, 2):
                    ox = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
                    oy = min(a[2] + a[4], b[2] + b[4]) - max(a[2], b[2])
                    self.assertFalse(ox > 1e-9 and oy > 1e-9, (name, a, b))
                for px, py in (p for s in items if s[0] == "poly" for p in s[1]):
                    self.assertTrue(-1e-9 <= px <= w + 1e-9 and -1e-9 <= py <= h + 1e-9)

    def test_glyphs_use_right_angles_and_45_degrees(self):
        import motif

        self.assertEqual(len(motif.GLYPHS), 8)
        for name, polys in motif.GLYPHS:
            for poly in polys:
                for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
                    dx, dy = abs(x2 - x1), abs(y2 - y1)
                    self.assertTrue(dx < 1e-6 or dy < 1e-6 or abs(dx - dy) < 1e-6, (name, x1, y1, x2, y2))
                    self.assertTrue(all(18 - 1e-6 <= v <= 82 + 1e-6 for v in (x1, y1)), name)

    def test_every_layout_carries_the_signature_and_puts_the_mark_at_an_end(self):
        import motif

        for name, (cells, _w, _h) in motif.LAYOUTS.items():
            self.assertIn("primary", [c[4] for c in cells], name)
            marks = [i for i, c in enumerate(cells) if c[3] == motif.MARK]
            self.assertTrue(set(marks) <= {0, len(cells) - 1}, name)
            if name != "field":  # a small group never repeats a colour
                self.assertEqual(len({c[4] for c in cells}), len(cells), name)

    def test_glyphs_read_on_every_tile(self):
        import motif

        c = brandlib.load_tokens()["color"]
        ink = c["light"]["fg"]
        for fill in [c["brand"]["primary"], *c["tile"].values()]:
            g = motif.glyph_colour(fill)
            other = "#FFFFFF" if g == ink else ink
            self.assertGreaterEqual(brandlib.contrast(fill, g), brandlib.contrast(fill, other))
            self.assertGreaterEqual(brandlib.contrast(fill, g), 3, fill)

    def test_every_theme_draws_from_its_tokens(self):
        import motif

        old = brandlib.THEME
        try:
            for theme in [None] + [f.stem for f in (BRAND / "tokens" / "themes").glob("*.json")]:
                brandlib.THEME = theme
                c = brandlib.load_tokens()["color"]
                allowed = set(c["tile"].values()) | {c["brand"]["primary"], c["light"]["fg"], "#FFFFFF"}
                for name, corner in self.LAYOUTS:
                    used = {s[-1] for s in motif.layout(name, 1, corner)[0]}
                    self.assertLessEqual(used, allowed, theme)
                    self.assertIn(c["brand"]["primary"], used, theme)
        finally:
            brandlib.THEME = old

    def test_bad_input_stops(self):
        import motif

        for args in (("field", 0), ("cloud", 1), ("field", 1, "bl")):
            with self.assertRaises(SystemExit):
                motif.layout(*args)
        with self.assertRaises(SystemExit):
            motif.colour("mint")

    def test_pptx_and_html_slides_get_the_same_blocks(self):
        import deck_html
        import motif

        ctx = deck_html.Ctx({"slides": [{}]})
        builders = {"cover": (deck_html.s_cover, {"title": "MingfeiQ"}), "section": (deck_html.s_section, {"title": "颜色"}),
                    "closing": (deck_html.s_closing, {})}
        for kind, (fn, spec) in builders.items():
            items, x, y, w, h = deck_html.blocks(kind)
            self.assertAlmostEqual(x + w, deck_html.SW)  # pushed into its corner
            self.assertTrue(abs(y) < 1e-9 or abs(y + h - deck_html.SH) < 1e-9)
            self.assertIn(motif.draw(items, w, h).split(">", 1)[1], fn(ctx, spec, 1))


class Tokens(unittest.TestCase):
    def test_chart_colours_reach_3_to_1_on_their_background(self):
        old = brandlib.THEME
        try:
            for theme in [None] + [f.stem for f in (BRAND / "tokens" / "themes").glob("*.json")]:
                brandlib.THEME = theme
                c = brandlib.load_tokens()["color"]
                for key, bg in (("chart", c["light"]["bg"]), ("chart-dark", c["dark"]["bg"])):
                    self.assertEqual(len(c[key]), 6)
                    for col in c[key]:
                        self.assertGreaterEqual(brandlib.contrast(col, bg), 3, (theme, key, col))
        finally:
            brandlib.THEME = old

    def test_text_colours_reach_4_5_to_1(self):
        c = brandlib.load_tokens()["color"]
        for mode in ("light", "dark"):
            for key in ("fg", "muted"):
                for bg in ("bg", "surface", "tint"):
                    self.assertGreaterEqual(brandlib.contrast(c[mode][key], c[mode][bg]), 4.5, (mode, key, bg))


class Site(unittest.TestCase):
    """web: site, the guidelines' web version (guidelines.md front matter)."""
    SRC = ("---\ntitle: 规范\nkicker: v9\nweb: site\n---\n\n# 甲章\n\n<p class=\"lead\">导语</p>\n\n## 一节\n\n正文\n\n"
           "## 二节\n\n<div class=\"swatches\"><div>x</div></div>\n\n### 宽表\n\n| a | b | c | d |\n|---|---|---|---|\n| 1 | 2 | 3 | 4 |\n\n# 乙章\n\n## 三节\n\n正文\n")

    def test_chapters_become_pages_and_sections_menu_links(self):
        import report

        meta, src = report.parse_front_matter(self.SRC)
        body, charts = report.body_html(src, BRAND)
        out = report.web_page(meta, body, "light", charts, pdf="g.pdf")
        self.assertEqual(out.count('class="grp"'), 2)
        self.assertEqual(out.count('<article class="pg-body"'), 2)
        for sid in ("c1-1", "c1-2", "c2-1"):
            self.assertIn(f'<section class="sec" id="{sid}">', out)
            self.assertIn(f'<a href="#{sid}">', out)
        self.assertIn('<p class="lede">导语</p>', out)
        # the first screen is the cover: the field points to the bottom-right corner, diagonal to the logo
        import motif

        self.assertEqual(out.count('<div class="hero-art">'), 1)
        self.assertIn(f'<div class="hero-art">{motif.svg("field", 60, "br", cls="art")}</div>', out)
        self.assertIn('<a href="g.pdf">下载 PDF</a>', out)
        self.assertNotIn("下载 PDF", report.web_page(meta, body, "light", charts))

    def test_bad_web_value_and_text_before_the_first_chapter_stop(self):
        import report

        with self.assertRaises(SystemExit):
            report.web_page({"title": "t", "web": "pages"}, "<h1>a</h1>", "none", False)
        with self.assertRaises(SystemExit):
            report.web_page({"title": "t", "web": "site"}, "<p>x</p><h1>a</h1>", "none", False)
        with self.assertRaises(SystemExit):
            report.web_page({"title": "t", "web": "site"}, "<p>no chapters</p>", "none", False)

    @needs_browser
    def test_menu_has_two_left_edges_and_chapters_open_from_the_address(self):
        import report
        from playwright.sync_api import sync_playwright

        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "g.md"
            src.write_text(self.SRC, encoding="utf-8")
            report.build(src, Path(td) / "g", {"html"})
            with sync_playwright() as pw:
                browser = htmlkit.launch(pw)
                pg = browser.new_page(viewport={"width": 1280, "height": 800})
                errors = []
                pg.on("pageerror", lambda e: errors.append(str(e)))
                pg.on("console", lambda m: m.type == "error" and errors.append(m.text))
                pg.goto((Path(td) / "g.html").as_uri() + "#c2-1")
                pg.wait_for_timeout(200)
                self.assertEqual(pg.evaluate("document.querySelector('.pg-body.on').id"), "c2")
                edges = pg.evaluate("""() => [...document.querySelectorAll(
                    '.side .brand img, .side .ver, .pg .n, .pg .t, .grp.on .subs a, .side-foot a')].map(e => {
                    const r = document.createRange(); r.selectNodeContents(e);
                    return Math.round((e.tagName === 'IMG' ? e : r).getBoundingClientRect().left); })""")
                self.assertEqual(len(set(edges)), 2, edges)
                pg.evaluate("location.hash = '#c1-2'")
                pg.wait_for_function("document.querySelector('.pg-body.on').id === 'c1'", timeout=3000)
                box = pg.evaluate("""() => { const r = s => document.querySelector(s).getBoundingClientRect();
                    return {art: r('#c1 .hero-art'), head: r('#c1 .ph'), sec: r('#c1-2'), table: r('#c1-2 table'), h3: r('#c1-2 h3')}; }""")
                # the cover's blocks sit in its bottom-right corner, on the rule under it
                self.assertAlmostEqual(box["art"]["right"], box["head"]["right"], delta=1)
                self.assertAlmostEqual(box["art"]["bottom"], box["head"]["bottom"] - 1, delta=1)
                # a table of four columns and its ### heading run across the section, not in its right column
                self.assertAlmostEqual(box["table"]["left"], box["sec"]["left"], delta=1)
                self.assertAlmostEqual(box["h3"]["left"], box["sec"]["left"], delta=1)
                pg.evaluate("location.hash = '#c2-1'")
                pg.wait_for_function("document.querySelector('.pg-body.on').id === 'c2'", timeout=3000)
                pg.set_viewport_size({"width": 390, "height": 800})
                pg.click(".menu-btn")
                self.assertEqual(pg.get_attribute(".menu-btn", "aria-expanded"), "true")
                pg.click('.pg[href="#c1"]')
                pg.wait_for_function("document.querySelector('.pg-body.on').id === 'c1'", timeout=3000)
                self.assertEqual(pg.get_attribute(".menu-btn", "aria-expanded"), "false")
                self.assertEqual(pg.evaluate("[...document.querySelectorAll('.pg-body')].map(p => p.hidden)"), [False, True])
                pg.click(".menu-btn")
                pg.click('.pg[href="#c1"]')  # the chapter being read: no hash change, the menu still closes
                self.assertEqual(pg.get_attribute(".menu-btn", "aria-expanded"), "false")
                self.assertEqual(errors, [])
                browser.close()


class Editorial(unittest.TestCase):
    """editorial.py: one big number and blocks sized by the data (guidelines.md, 数据可视化)."""
    COMPARE = {"kind": "compare", "value": "+42%", "label": "迁移后查询变快",
               "items": [{"name": "迁移前", "value": 1.0}, {"name": "迁移后", "value": 1.42}]}

    def blocks(self, spec):
        import editorial

        return [sh for sh in editorial.shapes(spec)[1:] if sh[0] == "rect"]

    def test_block_heights_follow_the_data_from_zero(self):
        import editorial

        a, b = self.blocks(self.COMPARE)
        self.assertAlmostEqual(a[4] / b[4], 1.0 / 1.42, places=6)
        self.assertEqual({a[2] + a[4], b[2] + b[4]}, {editorial.H})  # on the bottom edge
        self.assertAlmostEqual(b[1] + b[3], editorial.W)              # packed to the right
        vals = [3, 5, 4, 8]
        steps = self.blocks({"kind": "trend", "value": "8", "label": "x",
                             "items": [{"name": f"Q{i}", "value": v} for i, v in enumerate(vals, 1)]})
        for st, v in zip(steps, vals):
            self.assertAlmostEqual(st[4] / steps[-1][4], v / 8, places=6)
            self.assertGreaterEqual(st[2], editorial.TOP - 1e-6)

    def test_part_ring_angle_is_the_share(self):
        import math
        import editorial

        polys = [sh for sh in editorial.shapes({"kind": "part", "value": "64%", "label": "x", "share": 64,
                                                "name": "甲", "rest": "乙"}) if sh[0] == "poly"]
        cx, cy = editorial.W - 24 - (editorial.H - editorial.TOP - 20), editorial.H
        ex, ey = polys[0][1][len(polys[0][1]) // 2 - 1]  # the share's outer end
        self.assertAlmostEqual(180 - math.degrees(math.atan2(cy - ey, ex - cx)), 180 * 0.64, places=4)

    def test_the_emphasis_is_the_last_item_and_tags_read(self):
        import editorial
        from brandlib import contrast

        a, b = self.blocks(self.COMPARE)
        p = editorial.palette(False)
        self.assertEqual((a[5], b[5]), (p["stone"], p["accent"]))
        for sh in editorial.shapes({**self.COMPARE, "dark": True, "colour": "coral-2"}):
            if sh[0] == "text" and sh[6] == "mono":
                block = next(r for r in self.blocks({**self.COMPARE, "dark": True, "colour": "coral-2"})
                             if r[1] <= sh[1] <= r[1] + r[3] and r[2] <= sh[2] <= r[2] + r[4])
                self.assertGreaterEqual(contrast(block[5], sh[5]), 4.5)
        self.assertNotIn("<use", editorial.svg(self.COMPARE))  # no glyph tiles in a data figure

    def test_bad_specs_stop(self):
        import editorial

        for bad in ({**self.COMPARE, "items": [{"name": "a", "value": 0}, {"name": "b", "value": 1}]},
                    {**self.COMPARE, "items": self.COMPARE["items"][:1]},
                    {**self.COMPARE, "value": "+42.0000%"},
                    {**self.COMPARE, "label": "很长" * 30},
                    {**self.COMPARE, "colour": "orange"},
                    {**self.COMPARE, "kind": "pie"},
                    {**self.COMPARE, "size": 3},
                    {"kind": "part", "value": "1", "label": "x", "share": 100, "name": "a", "rest": "b"},
                    {"kind": "part", "value": "1", "label": "x", "share": 50, "name": "a"},
                    {"kind": "hero", "value": "1", "label": "x"},
                    {"kind": "hero", "value": "1", "label": "x", "caption": "很长的说明" * 8}):
            with self.assertRaises(SystemExit, msg=bad):
                editorial.svg(bad)
        with self.assertRaises(SystemExit):
            editorial.svg({**self.COMPARE, "source": "很长的来源" * 12}, source=True)

    def test_report_blocks_are_numbered_with_the_charts(self):
        import report

        chart = '```chart\n{"chart": "bar", "categories": ["a"], "series": [{"name": "s", "values": [1]}], "card": {"title": "t"}}\n```\n\n'
        ed = "```editorial\n" + json.dumps({**self.COMPARE, "source": "日志"}, ensure_ascii=False) + "\n```\n\n"
        body, _ = report.body_html(chart + ed, BRAND)
        self.assertIn('"figure": "图 1"', body)
        self.assertIn('<span class="fig-no">图 2</span>来源：日志', body)
        self.assertIn('data-mq-editorial="1"', body)
        with self.assertRaises(SystemExit):
            report.body_html("```editorial\n{\"kind\": \"compare\"}\n```\n", BRAND)

    def test_report_blocks_need_a_source_and_work_inside_html(self):
        import report

        spec = json.dumps({**self.COMPARE, "source": "日志"}, ensure_ascii=False)
        with self.assertRaises(SystemExit) as e:
            report.body_html("```editorial\n" + json.dumps(self.COMPARE, ensure_ascii=False) + "\n```\n", BRAND)
        self.assertIn("editorial block 1", str(e.exception))
        body, _ = report.body_html(f'<div markdown="1">\n\n```editorial\n{spec}\n```\n\n</div>\n', BRAND)
        self.assertIn('<span class="fig-no">图 1</span>', body)
        self.assertNotIn('class="mq-editorial"', body)
        bad = json.dumps({"kind": "part", "value": "1", "label": "x", "share": 50, "name": "很长的名字" * 6,
                          "rest": "很长的名字" * 6, "source": "s"}, ensure_ascii=False)
        with self.assertRaises(SystemExit) as e:  # a check inside shapes() also names the block
            report.body_html(f"```editorial\n{bad}\n```\n", BRAND)
        self.assertIn("editorial block 1", str(e.exception))

    def test_tags_keep_the_values_precision(self):
        import editorial

        tags = [sh[3] for sh in editorial.shapes({**self.COMPARE, "items": [{"name": "a", "value": 1e-05},
                                                                           {"name": "b", "value": 2.5e-05}]}) if sh[0] == "text" and sh[6] == "mono"]
        self.assertEqual(tags, ["a 0.000010", "b 0.000025"])  # never scientific notation
        big = [sh[3] for sh in editorial.shapes({**self.COMPARE, "items": [{"name": "a", "value": 1234567},
                                                                          {"name": "b", "value": 2000000}]}) if sh[0] == "text" and sh[6] == "mono"]
        self.assertEqual(big, ["a 1234567", "b 2000000"])

    def test_default_emphasis_carries_a_tag_in_every_theme(self):
        import editorial
        from brandlib import contrast

        for theme in [None] + sorted(p.stem for p in (BRAND / "tokens" / "themes").glob("*.json")):
            with self.subTest(theme=theme):
                old = brandlib.THEME
                try:
                    brandlib.THEME = theme
                    ink = brandlib.load_tokens()["color"]["light"]["fg"]
                    for dark in (False, True):
                        a = editorial.palette(dark)["accent"]
                        self.assertGreaterEqual(max(contrast(a, ink), contrast(a, "#FFFFFF")), 4.5, (theme, dark, a))
                finally:
                    brandlib.THEME = old

    def test_deck_slide_checks_and_copy(self):
        bad = {"slides": [{"type": "editorial", **self.COMPARE, "items": [{"name": "a", "value": -1}, {"name": "b", "value": 1}]}]}
        with self.assertRaises(SystemExit):
            mq.check_deck(bad)
        mq.check_deck({"slides": [{"type": "editorial", **self.COMPARE}]})
        c = copy_lint.read_deck({"slides": [{"type": "editorial", **self.COMPARE, "source": "日志"}]})
        for t in ("+42%", "迁移后查询变快", "迁移前", "来源：日志"):
            self.assertEqual(c.text.count(t), 1, t)
        md = copy_lint.read_md("```editorial\n" + json.dumps(self.COMPARE, ensure_ascii=False) + "\n```\n")
        self.assertIn("迁移后查询变快", md.text)


class Treatment(unittest.TestCase):
    """treatment.py: textures, spot illustrations, connect and launch (guidelines.md, 方块处理)."""

    def test_same_input_same_bytes(self):
        import treatment

        self.assertEqual(treatment.art("texture", "wide"), treatment.art("texture", "wide"))
        self.assertEqual(treatment.art("connect", "wide", text="甲"), treatment.art("connect", "wide", text="甲"))

    def test_every_band_takes_an_equal_share_and_the_signature_is_one(self):
        from collections import Counter

        import treatment

        share = Counter(treatment._bands(57, 32).values())
        self.assertEqual(set(share), set(treatment.BANDS))
        self.assertIn("primary", share)
        self.assertLessEqual(max(share.values()) - min(share.values()), 1)

    def test_tiles_use_every_glyph_but_the_mark_and_glyphs_read(self):
        import motif
        import treatment
        from brandlib import contrast

        cells = treatment.cells(20, 20, 10)
        self.assertEqual({c[4] for c in cells}, set(range(1, 8)))
        for c in cells:
            self.assertGreaterEqual(contrast(c[5], motif.glyph_colour(c[5])), 3, c)

    def test_spot_follows_its_object_and_text_stays_off_the_texture(self):
        import re

        import treatment

        svg = treatment.art("spot", "square", "lock")
        tiles = sum(row.count("#") for row in treatment.OBJECTS["lock"])
        self.assertEqual(svg.count("<use "), tiles)
        self.assertNotIn("<text", svg)
        for kind in ("connect", "launch"):
            svg = treatment.art(kind, "wide", text="一份源文件")
            panel = re.search(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)" fill="#FFFFFF"/>', svg)
            x, y, w, h = (float(v) for v in panel.groups())
            for tx, ty in re.findall(r'<text x="([\d.]+)" y="([\d.]+)"', svg):
                self.assertTrue(x <= float(tx) <= x + w and y <= float(ty) <= y + h, (kind, tx, ty))

    def test_bad_input_stops(self):
        import treatment

        for args in (("sketch",), ("spot", "square"), ("spot", "square", "rocket"), ("texture", "wide", "key"),
                     ("connect", "wide"), ("texture", "wide", None, "字"), ("connect", "wide", None, "很长的一行" * 12),
                     ("launch", "square", None, "很长的标题" * 20), ("texture", "tall")):
            with self.assertRaises(SystemExit, msg=args):
                treatment.art(*args)

    def test_art_command_writes_svg(self):
        with tempfile.TemporaryDirectory() as td:
            mq.main(["art", "connect", "--text", "一份源文件", "-o", f"{td}/a.svg"])
            self.assertTrue((Path(td) / "a.svg").read_text().startswith("<svg"))
            self.assertIn("@font-face", (Path(td) / "a.svg").read_text())  # the SVG carries its fonts
            with self.assertRaises(SystemExit):
                mq.main(["art", "texture", "-o", f"{td}/a.jpg"])
            with self.assertRaises(SystemExit):  # banner text goes through the copy rules
                mq.main(["art", "connect", "--text", "赋能全链路", "-o", f"{td}/b.svg"])

    @needs_browser
    def test_art_command_writes_png(self):
        with tempfile.TemporaryDirectory() as td:
            mq.main(["art", "spot", "--object", "key", "--size", "square", "-o", f"{td}/a.png"])
            self.assertEqual((Path(td) / "a.png").read_bytes()[:8], b"\x89PNG\r\n\x1a\n")


class RenderFence(unittest.TestCase):
    def test_only_data_the_skill_and_the_linked_files_load(self):
        with tempfile.TemporaryDirectory() as td:
            doc = Path(td) / "doc"
            doc.mkdir()
            (doc / "a.png").write_bytes(png())
            (doc / "notes.txt").write_text("x")  # next to the source, but not linked from it
            (Path(td) / "secret.txt").write_text("x")
            (doc / "link.png").symlink_to(Path(td) / "secret.txt")
            folders, files = [BRAND.resolve()], {(doc / "a.png").resolve()}
            self.assertTrue(htmlkit.may_load((doc / "a.png").as_uri(), folders, files))
            self.assertTrue(htmlkit.may_load((BRAND / "fonts" / "Inter-Regular.ttf").as_uri(), folders, files))
            self.assertTrue(htmlkit.may_load("data:image/png;base64,AAAA", folders, files))
            for url in ((doc / "notes.txt").as_uri(), (Path(td) / "secret.txt").as_uri(), (doc / "link.png").as_uri(),
                        f"file://{doc}/../secret.txt", "http://127.0.0.1:8000/x.png", "https://example.com/a.png",
                        "http://169.254.169.254/latest/", "ws://127.0.0.1:1/x", "ftp://x/y", "chrome://version"):
                self.assertFalse(htmlkit.may_load(url, folders, files), url)

    def test_report_pages_may_load_only_the_images_the_source_links(self):
        import report

        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "img").mkdir()
            (Path(td) / "img" / "a.png").write_bytes(png())
            body, _ = report.body_html("![甲](img/a.png)\n", Path(td))
            self.assertEqual(report.linked_files(body), {(Path(td) / "img" / "a.png").resolve()})


class FigureSamples(unittest.TestCase):
    def test_committed_samples_match_tokens(self):
        import figures

        for name, svg in figures.render().items():
            self.assertEqual((figures.OUT / name).read_text(encoding="utf-8"), svg,
                             f"templates/figures/{name} is stale: run scripts/figures.py")

    def test_samples_use_only_token_colours_and_the_frame(self):
        import re

        import figures

        c = brandlib.load_tokens()["color"]
        allowed = {v.upper() for group in ("brand", "light", "primary-scale") for v in c[group].values()}
        allowed |= {v.upper() for v in c["chart"]} | {c["dark"]["bg"].upper(), "#FFFFFF"}
        tiles = {v.upper() for v in c["tile"].values()}  # block treatments are built from tiles
        for name, svg in figures.render().items():
            used = {h.upper() for h in re.findall(r"#[0-9A-Fa-f]{6}\b", svg)}
            self.assertLessEqual(used, allowed | (tiles if name in figures.TREATMENTS else set()), name)
            if name not in figures.TREATMENTS:
                self.assertIn(f'viewBox="0 0 {figures.W} ', svg, name)
                self.assertIn('data-mq-frame="1"', svg, name)
                h = float(re.search(r'viewBox="0 0 [\d.]+ ([\d.]+)"', svg).group(1))
                self.assertLessEqual(h, figures.W * 2 / 3, f"{name}: taller than two thirds of its width")
                self.assertFalse([v for v in re.findall(r'font-size="([\d.]+)"', svg) if float(v) < figures.MIN_TEXT], name)


class FigureKit(unittest.TestCase):
    def fig(self, **kw):
        import figures

        return figures.Figure("标题", **kw)

    def stops(self, f, words):
        with self.assertRaises(SystemExit) as e:
            f.svg()
        self.assertIn(words, str(e.exception))

    def test_overlapping_text_stops(self):
        f = self.fig()
        x, y, *_ = f.area
        f.text(x, y + 20, "第一段文字")
        f.text(x + 30, y + 24, "第二段文字")
        self.stops(f, "overlaps")

    def test_text_off_the_content_area_stops(self):
        f = self.fig()
        f.text(940, 300, "太靠右了")
        self.stops(f, "leaves the content area")

    def test_text_across_a_box_edge_stops(self):
        f = self.fig()
        x, y, *_ = f.area
        f.box(x, y, 200, 100, "框")
        f.text(x + 180, y + 50, "压在框线上")
        self.stops(f, "crosses the edge")

    def test_connector_through_a_box_stops(self):
        f = self.fig()
        x, y, *_ = f.area
        f.box(x + 100, y, 200, 100, "框")
        f.arrow((x, y + 50), (x + 400, y + 50))
        self.stops(f, "runs through a box")

    def test_diagonal_and_crowded_boxes_stop_at_once(self):
        f = self.fig()
        x, y, *_ = f.area
        with self.assertRaises(SystemExit):
            f.arrow((x, y), (x + 100, y + 100))
        with self.assertRaises(SystemExit):
            f.box(x, y, 120, 60, "名称", "一句很长很长的说明文字，放不进这么矮的框", tag="tag.py")
        with self.assertRaises(SystemExit):
            f.text(x, y, "小字", 12)

    def test_overlapping_boxes_and_stray_lines_stop(self):
        f = self.fig()
        x, y, *_ = f.area
        f.box(x, y, 200, 140, "甲")
        f.box(x + 150, y + 90, 200, 140, "乙")
        self.stops(f, "overlaps a box")
        f = self.fig()
        f.polyline([(f.area[0], f.area[1]), (f.area[0], 10)])
        self.stops(f, "leaves the content area")
        f = self.fig()
        x, y, *_ = f.area
        f.dot(x + 100, y + 50)
        f.arrow((x, y + 50), (x + 300, y + 50))
        self.stops(f, "through a mark")

    def test_one_highlight_only(self):
        f = self.fig()
        x, y, *_ = f.area
        f.box(x, y, 200, 100, "甲", hot=True)
        with self.assertRaises(SystemExit):
            f.note(x + 300, y + 40, "乙")

    def test_long_title_and_bad_height_stop(self):
        import figures

        with self.assertRaises(SystemExit):
            figures.Figure("这一行标题写得太长了，" * 4)
        with self.assertRaises(SystemExit):
            figures.Figure("标题", height=700)

    def test_wrap_keeps_punctuation_and_words(self):
        import figures

        rows = figures.wrap("把同一份网页，按 A4 分页 print_preview 打印。", 150, 15)
        self.assertFalse([r for r in rows if r[:1] in "，。"])
        self.assertIn("print_preview", "".join(rows))
        self.assertTrue(all(figures.text_width(r, 15) <= 150 for r in rows if " " not in r.strip()))

    def test_takeaway_band_shrinks_the_area(self):
        a, b = self.fig().area, self.fig(takeaway="结论").area
        self.assertEqual(a[3] - b[3], 52)


class DeckPptx(unittest.TestCase):
    def test_pptx_builds_without_a_browser(self):
        """Without chart slides the PPTX builder never starts Chromium, so its shapes and fonts can be read here."""
        import deck_pptx
        import motif
        from pptx import Presentation

        spec = json.loads(brandlib.token_placeholders(
            (BRAND / "templates" / "deck" / "example-deck.json").read_text(encoding="utf-8")))
        spec["slides"] = [s for s in spec["slides"] if s["type"] != "chart"]
        spec["slides"][0]["panel_text"] = "2026 年 12 月"
        with tempfile.TemporaryDirectory() as td:
            out = deck_pptx.build(spec, Path(td) / "d.pptx")
            prs = Presentation(str(out))
        cover = prs.slides[0]
        items = deck_pptx.blocks("cover")[0]
        self.assertEqual(sum(1 for s in cover.shapes if s.shape_type == 5),  # MSO_SHAPE_TYPE.FREEFORM
                         sum(1 for s in items if s[0] == "poly"))
        self.assertTrue(any(s.has_text_frame and s.text_frame.text == spec["slides"][0]["panel_text"] for s in cover.shapes))

        def faces(slide, text):
            return {r.font._rPr.find(deck_pptx.qn("a:latin")).get("typeface")
                    for s in slide.shapes if s.has_text_frame for p in s.text_frame.paragraphs for r in p.runs
                    if r.text == text}

        mono = brandlib.load_tokens()["font"]["mono"]["latin"]
        self.assertEqual(faces(cover, spec["slides"][0]["date"]), {mono})
        self.assertEqual(faces(prs.slides[1], f"02 / {len(spec['slides']):02d}"), {mono})
        self.assertEqual(faces(prs.slides[1], "01"), {mono})  # agenda number
        # weight 500 has no switch in PowerPoint: headings name the Medium faces, Latin and CJK
        f = brandlib.load_tokens()["font"]
        self.assertEqual(faces(prs.slides[1], "目录"), {f["display"]["latin"] + " Medium"})
        ea = {r.font._rPr.find(deck_pptx.qn("a:ea")).get("typeface") for s in prs.slides[1].shapes if s.has_text_frame
              for p in s.text_frame.paragraphs for r in p.runs if r.text == "目录"}
        self.assertEqual(ea, {f["display"]["cjk"] + " Medium"})
        # the logo takes the corner opposite the blocks: bottom-left on the cover and the closing slide
        for slide in (cover, prs.slides[len(prs.slides) - 1]):
            pic = next(s for s in slide.shapes if s.shape_type == 13)  # MSO_SHAPE_TYPE.PICTURE
            self.assertLess(pic.left, prs.slide_width / 4)
            self.assertGreater(pic.top + pic.height, prs.slide_height * 0.85)
        ed = next(i for i, s in enumerate(spec["slides"]) if s["type"] == "editorial")
        self.assertGreaterEqual(sum(1 for s in prs.slides[ed].shapes if s.shape_type == 1), 3)  # canvas and blocks

    def test_native_area_stacks_and_radar_fills_without_alpha(self):
        import deck_pptx
        from pptx import Presentation

        def slide(chart, n):
            return {"type": "chart", "title": "t", "chart": chart, "native": True, "categories": ["a", "b", "c"],
                    "series": [{"name": f"s{i}", "values": [1, 2, 3]} for i in range(n)]}

        with tempfile.TemporaryDirectory() as td:
            out = deck_pptx.build({"slides": [slide("area", 2), slide("radar", 1), slide("radar", 2)]}, Path(td) / "c.pptx")
            prs = Presentation(str(out))
        xml = [next(s for s in sl.shapes if s.has_chart).chart._chartSpace.xml for sl in prs.slides]
        self.assertIn('<c:grouping val="stacked"/>', xml[0])
        self.assertIn('<c:radarStyle val="filled"/>', xml[1])
        self.assertNotIn('val="filled"', xml[2])
        self.assertFalse(any("<a:alpha" in x for x in xml))


class Themes(unittest.TestCase):
    def test_unknown_theme_key_stops(self):
        with self.assertRaises(SystemExit):
            brandlib._merge({"color": {"brand": {"primary": "#000"}}}, {"color": {"brand": {"primay": "#111"}}})

    def test_shipped_themes_merge(self):
        base = json.loads(brandlib.TOKENS_PATH.read_text(encoding="utf-8"))
        for f in (BRAND / "tokens" / "themes").glob("*.json"):
            brandlib._merge(base, json.loads(f.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
