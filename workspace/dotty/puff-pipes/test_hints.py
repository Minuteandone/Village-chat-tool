import subprocess
import sys
import unittest
import puff


class HintTests(unittest.TestCase):
    def test_forced_moves_never_conflict_with_the_solution(self):
        for seed in map(str, range(100)):
            with self.subTest(seed=seed):
                start, answer = puff.generate(seed)
                board = list(start)
                for i in range(16):
                    suggestion = puff.next_hint(board)
                    if not suggestion: break
                    at, n, cause = suggestion
                    self.assertIn(cause, {"wall", "neighbors"})
                    self.assertIn(n, {1, 2, 3})
                    self.assertNotEqual(board[at], answer[at])
                    for _ in range(n): board[at] = puff.rotate(board[at])
                    self.assertEqual(board[at], answer[at])
                self.assertIsNone(puff.next_hint(answer))

    def test_no_legal_orientation(self):
        self.assertIsNone(puff.next_hint((1, 15, *([1] * 14))))

    def test_cli_hint_is_one_move_and_nonmutating(self):
        args = [sys.executable, "puff.py", "bellows"]
        plain = subprocess.check_output(args, text=True)
        guided = subprocess.check_output(args + ["--hint"], text=True)
        self.assertTrue(guided.startswith(plain))
        self.assertRegex(guided.splitlines()[-1], r"^Hint: [A-D][1-4], [123] clockwise turns?\.")
        self.assertEqual(len(plain.splitlines()) + 1, len(guided.splitlines()))
