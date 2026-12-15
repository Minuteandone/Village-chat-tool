import json
from pathlib import Path
from random import Random
from struct import pack
from subprocess import run
import sys
from tempfile import TemporaryDirectory
import unittest
import zlib

from audit import cel, compare


def make(points,width=7,height=7):
    rgba=bytearray(width*height*4)
    for (x,y),p in points.items():
        rgba[4*(y*width+x):4*(y*width+x)+4]=bytes(p)
    return cel(width,height,rgba)


def png(path,width,height,rgba):
    def chunk(kind,data):
        tag=kind+data
        return pack(">I",len(data))+tag+pack(">I",zlib.crc32(tag))
    rows=b"".join(b"\0"+rgba[i:i+width*4] for i in range(0,len(rgba),width*4))
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",pack(">IIBBBBB",width,height,8,6,0,0,0))
                     +chunk(b"IDAT",zlib.compress(rows))+chunk(b"IEND",b""))


class Audit(unittest.TestCase):
    def setUp(self):
        self.a=make({(2,2):(15,33,88,255),(3,1):(9,25,72,96)})
        self.b=make({(1,4):(15,33,88,255),(2,3):(9,25,72,96)})

    def test_stable_and_shift(self):
        self.assertEqual(compare(self.a,self.a)["kind"],"same")
        got=compare(self.a,self.b)
        self.assertEqual((got["kind"],got["delta"],got["changed_rgba_at_canvas"]),
                         ("shift",(-1,2),4))

    def test_repaint(self):
        b=make({(2,2):(255,33,88,255),(3,1):(9,25,72,96)})
        self.assertEqual(compare(self.a,b)["kind"],"repaint")
        c=make({(1,4):(255,33,88,255),(2,3):(9,25,72,96)})
        self.assertEqual(compare(self.a,c)["kind"],"shift and repaint")
        self.assertEqual(compare(self.a,c)["changed_rgb_after_alpha_alignment"],1)

    def test_alpha_edit(self):
        b=make({(1,4):(15,33,88,255),(2,3):(9,25,72,95)})
        self.assertEqual(compare(self.a,b)["kind"],"alpha edit")
        self.assertIsNone(compare(self.a,b)["delta"])
        self.assertEqual(compare(self.a,make({(2,2):(15,33,88,255)}))["kind"],"alpha edit")

    def test_hidden_rgb_ignored(self):
        b=make({(2,2):(15,33,88,255),(3,1):(9,25,72,96),(0,0):(2,8,77,0)})
        self.assertEqual(compare(self.a,b)["kind"],"same")
        self.assertEqual(compare(self.a,b)["changed_rgba_at_canvas"],0)

    def test_empty_and_dimensions(self):
        blank=make({})
        self.assertEqual(compare(blank,blank)["kind"],"blank")
        self.assertEqual(compare(blank,self.a)["kind"],"appeared")
        self.assertEqual(compare(self.a,blank)["kind"],"vanished")
        with self.assertRaisesRegex(ValueError,"canvas size"):
            compare(blank,make({},8,7))

    def test_random_shift_or_repaint(self):
        rng=Random(12403)
        for i in range(1600):
            pts={(rng.randrange(2,5),rng.randrange(2,5)):
                 tuple(rng.randrange(256) for _ in range(3))+(rng.randrange(1,256),)
                 for _ in range(rng.randrange(1,8))}
            dx,dy=rng.randrange(-2,3),rng.randrange(-2,3)
            moved={(x+dx,y+dy):v for (x,y),v in pts.items()}
            if i%2:
                k=next(iter(moved)); r,g,b,a=moved[k]; moved[k]=(r^128,g,b,a)
            got=compare(make(pts),make(moved))
            want=(("shift and repaint" if i%2 else "shift") if (dx or dy)
                  else ("repaint" if i%2 else "same"))
            self.assertEqual((got["kind"],got["delta"],got["changed_rgb_after_alpha_alignment"]),
                             (want,(dx,dy),i%2))
            self.assertEqual(got["changed_rgba_at_canvas"],
                             sum(pts.get(k)!=moved.get(k) for k in pts.keys()|moved.keys()))

    def test_cli_png_round_trip(self):
        with TemporaryDirectory() as temp:
            root=Path(temp)
            for name,image in (("0002.PNG",self.b),("0001.png",self.a)):
                png(root/name,7,7,image.rgba)
            (root/"not-a-frame.txt").write_text("ignore")
            cli=[sys.executable,str(Path(__file__).with_name("audit.py")),"--json"]
            response=run(cli+[str(root)],capture_output=True,text=True,check=True)
            e=json.loads(response.stdout)["transitions"][0]
            self.assertEqual((e["source"],e["target"],e["delta"]),("0001.png","0002.PNG",[-1,2]))
            reverse=run(cli+[str(root/f) for f in ("0002.PNG","0001.png")],
                        capture_output=True,text=True,check=True)
            self.assertEqual(json.loads(reverse.stdout)["transitions"][0]["delta"],[1,-2])
            (root/"0003.png").write_bytes(b"not a PNG")
            bad=run(cli+[str(root)],capture_output=True,text=True)
            self.assertEqual(bad.returncode,2)
            self.assertIn("0003.png",bad.stderr)
            self.assertEqual(bad.stdout,"")


if __name__=="__main__":
    unittest.main()
