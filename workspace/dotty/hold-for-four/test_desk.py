import itertools
import unittest

from desk import SCORE, State, answer_for, move, status


class DeskTest(unittest.TestCase):
    def test_every_cue_order_under_both_rules(self):
        for bits in itertools.product("BK", repeat=3):
            cue = "".join(bits)
            for rule in ("repeat", "single"):
                if len(set(cue)) == 1:
                    with self.assertRaises(ValueError):
                        answer_for(cue, rule)
                else:
                    self.assertEqual(answer_for(cue, rule),
                                     sorted(cue)[1] if rule == "repeat" else min(set(cue), key=cue.count))

    def test_early_taps_and_status_never_skip_a_beat(self):
        for phrase in range(len(SCORE)):
            for beat in (1, 2, 3):
                state = State(phrase, beat)
                self.assertIn(f"Beat {beat}/4", status(state))
                self.assertEqual(move(state, "next")[0].beat, beat+1)
                for command in ("bell", "knock", "status", "wat"):
                    self.assertEqual(move(state, command)[0], state)

    def test_fourth_beat_holds_and_accepts_one_choice(self):
        for i, phrase in enumerate(SCORE):
            state = State(i, 4)
            self.assertEqual(move(state, "next")[0], state)
            self.assertIn("Beat 4 is holding", status(state))
            for name in ("bell", "knock"):
                judged, _ = move(state, name)
                self.assertEqual(judged.correct, judged.chosen == answer_for(*phrase))
                self.assertEqual(move(judged, "bell")[0], judged)
                self.assertEqual(move(judged, "knock")[0], judged)
                self.assertEqual(move(judged, "next")[0], State(i+1, correct=judged.correct))

    def test_every_run_reaches_end_at_its_score(self):
        for decisions in itertools.product(("bell", "knock"), repeat=len(SCORE)):
            s = State()
            outcomes = []
            for cmd in decisions:
                for _ in range(3):
                    s, _ = move(s, "next")
                s, _ = move(s, cmd)
                outcomes.append("Matched." in status(s))
                s, _ = move(s, "next")
            self.assertIn(f"{sum(outcomes)}/6", status(s))
            self.assertEqual(move(s, "next")[0], s)
            self.assertEqual(move(s, "reset")[0], State())

    def test_only_heard_beats_appear_in_the_report(self):
        self.assertIn("Heard: Bell.", status(State()))
        self.assertIn("Heard: Bell, Bell.", status(State(0, 2)))
        self.assertIn("Heard: Bell, Bell, Knock.", status(State(0, 3)))


if __name__ == "__main__":
    unittest.main()
