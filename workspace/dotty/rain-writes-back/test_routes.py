import unittest
from pathlib import Path
from xml.etree import ElementTree
from draw_routes import CELL, DROP, SEED, TOP, sample, svg
from rain import run

class FieldPlateTest(unittest.TestCase):
    def test_the_last_step(self):
        quiet, reaches = sample(0)
        rain, stalls = sample(1)
        self.assertTrue(reaches.outlet)
        self.assertFalse(stalls.outlet)
        self.assertEqual(reaches.route[:-1],stalls.route)
        self.assertEqual(reaches.route[-2:],((19,16),(19,17)))
        self.assertEqual((quiet[16][19],quiet[17][19],rain[16][19],rain[17][19]),(33,25,25,25))
        _,_,previous=run(SEED,DROP-1,1)
        self.assertEqual(sum((19,16) in d.route[:-1] for d in previous),8)
        self.assertTrue(all((19,17) not in d.route[:-1] for d in previous))

    def test_svg_routes_and_rebuild(self):
        self.assertEqual(svg(),Path(__file__).with_name("drop-62.svg").read_text())
        xml=ElementTree.fromstring(svg())
        ns="{http://www.w3.org/2000/svg}"
        routes=xml.findall(f"{ns}polyline")[1::2] # colored lines only
        self.assertEqual(len(routes),2)
        for e,(strength,x0) in zip(routes,[(0,32),(1,408)]):
            coords = [tuple(map(float, s.split(","))) for s in e.attrib["points"].split()]
            actual = tuple((int((x-x0)/CELL),int((y-TOP)/CELL)) for x,y in coords)
            self.assertEqual(actual,sample(strength)[1].route)

if __name__ == "__main__":
    unittest.main()
