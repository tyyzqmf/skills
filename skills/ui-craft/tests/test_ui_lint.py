"""Tests for scripts/ui_lint.py: each rule fires on its tell and stays quiet on the fix."""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
import ui_lint  # noqa: E402


def findings(src: str, suffix: str = ".html", has_cjk=None):
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / f"page{suffix}"
        f.write_text(src, encoding="utf-8")
        return ui_lint.lint_file(f, has_cjk)


def rules(src: str, suffix: str = ".html", has_cjk=None) -> dict[str, str]:
    return {x.rule: x.level for x in findings(src, suffix, has_cjk)}


def run(args):
    with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
        code = ui_lint.main(args)
    return code, out.getvalue(), err.getvalue()


class Fixtures(unittest.TestCase):
    def test_ai_dashboard_shows_the_static_tells(self):
        found = {x.rule for x in ui_lint.lint_file(SKILL / "evals/files/ai-dashboard.html")}
        for rule in ("emoji", "transition-all", "ease-in", "exclaim", "filler", "caps-heading", "radius", "gradient",
                     "tabular-nums", "cjk-font", "cjk-line-height", "cjk-tracking", "cjk-space"):
            with self.subTest(rule=rule):
                self.assertIn(rule, found)

    def test_command_menu_shows_the_motion_tells(self):
        found = {x.rule for x in ui_lint.lint_file(SKILL / "evals/files/CommandMenu.tsx")}
        self.assertTrue({"transition-all", "ease-in", "scale-0", "duration"} <= found)
        self.assertNotIn("emoji", found)  # the ⌘K in a comment is not interface text
        self.assertNotIn("cjk-font", found)


class Cli(unittest.TestCase):
    def test_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            warn_only = Path(d) / "a.html"
            warn_only.write_text("<p>Saved!</p>")
            self.assertEqual(run([str(warn_only)])[0], 0)
            self.assertEqual(run([str(SKILL / "evals/files")])[0], 1)
            code, _, err = run([str(warn_only), str(Path(d) / "missing")])
            self.assertEqual(code, 2)
            self.assertIn("no such file", err)
            self.assertEqual(run([d + "/empty-dir-that-is-missing"])[0], 2)
        self.assertEqual(run([])[0], 2)
        self.assertEqual(run(["-h"])[0], 0)

    def test_only_motion_basics_fail(self):
        self.assertEqual(set(ui_lint.LEVEL), {"emoji", "transition-all", "ease-in", "scale-0"})
        self.assertLessEqual(set(ui_lint.LEVEL), set(ui_lint.MESSAGES))

    def test_folder_walk(self):
        with tempfile.TemporaryDirectory() as d:
            for rel in ("a.css", "src/B.TSX", "src/app.min.js", "src/notes.md", "dist/x.js", "node_modules/x.css",
                        ".git/x.js", ".svelte-kit/x.js"):
                f = Path(d) / rel
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(".a{color:red}")
            self.assertEqual(sorted(f.relative_to(d).as_posix() for f in ui_lint.iter_files([d])), ["a.css", "src/B.TSX"])

    def test_chinese_rules_reach_a_shared_stylesheet(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "globals.css").write_text("body { font-family: Inter, sans-serif; line-height: 1.4; }")
            (Path(d) / "page.tsx").write_text("export const P = () => <p>订单</p>;\n")
            _, out, _ = run([d])
            self.assertIn("cjk-font", out)
            self.assertIn("cjk-line-height", out)


class InterfaceText(unittest.TestCase):
    def test_emoji_only_in_interface_text(self):
        self.assertEqual(rules("<h1>🚀 发布</h1>").get("emoji"), "FAIL")
        self.assertNotIn("emoji", rules("<!-- 🚀 --><h1>发布</h1>"))
        self.assertNotIn("emoji", rules("// 🚀 launch\nconst a = 1;\n", ".tsx"))
        self.assertNotIn("emoji", rules("<div>{/* 🚀 todo */}</div>\n", ".tsx"))
        self.assertEqual(rules('const label = "已完成 ✅";\n', ".tsx").get("emoji"), "FAIL")
        self.assertIn("emoji", rules('<input placeholder="搜索🔍">'))

    def test_text_symbols_are_not_emoji(self):
        self.assertNotIn("emoji", rules("<p>★★★☆☆ ☰ ⚠ ✓ ✕ ➜</p>"))
        self.assertIn("emoji", rules("<p>⚠️ 注意</p>"))

    def test_jsx_text_with_expressions(self):
        for src in ("<p>Welcome back, {name}! 🎉</p>", "<p>欢迎回来，{n}！🎉</p>"):
            with self.subTest(src=src):
                self.assertTrue({"emoji", "exclaim"} <= set(rules(src + "\n", ".tsx")))
        self.assertIn("exclaim", rules("<p>You have {n} new messages!</p>\n", ".tsx"))
        for src in ("<p>Are you sure? Deleting is permanent! 🗑️</p>", "<p>Saved; reload now! 🎉</p>",
                    "<p>Total {fmt(n, { cur })}! 🎉</p>", '<p>{t("hi", { n })} 🎉</p>'):
            with self.subTest(src=src):
                self.assertIn("emoji", rules(src + "\n", ".tsx"))
        self.assertEqual(rules("const x = useState<number>(0);\nif (a > b && c < d) go();\n", ".tsx"), {})

    def test_vue_svelte_astro(self):
        vue = '<template>\n<p>完成 🎉</p>\n</template>\n<script setup>\n// 🚀\nconst go = "🚀 go"\n</script>\n'
        lines = sorted(x.line for x in findings(vue, ".vue") if x.rule == "emoji")
        self.assertEqual(lines, [2, 6])
        svelte = "<script>let x = 'Saved!'</script><h1>OVERVIEW</h1><style>.a{transition: all 1s}</style>"
        self.assertTrue({"exclaim", "caps-heading", "transition-all", "duration"} <= set(rules(svelte, ".svelte")))
        astro = "---\n// 🚀 rocket comment\nconst t = 1;\n---\n<p>订单</p>\n"
        self.assertNotIn("emoji", rules(astro, ".astro"))
        self.assertNotIn("tabular-nums", rules('---\nconst price = "$10";\n---\n<p>价格</p>\n', ".astro"))

    def test_multiline_text_reports_its_own_line(self):
        src = "<button>\n  🚀 Launch\n</button>"
        self.assertEqual([x.line for x in findings(src) if x.rule == "emoji"], [2])
        self.assertEqual(rules("<button>\n  🚀 Launch <!-- ui-lint-ignore -->\n</button>"), {})
        attr = '<input\n  class="a"\n  placeholder="🚀 Search"\n>'
        self.assertEqual([x.line for x in findings(attr) if x.rule == "emoji"], [3])

    def test_ignore_marker(self):
        self.assertNotIn("emoji", rules('const reactions = ["👍", "🎉"]; // ui-lint-ignore\n', ".ts"))
        self.assertIn("emoji", rules('const reactions = ["👍", "🎉"];\n', ".ts"))
        self.assertEqual([x.line for x in findings('// ui-lint-ignore\nconst a = "🎉";\n', ".ts")], [2])
        css = ".a{transition: transform 1s} /* ui-lint-ignore */\n.b{transition: all 200ms}"
        self.assertEqual([(x.rule, x.line) for x in findings(css, ".css")], [("transition-all", 2)])

    def test_comments_and_strings(self):
        src = "// ease-in starts slowly; never use `transition: all`\n/* scale(0) */\nconst x = 1;\n"
        self.assertEqual(rules(src, ".tsx"), {})
        self.assertEqual(rules("<!-- transition: all 1s ease-in --><p>ok</p>"), {})
        self.assertIn("transition-all", rules(".a { background: url(//cdn.x/a.png); transition: all 1s; }", ".scss"))
        self.assertIn("emoji", rules('const t = "a//b 🚀";\n', ".ts"))
        self.assertIn("transition-all", rules('const h = { Accept: "*/*" };\nconst c = "transition-all";\n', ".ts"))
        self.assertEqual(rules("const A = () => <p>Don't go</p>; // transition: all\n", ".tsx"), {})
        self.assertEqual(rules("const re = /[\"']/g; // ease-in note\n", ".ts"), {})
        self.assertEqual(rules("const A = () => <p>Press ` to open</p>;\nconst b = 1;\n/* transition: all */\n", ".tsx"), {})


class Rules(unittest.TestCase):
    def test_motion_rules(self):
        self.assertIn("transition-all", rules("<div class='transition-all duration-200'></div>"))
        self.assertIn("transition-all", rules(".a { transition-property: all; }", ".css"))
        self.assertIn("ease-in", rules(".a { transition: opacity 200ms ease-in; }", ".css"))
        self.assertIn("ease-in", rules('animate(el, { x: 1 }, { ease: "easeIn" })\n', ".ts"))
        self.assertEqual(rules(".a { transition: transform 200ms ease-in-out; }", ".css"), {})
        self.assertNotIn("ease-in", rules('animate(el, { x: 1 }, { ease: "easeInOut" })\n', ".ts"))
        self.assertIn("scale-0", rules("<motion.div initial={{ scale: 0 }} />", ".tsx"))
        self.assertIn("scale-0", rules("<div class='scale-0'></div>"))
        self.assertNotIn("scale-0", rules("<motion.div initial={{ scale: 0.95, opacity: 0 }} />", ".tsx"))

    def test_durations(self):
        self.assertIn("duration", rules(".menu { transition: opacity 400ms ease; }", ".css"))
        self.assertIn("duration", rules("<div class='duration-500'></div>"))
        self.assertIn("duration", rules("<div class='duration-[600ms]'></div>"))
        self.assertNotIn("duration", rules("<div class='duration-300'></div>"))
        self.assertNotIn("duration", rules(".a { transition: opacity 200ms ease-out 400ms; }", ".css"))
        self.assertNotIn("duration", rules(".modal {\n  transition: transform 400ms;\n}", ".css"))
        self.assertIn("duration", rules(".modal {\n  transition: transform 1200ms;\n}", ".css"))
        self.assertNotIn("duration", rules(".spin { animation: spin 1s linear infinite; }", ".css"))
        self.assertIn("duration", rules("animate(el, { x: 10 }, { duration: 0.6 })\n", ".ts"))
        self.assertNotIn("duration", rules('const steps = [{ name: "Build", duration: 5 }];\n', ".ts"))
        self.assertNotIn("duration", rules('toast.success("Saved", {\n  duration: 4000 })\n', ".ts"))
        framer = "<motion.div\n  animate={{ x: 1 }}\n  transition={{\n    type: 'tween',\n    ease: 'easeOut',\n    duration: 0.6,\n  }}\n/>\n"
        self.assertIn("duration", rules(framer, ".tsx"))

    def test_exclaim(self):
        self.assertIn("exclaim", rules("<button>保存成功！</button>"))
        self.assertIn("exclaim", rules("<p>Welcome back!</p>"))
        self.assertIn("exclaim", rules("<button>Sign-up!</button>"))
        for cls in ("font-bold! p-4", "in-data-[slot=dialog-content]:rounded-lg!", "md:p-4!"):
            with self.subTest(cls=cls):
                self.assertNotIn("exclaim", rules(f'<div className="{cls}">保存</div>\n', ".tsx"))
        self.assertNotIn("exclaim", rules('const s = "a !== b";\n', ".ts"))

    def test_filler(self):
        self.assertIn("filler", rules("<p>Seamless, AI-powered insights</p>"))
        self.assertIn("filler", rules("<p>一站式管理</p>"))
        self.assertNotIn("filler", rules("<button>Unlock account</button>"))

    def test_caps_heading(self):
        self.assertIn("caps-heading", rules('<h2 className="t">OVERVIEW METRICS</h2>\n', ".tsx"))
        self.assertNotIn("caps-heading", rules("<h1>{title}</h1>\n", ".tsx"))
        self.assertNotIn("caps-heading", rules("<h2>API / SDK</h2>"))
        self.assertNotIn("caps-heading", rules("{/* <h1>OVERVIEW</h1> */}\n// <h1>OVERVIEW</h1>\n", ".tsx"))

    def test_radius(self):
        for src in (".card { border-radius: 32px; }", ".card { border-radius: 0 0 32px 32px; }",
                    ".card { border-radius: 2rem; }", ".card { border-radius: 20px; }"):
            with self.subTest(src=src):
                self.assertIn("radius", rules(src, ".css"))
        for cls in ("rounded-[32px]", "rounded-[2rem]", "rounded-3xl", "rounded-t-4xl"):
            with self.subTest(cls=cls):
                self.assertIn("radius", rules(f"<div class='{cls}'></div>"))
        self.assertNotIn("radius", rules(".pill { border-radius: 9999px; } .c { border-radius: 16px; }", ".css"))
        self.assertNotIn("radius", rules("<div class='rounded-xl rounded-full'></div>"))

    def test_gradient(self):
        self.assertIn("gradient", rules("<div class='bg-gradient-to-r from-purple-500'></div>"))
        self.assertIn("gradient", rules(".a { background-image: radial-gradient(#fff, #000); }", ".css"))
        self.assertNotIn("gradient", rules(".fade { mask-image: linear-gradient(#000, transparent); }", ".css"))

    def test_cjk_rules_need_chinese_text(self):
        css = "<style>body { font-family: Inter, sans-serif; line-height: 1.4; letter-spacing: -0.01em; }</style>"
        self.assertTrue({"cjk-font", "cjk-line-height", "cjk-tracking"} <= set(rules(css + "<p>订单</p>")))
        self.assertFalse({"cjk-font", "cjk-line-height", "cjk-tracking"} & set(rules(css + "<p>Orders</p>")))
        good = '<style>body { font-family: Inter, "PingFang SC", sans-serif; line-height: 1.7; }</style><p>订单</p>'
        self.assertEqual(rules(good), {})
        self.assertNotIn("cjk-font", rules('<style>body{font-family:"Noto Serif SC", serif}</style><p>订单</p>'))
        self.assertIn("cjk-line-height", rules("<style>html { line-height: 1.4 !important; }</style><p>订单</p>"))
        self.assertIn("cjk-tracking", rules("<h1 class='tracking-tight'>订单</h1>"))

    def test_bad_number_does_not_crash(self):
        self.assertEqual(rules("<style>body{line-height: 1.5.2;}</style><p>订单</p>"), {})

    def test_cjk_space(self):
        self.assertIn("cjk-space", rules("<p>共3个项目</p>"))
        self.assertNotIn("cjk-space", rules("<p>共 3 个项目，12月14日，1.2万，K线，T恤，B站，查看K线图</p>"))

    def test_tabular_nums(self):
        self.assertIn("tabular-nums", rules("<p>¥86,420.50</p>"))
        self.assertIn("tabular-nums", rules("<p>{count} 单，退款率 1.8%</p>\n", ".tsx"))
        self.assertNotIn("tabular-nums", rules("<p class='tabular-nums'>¥86,420.50</p>"))
        self.assertNotIn("tabular-nums", rules("<p style='font-feature-settings:\"tnum\"'>12%</p>"))
        shadcn = 'const c = "max-w-[calc(100%-2rem)] translate-x-[-50%]";\n<div style={{ width: "100%" }} />\n'
        self.assertNotIn("tabular-nums", rules(shadcn, ".tsx"))

    def test_one_finding_per_rule_and_line(self):
        self.assertEqual(len([x for x in findings('<button title="Save!">Save!</button>\n', ".tsx")
                              if x.rule == "exclaim"]), 1)


if __name__ == "__main__":
    unittest.main()
