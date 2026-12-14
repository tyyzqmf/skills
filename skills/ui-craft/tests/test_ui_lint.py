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


def rules(src: str, suffix: str = ".html") -> dict[str, str]:
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / f"page{suffix}"
        f.write_text(src, encoding="utf-8")
        return {x.rule: x.level for x in ui_lint.lint_file(f)}


class Fixtures(unittest.TestCase):
    def test_ai_dashboard_shows_the_static_tells(self):
        found = {x.rule for x in ui_lint.lint_file(SKILL / "evals/files/ai-dashboard.html")}
        for rule in ("emoji", "transition-all", "ease-in", "exclaim", "filler", "caps-heading", "radius", "gradient",
                     "tabular-nums", "cjk-font", "cjk-line-height", "cjk-tracking", "cjk-space"):
            self.assertIn(rule, found)

    def test_command_menu_shows_the_motion_tells(self):
        found = {x.rule for x in ui_lint.lint_file(SKILL / "evals/files/CommandMenu.tsx")}
        self.assertTrue({"transition-all", "ease-in", "scale-0", "duration"} <= found)
        self.assertNotIn("emoji", found)  # the ⌘K in a comment is not interface text
        self.assertNotIn("cjk-font", found)

    def test_exit_code(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(ui_lint.main([str(SKILL / "evals/files")]), 1)
        self.assertIn("FAIL", out.getvalue())


class Rules(unittest.TestCase):
    def test_emoji_only_in_interface_text(self):
        self.assertEqual(rules("<h1>🚀 发布</h1>").get("emoji"), "FAIL")
        self.assertNotIn("emoji", rules("<!-- 🚀 --><h1>发布</h1>"))
        self.assertNotIn("emoji", rules("// 🚀 launch\nconst a = 1;\n", ".tsx"))
        self.assertEqual(rules('const label = "已完成 ✅";\n', ".tsx").get("emoji"), "FAIL")
        self.assertNotIn("emoji", rules("<p>已完成 ✓</p>"))

    def test_rules_quoted_in_comments_do_not_count(self):
        src = "// ease-in starts slowly; never use `transition: all`\n/* scale(0) */\nconst x = 1;\n"
        self.assertEqual(rules(src, ".tsx"), {})
        self.assertEqual(rules("<!-- transition: all 1s ease-in --><p>ok</p>"), {})

    def test_ignore_marker(self):
        self.assertNotIn("emoji", rules('const reactions = ["👍", "🎉"]; // ui-lint-ignore\n', ".ts"))

    def test_motion_rules(self):
        self.assertIn("transition-all", rules("<div class='transition-all duration-200'></div>"))
        self.assertIn("ease-in", rules(".a { transition: opacity 200ms ease-in; }", ".css"))
        self.assertEqual(rules(".a { transition: transform 200ms ease-in-out; }", ".css"), {})
        self.assertIn("scale-0", rules("<motion.div initial={{ scale: 0 }} />", ".tsx"))
        self.assertNotIn("scale-0", rules("<motion.div initial={{ scale: 0.95, opacity: 0 }} />", ".tsx"))

    def test_duration_exceptions(self):
        self.assertIn("duration", rules(".menu { transition: opacity 400ms ease; }", ".css"))
        self.assertNotIn("duration", rules(".modal { transition: transform 400ms var(--ease-out); }", ".css"))
        self.assertNotIn("duration", rules(".spin { animation: spin 1s linear infinite; }", ".css"))
        self.assertIn("duration", rules("animate(el, { x: 10 }, { duration: 0.6 })\n", ".ts"))

    def test_exclaim_skips_tailwind_important(self):
        self.assertIn("exclaim", rules("<button>保存成功！</button>"))
        self.assertNotIn("exclaim", rules('<div className="font-bold! p-4">保存</div>\n', ".tsx"))
        self.assertNotIn("exclaim", rules("if (!ready) return null;\n", ".ts"))

    def test_radius_and_gradient(self):
        self.assertIn("radius", rules(".card { border-radius: 32px; }", ".css"))
        self.assertNotIn("radius", rules(".pill { border-radius: 9999px; }", ".css"))
        self.assertIn("gradient", rules("<div class='bg-gradient-to-r from-purple-500'></div>"))
        self.assertNotIn("gradient", rules(".fade { mask-image: linear-gradient(#000, transparent); }", ".css"))

    def test_cjk_rules_need_chinese_text(self):
        css = "<style>body { font-family: Inter, sans-serif; line-height: 1.4; letter-spacing: -0.01em; }</style>"
        self.assertTrue({"cjk-font", "cjk-line-height", "cjk-tracking"} <= set(rules(css + "<p>订单</p>")))
        self.assertFalse({"cjk-font", "cjk-line-height", "cjk-tracking"} & set(rules(css + "<p>Orders</p>")))
        good = '<style>body { font-family: Inter, "PingFang SC", sans-serif; line-height: 1.7; }</style><p>订单</p>'
        self.assertEqual(rules(good), {})

    def test_cjk_space_allows_dates_and_units(self):
        self.assertIn("cjk-space", rules("<p>共3个项目</p>"))
        self.assertNotIn("cjk-space", rules("<p>共 3 个项目，12月14日，1.2万</p>"))

    def test_tabular_nums(self):
        self.assertIn("tabular-nums", rules("<p>¥86,420.50</p>"))
        self.assertNotIn("tabular-nums", rules("<p class='tabular-nums'>¥86,420.50</p>"))

    def test_folder_walk_skips_node_modules(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "node_modules").mkdir()
            (Path(d) / "node_modules" / "x.css").write_text(".a{transition: all 1s}")
            (Path(d) / "a.css").write_text(".a{color:red}")
            self.assertEqual([f.name for f in ui_lint.iter_files([d])], ["a.css"])


if __name__ == "__main__":
    unittest.main()
