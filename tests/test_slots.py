import contextlib
import io
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import slots  # noqa: E402


def run(*args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = slots.main([str(a) for a in args])
    return code, out.getvalue(), err.getvalue()


def messages(text):
    return " | ".join(f["message"] for f in slots.check(slots.read_library(text)))


class SlotsTest(unittest.TestCase):
    def test_clean_library_passes(self):
        code, out, _ = run("check", ROOT / "examples/library.md")
        self.assertEqual(code, 0, out)
        self.assertIn("3 prompts, 0 finding(s)", out)

    def test_messy_library_is_reported(self):
        code, out, _ = run("check", ROOT / "examples/messy.md")
        self.assertEqual(code, 1)
        for part in ("square brackets", "corner brackets", "angle brackets", "blank line", "same title", "spaces may be"):
            self.assertIn(part, out)

    def test_convert_keeps_headings_links_and_tags(self):
        text, count = slots.convert("【風格】\n畫【城市】\n[NAME] [LINK](x) ![ALT TEXT](x) <br> <first name>")
        self.assertEqual(text, "【風格】\n畫{{城市}}\n{{NAME}} [LINK](x) ![ALT TEXT](x) <br> {{first name}}")
        self.assertEqual(count, 3)

    def test_fill_uses_values_then_defaults(self):
        self.assertEqual(slots.fill("{{a}} {{b|two}} {{b}}", {"a": "{{b}}"}), "{{b}} two two")
        with self.assertRaisesRegex(ValueError, "a, c"):
            slots.fill("{{a}} {{b|x}} {{c}}", {"a": " "})

    def test_broken_and_conflicting_slots(self):
        self.assertIn("broken", messages("## A\nhello {{name"))
        self.assertIn("broken", messages("## A\nhello {{}}"))
        self.assertIn("different defaults", messages("## A\n{{x|1}} {{x|2}}"))

    def test_near_duplicates(self):
        body = "A quiet harbor at dawn with three boats and a red lamp. "
        self.assertIn("almost the same", messages(f"## A\n{body}one\n## B\n{body}two"))

    def test_heading_inside_code_is_not_a_prompt(self):
        self.assertEqual(len(slots.read_library("## A\n```\n## not a prompt\n```")), 1)

    def test_fill_from_the_command_line(self):
        code, out, _ = run("fill", ROOT / "examples/library.md", "window seat", "--csv", ROOT / "examples/cities.csv")
        self.assertEqual(code, 0)
        self.assertIn("Tainan seen from a train window in early spring", out)
        self.assertIn("Lisbon seen from a train window in late autumn", out)
        self.assertEqual(run("fill", ROOT / "examples/library.md", "window", "--set", "town=x")[0], 2)
        self.assertEqual(run("fill", ROOT / "examples/library.md", "nothing like this")[0], 2)


if __name__ == "__main__":
    unittest.main()
