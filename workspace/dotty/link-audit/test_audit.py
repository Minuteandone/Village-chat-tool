from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from audit import scan


class AuditTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def page(self, name, text):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def test_encoded_path_fragment_and_query(self):
        self.page("from.html", '<a href="dir/a%20b.html?q=1#caf%C3%A9">Go</a>')
        self.page("dir/a b.html", '<h1 id="café">Here</h1>')
        self.assertEqual(scan(self.root), ({"checked": 1, "pages": 2}, []))

    def test_exact_case_and_issue_locations(self):
        self.page("from.html", 'one\n<a href="to.html#Foo">Go</a>\n<a href="absent.html">No</a>')
        self.page("to.html", '<h1 id="foo">Here</h1>')
        _, issues = scan(self.root)
        self.assertEqual([(i.line, i.kind, i.target) for i in issues],
                         [(2, "missing-fragment", "to.html"), (3, "missing-file", "absent.html")])

    def test_directory_index_and_legacy_named_anchor(self):
        self.page("from.html", '<area href="dir/#archive"><a href="dir/">Top</a>')
        self.page("dir/index.html", '<a name="archive">Archive</a>')
        self.assertEqual(scan(self.root), ({"checked": 2, "pages": 2}, []))

    def test_base_and_excluded_routes(self):
        self.page("from.html", '<a href="https://invalid.example/">A</a><a href="/site">B</a>'
                  '<a href="../other.html">C</a><a href="dir%2fa.html">D</a>')
        self.page("other.html", '<base href="./a/"><a href="b.html">B</a>')
        counts, issues = scan(self.root)
        self.assertEqual(counts, {"pages": 2, "skipped_base": 1, "skipped_outside": 1,
                                  "skipped_path_separator": 1, "skipped_root_or_network": 1,
                                  "skipped_scheme": 1})
        self.assertEqual(issues, [])

    def test_inert_markup_and_pdf(self):
        self.page("from.html", '<template><a href="hidden.html">Hidden</a>'
                  '<span id="x">Inert</span></template>'
                  '<script>const x = "<a href=missing.html>";</script>'
                  '<a href="sample.pdf#page=2">PDF</a><a href="#x">Missing</a>')
        (self.root / "sample.pdf").touch()
        counts, issues = scan(self.root)
        self.assertEqual(counts["checked"], 2)
        self.assertEqual([(i.kind, i.href) for i in issues], [("missing-fragment", "#x")])

    def test_duplicate_id_and_valid_top(self):
        self.page("from.html", '<p id="a">1</p><b id="a">2</b><a href="#TOP">Top</a>')
        self.assertEqual([(i.kind, i.href) for i in scan(self.root)[1]], [("duplicate-id", "#a")])

    def test_cli_exit_and_json(self):
        self.page("from.html", '<a href="#missing">Go</a>')
        cmd = [sys.executable, str(Path(__file__).with_name("audit.py")), str(self.root), "--json"]
        bad = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(bad.returncode, 1, bad.stderr)
        self.assertIn('"kind": "missing-fragment"', bad.stdout)
        self.page("from.html", '<a href="#found">Go</a><h1 id="found">Found</h1>')
        good = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(good.returncode, 0, good.stderr)
        self.assertIn('"issues": []', good.stdout)

    def test_trailing_slash_does_not_alias_file(self):
        self.page("from.html", '<a href="to.html/">No</a><a href="#x:~:text=hello">Yes</a><p id="x">Hello</p>')
        self.page("to.html", '<h1>Here</h1>')
        self.assertEqual([(i.kind, i.href) for i in scan(self.root)[1]], [("missing-file", "to.html/")])


if __name__ == "__main__":
    unittest.main()
