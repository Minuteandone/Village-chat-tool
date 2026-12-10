from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from script_syntax import Scripts, preflight


class TestScripts(unittest.TestCase):
    def extract(self, source):
        parser = Scripts()
        parser.feed(source)
        parser.close()
        return parser.scripts

    def test_data_and_external_are_ignored(self):
        source = '<script src="offline.js">not valid!</script>'
        source += '<script type="application/json">not parsed here</script>'
        source += '<script language="javascript">2+2;</script>'
        self.assertEqual([s.source for s in self.extract(source)], ['2+2;'])

    def test_inert_templates_and_content(self):
        source = '<template><template><script>bad!</script></template></template>'
        source += '<textarea><script>wrong!</script></textarea><script>right();</script>'
        self.assertEqual([s.source for s in self.extract(source)], ['right();'])

    def test_raw_source_and_line(self):
        script, = self.extract('<h1>Hi</h1>\n<script\n type="module">\na < b && c > d;\n</script>')
        self.assertEqual((script.line, script.kind, script.source),
                         (3, "module", "\na < b && c > d;\n"))


@unittest.skipUnless(shutil.which("node"),"Node unavailable")
class TestPreflight(unittest.TestCase):
    def test_valid_code_does_not_run_or_resolve_imports(self):
        content = '<script>throw Error("never execute");</script>'
        content += '<script type="module">import "https://example.invalid/never.js";</script>'
        with tempfile.TemporaryDirectory() as folder:
            page=Path(folder)/"test.html"
            page.write_text(content)
            self.assertEqual(preflight(page,"node"),(2,[]))
            self.assertEqual(page.read_text(),content)

    def test_missing_comma_and_classic_top_level_return(self):
        content = '<p>x</p>\n<script>\nconst entries = [\n{title:"one"}\n{title:"two"}\n];\n</script>'
        content += '\n<script>return;</script>'
        with tempfile.TemporaryDirectory() as folder:
            page=Path(folder)/"broken.html"
            page.write_text(content)
            count,errors=preflight(page,"node")
            self.assertEqual(count,2)
            self.assertIn("broken.html:5: classic script",errors[0])
            self.assertIn("broken.html:8: classic script",errors[1])

    def test_module_failure_and_cli(self):
        here=Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as folder:
            page=Path(folder)/"bad.html"
            page.write_text('<script type="module">\nimport { from "bad";\n</script>')
            result=subprocess.run([sys.executable,"-B",str(here/"script_syntax.py"),str(page)],
                                  text=True,capture_output=True)
            self.assertEqual(result.returncode,1)
            self.assertIn("bad.html:2: module script",result.stderr)
            page.write_text('<script>unfinished')
            self.assertIn("unclosed inline script",preflight(page,"node")[1][0])


if __name__=="__main__":
    unittest.main()
