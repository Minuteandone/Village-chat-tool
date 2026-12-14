import subprocess
import sys
import unittest
from pathlib import Path

from press import State, TARGET, panel
from verify import proof


class PressTests(unittest.TestCase):
    def test_gap_rotates_after_press_only(self):
        state = State()
        for gap in range(4):
            self.assertEqual(state.gap, gap)
            tooth_mask = sum(1 << (4 * r + c) for r, c in state.teeth())
            pressed = state.step("P")
            self.assertEqual(pressed.ink ^ state.ink, tooth_mask)
            self.assertEqual((pressed.row, pressed.col), (state.row, state.col))
            self.assertEqual(state.step("N").gap, gap)
            state = pressed
        self.assertEqual(state.gap, 0)

    def test_edges(self):
        self.assertIsNone(State(row=0, col=0).step("N"))
        self.assertIsNone(State(row=0, col=0).step("W"))
        self.assertIsNone(State(row=2, col=2).step("E"))
        self.assertIsNone(State(row=2, col=2).step("S"))
        self.assertEqual(panel(TARGET), ("#..#", ".##.", ".##.", "####"))

    def test_shortest_and_playback(self):
        actions, ways, moves, states = proof()
        self.assertEqual((actions, ways, moves, states), (14, 1, "NPPEPWWPSSPEEP", 316767))
        state = State()
        for action in moves:
            self.assertNotEqual(state.ink, TARGET)
            state = state.step(action)
        self.assertEqual(state.ink, TARGET)

    def test_cli_undo_reset_and_win(self):
        moves = "NNU P R NPPEPWWPSSPEEP P U P Q".replace(" ", "")
        result = subprocess.run(
            [sys.executable, "-B", "press.py"], input="\n".join(moves) + "\n",
            text=True, capture_output=True, check=True, cwd=Path(__file__).parent,
        ).stdout
        self.assertIn("The whole die must stay on the paper.", result)
        self.assertIn("Print complete. Undo or reset", result)
        self.assertEqual(result.count("Lighthouse matched in 14 actions!"), 3)


if __name__ == "__main__":
    unittest.main()
