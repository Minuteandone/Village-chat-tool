from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from audit import classify, scan, inventory


class Audit(unittest.TestCase):
    def test_classifies_relative_and_root_independently(self):
        self.assertEqual(classify("photo.svg"),"relative")
        self.assertEqual(classify("/photo.svg"),"origin-path")
        self.assertEqual(classify("//example.net/photo.svg"),"network")

    def test_ordinary_navigation_is_not_a_dependency(self):
        r=scan('<a href="../other.html">another page</a><a href="https://example.net/">web</a>')
        self.assertEqual((r["result"],r["links"]),("none-found",2))
        self.assertEqual(r["local_html_links"],["../other.html"])

    def test_embeds_and_local_fragment_do_not_flag(self):
        r=scan('<img src="DATA:image/png;base64,aa"><audio src="data:audio/wav;base64,abc"></audio><svg><use href="#mark"/></svg>')
        self.assertEqual(r["resources"],[])

    def test_css_lines_and_comment(self):
        a=scan('<style>/* url(fake.png) */\n@import "relative.css";\n body{background:url(https://example.net/a.png)}</style>')
        self.assertEqual([(r["line"],r["url"]) for r in a["resources"]],[(2,"relative.css"),(3,"https://example.net/a.png")])

    def test_style_attribute_and_svg_reference(self):
        r=scan('<div style="background:url(paper.png)"></div><svg><image xlink:href="inside.svg"/></svg>')
        self.assertEqual([x["where"] for x in r["resources"]],["style attribute","image[xlink:href]"])

    def test_runtime_hint_not_dependency(self):
        r=scan('<script>fetch(dataURL)</script>')
        self.assertEqual((r["result"],r["inline_scripts"]),("review",1))
        self.assertEqual(r["resources"],[])

    def test_data_script_has_no_runtime_hint(self):
        self.assertEqual(scan('<script type="application/json">{"name":"fetch()"}</script>')["result"],"none-found")

    def test_embedded_documents_and_source_sets_need_review(self):
        r=scan('<img srcset="a.jpg 1x, b.jpg 2x"><iframe srcdoc="&lt;img&gt;"></iframe><base href="https://example.net">')
        self.assertEqual((r["result"],len(r["review"])),("review",3))

    def test_preload_not_canonical(self):
        r=scan('<link rel="canonical" href="https://example.net"><link rel="modulepreload" href="helper.js">')
        self.assertEqual([x["url"] for x in r["resources"]],["helper.js"])

    def test_manifest_does_not_escape_root(self):
        with TemporaryDirectory() as t:
            root=Path(t); (root/"list").write_text("../other.html\n")
            with self.assertRaises(ValueError): inventory(root,root/"list")

    def test_manifest_rejects_duplicates(self):
        with TemporaryDirectory() as t:
            root=Path(t); (root/"x.html").write_text("<p>Example</p>"); (root/"list").write_text("x.html\nx.html\n")
            with self.assertRaises(ValueError): inventory(root,root/"list")



class Guard(unittest.TestCase):
    def result(self,html,*args):
        from subprocess import run
        from sys import executable
        with TemporaryDirectory() as t:
            root=Path(t)
            (root/"case.html").write_text(html,encoding="utf-8")
            (root/"list").write_text("case.html\n",encoding="utf-8")
            output=run([executable,"-B",str(Path(__file__).with_name("audit.py")),t,str(root/"list"),*args],
                       capture_output=True,text=True)
            self.assertEqual((root/"case.html").read_text(encoding="utf-8"),html)
            return output

    def test_blocks_relative_and_network_sources(self):
        r=self.result('<img src="a.png">\n<script src="https://example.net/b.js"></script>',"--check")
        self.assertEqual(r.returncode,1)
        self.assertIn('2 declared outside assets',r.stdout)
        self.assertIn('"case.html":2: asset:',r.stdout)

    def test_passes_links_and_embedded_media(self):
        r=self.result('<a href="second.html">Next</a><audio src="data:audio/wav;base64,AA"></audio>',"--check")
        self.assertEqual(r.returncode,0)
        self.assertIn('1 local HTML navigation links',r.stdout)
        self.assertIn('Static check only',r.stdout)

    def test_review_is_only_fatal_with_strict_switch(self):
        html='<script>fetch(dataURL)</script><img src="blob:local">'
        r=self.result(html,"--check")
        self.assertEqual(r.returncode,0)
        self.assertIn('2 review hints',r.stdout)
        self.assertEqual(self.result(html,"--check","--strict-review").returncode,1)

    def test_report_still_and_invalid_flags(self):
        import json
        self.assertEqual(json.loads(self.result("<p>Only text.</p>").stdout)["pages"],1)
        self.assertEqual(self.result("<p>Only text.</p>","--strict-review").returncode,2)


if __name__=="__main__":
    unittest.main()
