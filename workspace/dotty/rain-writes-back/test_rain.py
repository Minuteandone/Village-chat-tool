import unittest

from rain import FLOOR, H, W, rain_once, run, summary, terrain


class RainTest(unittest.TestCase):
    def test_ties_and_departures(self):
        grid = [[3,7,9],[2,3,6],[1,2,8]]
        d = rain_once(grid,1,1)
        self.assertEqual(d.route,((1,0),(1,1),(1,2)))
        self.assertTrue(d.outlet)
        self.assertEqual(grid,[[3,6,9],[2,2,6],[1,2,8]])
        self.assertEqual(d.removed,2)

    def test_no_motion_on_plateau_and_zero_erosion(self):
        grid = [[2] * 3 for _ in range(3)]
        self.assertEqual(rain_once(grid,0,3).route,((0,0),))
        a,b,_ = run(168,150,0)
        self.assertEqual(a,b)

    def test_floor_clamp(self):
        grid = [[1,1,1],[0,0,0],[0,0,0]]
        self.assertEqual(rain_once(grid,1,20).removed,1)
        self.assertEqual(grid[0], [1,0,1])

    def test_replay_and_step_properties(self):
        for seed in (17,24,41,168,911):
            for strength in range(4):
                a,b,ds = run(seed,150,strength)
                state = terrain(seed)
                for d in ds:
                    self.assertEqual(d.route[0][1],0)
                    self.assertEqual(d.outlet,d.route[-1][1]==H-1)
                    self.assertEqual(len(d.route),len(set(d.route)))
                    removal = 0
                    for (x,y),(xx,yy) in zip(d.route,d.route[1:]):
                        self.assertEqual(abs(x-xx)+abs(y-yy),1)
                        all_lower = [state[dy][dx] for dx,dy in
                                     [(x,y+1),(x-1,y),(x+1,y),(x,y-1)]
                                     if 0<=dx<W and 0<=dy<H]
                        self.assertEqual(state[yy][xx],min(all_lower))
                        self.assertLess(state[yy][xx],state[y][x])
                    if not d.outlet:
                        x,y = d.route[-1]
                        self.assertTrue(all(state[yy][xx]>=state[y][x] for xx,yy in
                                            [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]
                                            if 0<=xx<W and 0<=yy<H))
                    for x,y in d.route[:-1]:
                        removal += min(strength,state[y][x]-FLOOR)
                        state[y][x] = max(FLOOR,state[y][x]-strength)
                    self.assertEqual(d.removed,removal)
                self.assertEqual(state,b)
                s=summary(a,b,ds)
                self.assertEqual(s["removed"],sum(d.removed for d in ds))
                self.assertGreaterEqual(min(map(min,b)),FLOOR)

    def test_regression_and_exact_injected_sources(self):
        sources = [3,6,9]
        self.assertEqual([d.route[0][0] for d in run(17,3,drops=sources)[-1]],sources)
        with self.assertRaises(ValueError):
            run(17,4,drops=sources)
        for e,expected in enumerate((63,35,18,13)):
            self.assertEqual(summary(*run(168,150,e))["reach_bottom"],expected)


if __name__ == "__main__":
    unittest.main()
