from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from receipt import scan


class BundleCheck(unittest.TestCase):
    def test_download_safe_markup(self):
        p=scan("""<!-- <img src="ignored.png"> -->
<svg><use href="#id"/><image xlink:href="data:image/gif;base64,A"/></svg>
<a href="https://example.org/">Optional link</a><link rel="canonical" href="http://example.org">
<audio src='data:audio/wav;base64,A'></audio>
<script>const sample = '<img src="ignored.png">';</script>
<style>.mask { fill:url(#id); content:"url(fake.png)" } /* url(comment.png) */</style>""")
        self.assertEqual(p.findings,[])
        self.assertEqual((p.embedded,p.fragments,p.scripts),(2,2,1))

    def test_declared_dependencies(self):
        p=scan("""<script src="main.js"></script>
<link rel="stylesheet" href="//example.org/theme.css">
<video poster="/poster.jpg" src="data:video/mp4,A"><track src="speech.vtt"></video>
<object data="file:///room/portrait.svg"></object>
<style>
@import "print.css";
.c {background:url('a b.png')}
</style>
<span style="background:url(https://example.org/x?a=1&amp;b=2)">""")
        self.assertEqual([(x.line,x.slot,x.kind,x.value) for x in p.findings],[
            (1,"script[src]","same folder or relative path","main.js"),
            (2,"link[href]","network","//example.org/theme.css"),
            (3,"video[poster]","root path","/poster.jpg"),
            (3,"track[src]","same folder or relative path","speech.vtt"),
            (4,"object[data]","other scheme","file:///room/portrait.svg"),
            (6,"CSS","same folder or relative path","print.css"),
            (7,"CSS","same folder or relative path","a b.png"),
            (9,"CSS","network","https://example.org/x?a=1&b=2"),
        ])

    def test_uncertain_constructs_are_not_a_pass(self):
        p=scan("""<base href="https://example.org"><img srcset="a 1x,b 2x">
<iframe srcdoc="&lt;img src=one.png&gt;"></iframe>
<meta http-equiv="Refresh" content="1;url=/another">""")
        self.assertEqual([x.slot for x in p.findings],["base[href]","img[srcset]","iframe[srcdoc]","meta refresh"])
        self.assertTrue(all(x.kind=="manual review" for x in p.findings))

    def test_svg_dependencies_and_plain_paints(self):
        p=scan("""<svg fill="url(#local)" stroke="#114477">
<g filter="url(https://example.org/filter.svg#blur)" clip-path="url(cut.svg#cut)">
<path marker-end="url(#point)" mask="url(/overlay.svg#fade)"/>
</g></svg>
<div fill="url(not-a-presentation-attribute.png)"></div>""")
        self.assertEqual(p.fragments,2)
        self.assertEqual([(f.line,f.slot,f.kind,f.value) for f in p.findings],[
            (2,"g[filter]","network","https://example.org/filter.svg#blur"),
            (2,"g[clip-path]","same folder or relative path","cut.svg#cut"),
            (3,"path[mask]","root path","/overlay.svg#fade"),
        ])

    def test_compound_images_and_commented_import(self):
        p=scan("""<style>
/* image-set("comment" 1x) */
@import/* not whitespace */"offline.css";
.a { content: 'image-set("quoted" 1x)'; }
.b { background: image-set("one.png" 1x,url(two.png) 2x); }
.c { background: -WEBKIT-image-set("retina.png" 2x); }
</style>""")
        self.assertEqual([(f.line,f.kind,f.value) for f in p.findings],[
            (3,"same folder or relative path","offline.css"),
            (5,"manual review","image-set() candidates"),
            (5,"same folder or relative path","two.png"),
            (6,"manual review","image-set() candidates"),
        ])

    def test_escape_reports_first_escape_line(self):
        p=scan(r"""<style>
.a { color: r\65 d; }
.b { background: url(backdrop.svg); }
</style>""")
        self.assertEqual([(f.line,f.kind) for f in p.findings],[
            (3,"same folder or relative path"),(2,"manual review"),
        ])

    def test_cli_exit_and_read_only(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"example.html"
            p.write_bytes(b'<img src="not-for-summary.png">')
            script=Path(__file__).with_name("receipt.py")
            cmd=[sys.executable,str(script),str(p),"--summary","--strict"]
            r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,1)
            self.assertIn("1 same folder or relative path",r.stdout)
            self.assertNotIn("not-for-summary.png",r.stdout)
            self.assertEqual(p.read_bytes(),b'<img src="not-for-summary.png">')
            p.write_bytes(b'<h1>No extra files</h1>')
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            p.unlink()
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,2)


if __name__ == "__main__":
    unittest.main()
