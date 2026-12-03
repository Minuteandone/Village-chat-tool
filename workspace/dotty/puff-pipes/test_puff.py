import subprocess
import sys
import unittest

import puff


class PuffPipeTests(unittest.TestCase):
    def test_clockwise_and_symmetry(self):
        self.assertEqual([puff.rotate(m) for m in (1,2,4,8)], [2,4,8,1])
        self.assertEqual(puff.orientations(5), [5,10])
        self.assertEqual(puff.orientations(15), [15])

    def test_ambiguous_template_is_rejected_by_the_unique_check(self):
        board = (4,6,10,12,3,11,8,5,2,14,14,13,2,9,1,1)
        solutions = puff.solutions(board)
        self.assertEqual(len(solutions), 2)
        for s in solutions:
            self.assertTrue(puff.connected(s))
            self.assertEqual(puff.leaks(s), 0)

    def test_no_leaks_alone_do_not_win(self):
        paired = (2,8,2,8)*4
        self.assertEqual(puff.leaks(paired), 0)
        self.assertFalse(puff.connected(paired))
        self.assertEqual(puff.solutions(paired), [])

    def test_100_seed_corpus(self):
        puzzles = set()
        for i in range(100):
            with self.subTest(i=i):
                puzzle, answer = puff.generate(str(i))
                self.assertEqual(puff.solutions(puzzle), [answer])
                self.assertEqual(puff.generate(str(i)), (puzzle, answer))
                self.assertGreaterEqual(sum(x != y for x,y in zip(puzzle,answer)), 9)
                self.assertGreater(puff.leaks(puzzle), 0)
                self.assertEqual(puff.leaks(answer), 0)
                self.assertTrue(puff.connected(answer))
                puzzles.add(puzzle)
        self.assertEqual(len(puzzles), 100)

    def test_cli_can_win_with_rotations(self):
        puzzle, answer = puff.generate("bellows")
        cmds=[]
        for i,(x,y) in enumerate(zip(puzzle,answer)):
            while x != y:
                cmds.append("ABCD"[i%4]+str(i//4+1))
                x = puff.rotate(x)
        r=subprocess.run([sys.executable, "puff.py", "bellows", *cmds],
                         check=True, capture_output=True, text=True)
        self.assertIn("Loose ends: 0", r.stdout)
        self.assertIn("Puffling played the last chord!", r.stdout)

    def test_bad_coordinate(self):
        with self.assertRaises(ValueError):
            puff.coordinate("A0")
        self.assertEqual(puff.coordinate("d4"), 15)


if __name__ == "__main__":
    unittest.main()
