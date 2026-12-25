"""python -m unittest discover tests"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "skills" / "overused" / "scripts" / "overused.py"


class Overused(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def file(self, name, text):
        path = Path(self.dir.name) / name
        path.write_text(text, encoding="utf-8")
        return str(path)

    def run_it(self, *args, text=None):
        r = subprocess.run([sys.executable, str(SCRIPT), *args], input=text.encode() if text is not None else None, capture_output=True)
        return r.returncode, (r.stdout + r.stderr).decode("utf-8")

    def test_overused_shows_proof(self):
        code, out = self.run_it(self.file("a.md", "# Trip\n\nThe market is a rich\ntapestry of smells.\n"))
        self.assertEqual(code, 2)
        self.assertRegex(out, r'OVERUSED +line 4: "tapestry".*AI [\d.]+ in 100 texts, people [\d.]+')

    def test_phrase_over_a_line_break(self):
        self.assertIn("testament to", self.run_it("-", text="It is a testament\nto hard work.")[1])

    def test_plain_writing_passes(self):
        text = "I really like this bike! But the chain is very loud, so I'm taking it back on Friday. In order to pay less, bring your own parts."
        code, out = self.run_it("-", text=text)
        self.assertEqual(code, 0, out)
        self.assertIn("0 overused, 0 style, 0 in a pile-up, 0 to look at", out)

    def test_code_links_and_frontmatter_are_skipped(self):
        text = "---\ntitle: delve\n---\nRun `delve` first.\n\n```\ntapestry\n```\n\nSee [the docs](https://a.com/tapestry).\n"
        self.assertEqual(self.run_it(self.file("a.md", text))[0], 0)

    def test_html_tags_inside_markdown_are_skipped(self):
        text = '<img src="a.svg"\n  alt="tapestry">\n\n<b>delve</b>\n'
        out = self.run_it(self.file("a.md", text))[1]
        self.assertNotIn("tapestry", out)
        self.assertRegex(out, 'line 4: "delve"')

    def test_buttons_alt_text_and_scripts_in_html(self):
        page = '<p>Bikes</p><button><b>Learn more</b></button><img alt="A vibrant shop"><script>"tapestry"</script><button>Book a repair</button>'
        out = self.run_it(self.file("a.html", page))[1]
        self.assertIn('"Learn more"', out)
        self.assertIn("vibrant", out)
        self.assertNotIn("tapestry", out)
        self.assertNotIn("Book a repair", out)

    def test_one_everyday_word_is_fine_but_a_pile_is_not(self):
        self.assertNotIn("PILE-UP", self.run_it("-", text="This is a practical bag.")[1])
        pile = "A practical, robust and comprehensive plan matters. Additionally, it is crucial rather than optional, and particularly valuable."
        self.assertIn("PILE-UP", self.run_it("-", text=pile)[1])

    def test_your_own_voice_is_left_alone(self):
        mine = self.file("mine.md", "The vibrant green one. I said vibrant and I meant it.")
        text = self.file("a.md", "A vibrant tapestry.")
        out = self.run_it(text, "--mine", mine)[1]
        self.assertIn("Left alone, because it's how you write: vibrant", out)
        self.assertNotIn('"vibrant"', out)
        self.assertIn('"tapestry"', out)

    def test_new_and_lost_facts(self):
        old = self.file("old.md", "We fixed 40 bikes in Tampa with Rosa last year.")
        same = self.file("same.md", "Last year we fixed 40 bikes with Rosa in Tampa.")
        new = self.file("new.md", "Last year we fixed 55 bikes in Tampa, says Marco.")
        self.assertEqual(self.run_it(same, "--before", old)[0], 0)
        code, out = self.run_it(new, "--before", old)
        self.assertEqual(code, 2)
        for line in ("NEW      number that wasn't in the original: 55", "NEW      name that wasn't in the original: Marco",
                     "GONE     number that was in the original: 40", "GONE     name that was in the original: Rosa"):
            self.assertIn(line, out)

    def test_problems_are_reported(self):
        self.assertEqual(self.run_it("nope.md")[0], 1)
        self.assertEqual(self.run_it(self.file("a.docx", "x"))[0], 1)
        code, out = self.run_it(self.file("a.html", "<div id='app'></div>"))
        self.assertEqual(code, 1)
        self.assertIn("No words found", out)

    def test_records(self):
        self.assertIn("late 2026", self.run_it("--record", "delve")[1])
        self.assertIn("in order to", self.run_it("--fine")[1])
        self.assertIn("No sign called", self.run_it("--record", "zzz")[1])


if __name__ == "__main__":
    unittest.main()
