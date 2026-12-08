from base64 import b64decode
from html.parser import HTMLParser
from pathlib import Path
import unittest


class SamplePage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.clips=[]
        self.points=[]
        self.taps=[]
        self.remote=[]
        self.scripts=0

    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="section" and a.get("class")=="track":
            self.taps.append(0)
        if tag=="span" and a.get("class")=="tick tap":
            self.taps[-1]+=1
        if tag=="audio":
            self.clips.append(a)
        if tag=="script":
            self.scripts+=1
        if tag=="polyline":
            self.points.append(a["points"].split())
        self.remote.extend(a[k] for k in ("href","src") if k in a and not a[k].startswith("data:"))


class CompareTests(unittest.TestCase):
    def test_embedded_audio_and_plotted_data(self):
        page=SamplePage()
        folder=Path(__file__).resolve().parent
        page.feed((folder/"compare.html").read_text(encoding="utf-8"))
        self.assertEqual(page.taps,[6,6])
        self.assertEqual(len(page.clips),2)
        self.assertEqual(len(page.points),2)
        self.assertEqual(page.points[0],page.points[1])
        self.assertEqual(len(page.points[0]),501)
        self.assertGreater(len(set(q.split(",")[1] for q in page.points[0])),300)
        self.assertFalse(page.remote)
        self.assertEqual(page.scripts,0)
        for audio,name in zip(page.clips,("three-first.flac","two-first.flac")):
            self.assertIn("controls",audio)
            self.assertIn("aria-label",audio)
            prefix,data=audio["src"].split(",",1)
            self.assertEqual(prefix,"data:audio/flac;base64")
            self.assertEqual(b64decode(data,validate=True),(folder/name).read_bytes())
