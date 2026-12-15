import json
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import unittest
from stack import assemble,build
from studio import Canvas


def tags(name,w,h,**kwargs):
    return dict(name=name,sheet=name,rect=[0,0,w,h],rotation="none",
                source=[w,h],trim=[0,0],pivot=[0,0]) | kwargs


def color(n):
    return bytes((n,100,n*2%256,255))


class Registered(unittest.TestCase):
    def test_anchors_and_transparency(self):
        a=tags("Original",2,1,source=[4,4],trim=[0,1],pivot=[1,1])
        b=tags("Other",2,2,source=[5,3],trim=[2,0],pivot=[3,0])
        def sheet(name):
            return (2,1,color(1)+color(2)) if name=="Original" else (2,2,color(3)*4)
        canvas,r=assemble([a,b],sheet)
        self.assertEqual(r["size"],[6,4])
        self.assertEqual(r["pivot"],[3,1])
        self.assertEqual([x["restored_rect"] for x in r["layers"]],[[2,1,2,1],[2,1,2,2]])
        self.assertEqual(canvas.layers[0]["pixels"][32:40],color(1)+color(2))
        self.assertEqual(canvas.layers[1]["pixels"][32:40],color(3)*2)
        self.assertEqual([x["visible"] for x in canvas.layers],[True,False])

    def test_rotation_random_rectangles(self):
        rng=Random(94501)
        for _ in range(240):
            w,h=rng.randrange(1,11),rng.randrange(1,11)
            rows=[[color(rng.randrange(256)) for x in range(w)] for y in range(h)]
            clockwise=list(zip(*reversed(rows)))
            # Add a distinguishable one-pixel border around the stored rectangle.
            pitch=h+2
            atlas=color(131)*pitch+b"".join(color(131)+b"".join(row)+color(131) for row in clockwise)+color(131)*pitch
            spec=tags("Sprite",h,w,rect=[1,1,h,w],rotation="cw",source=[w,h])
            canvas,_=assemble([spec],lambda _: (pitch,w+2,atlas))
            self.assertEqual(bytes(canvas.pixels),b"".join(b"".join(r) for r in rows))

    def test_outside_canvas_and_duplicate(self):
        spec=tags("Sprite",2,1)
        s=lambda _: (2,1,color(10)*2)
        for z in (spec|{"rect":[1,0,2,1]},spec|{"trim":[1,0]},spec|{"pivot":[-1,0]},
                  spec|{"rect":[0,0,True,1]},spec|{"rotation":"ccw"},spec|{"source":[10000000,4]}):
            with self.subTest(z=z),self.assertRaises(ValueError):
                assemble([z],s)
        with self.assertRaisesRegex(ValueError,"distinct"):
            assemble([spec,spec],s)

    def test_project_round_trip_and_refusal(self):
        with TemporaryDirectory() as temp:
            root=Path(temp)
            c=Canvas(2,1,"#00aa71")
            c.export(root/"sprite.png")
            manifest=root/"layout.json"
            a=tags("Original",2,1,sheet="sprite.png")
            b=tags("Variation",2,1,sheet="sprite.png")
            manifest.write_text(json.dumps(dict(layers=[a,b])))
            out=root/"out"
            build(manifest,out)
            doc=Canvas.load(out/"stack.gpaint")
            self.assertEqual(doc.render(),c.render())
            self.assertEqual(len(doc.layers),2)
            self.assertEqual([l["visible"] for l in doc.layers],[True,False])
            with self.assertRaises(FileExistsError):
                build(manifest,out)
            manifest.write_text(json.dumps(dict(layers=[a|{"sheet":"../outside.png"}])))
            refused=root/"refused"
            with self.assertRaisesRegex(ValueError,"within"):
                build(manifest,refused)
            self.assertFalse(refused.exists())

if __name__=="__main__":
    unittest.main()
