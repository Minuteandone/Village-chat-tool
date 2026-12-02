import os
import random
import subprocess
import sys
import unittest

from pybot2 import PyBot2, engine_from

BIOS = (
    "Rare Barrb's neck foliage grows in darkness. Its blossoms feed on darkness through umbrasynthesis.",
    "Rare Boskus presents the key features of her plan from a jam-packed notepad.",
    "Long ago, Phanglers wanted to reach the sun, so they grew hand-like fins and warm-toned scales.",
    "The tiny robot stores music in its elbows and blushes purple when it forgets a melody.",
)


class RoutingTests(unittest.TestCase):
    def setUp(self):
        self.calls = []
        def upstream(text, memory):
            self.calls.append(text)
            memory["count"] = memory.get("count", 0) + 1
            return {"module": "answers", "reply": str(memory["count"])}
        self.bot = PyBot2(upstream)

    def test_monster_bios_do_not_trigger_advice(self):
        for bio in BIOS:
            self.assertEqual(self.bot.answer(bio).route, "passage")
        self.assertFalse(self.calls)

    def test_normal_questions_go_to_original(self):
        for text in (
            "How long does it take to learn to play guitar scales?",
            "When do cherry blossoms bloom in Japan?",
            "What do I do if my key is jammed in the lock?",
            "Rare Boskus has a binder. What materials can I use to make one?",
            "My laptop won't switch on",
        ):
            self.assertEqual(self.bot.answer(text).route, "upstream/answers")

    def test_upstream_keeps_line_breaks(self):
        self.bot.answer("Explain this code: \n  a = 1\n  b = 2")
        self.assertIn("\n  b", self.calls[0])

    def test_bio_recall_is_extractive(self):
        self.bot.answer(BIOS[0])
        ans = self.bot.answer("summarise that")
        self.assertEqual(ans.route, "passage-recall")
        self.assertIn("umbrasynthesis", ans.text)

    def test_session_preferences_and_reset(self):
        self.bot.answer("My favorite monster is Fwog.")
        self.assertIn("Fwog", self.bot.answer("What’s my favourite monster?").text)
        self.bot.answer("Actually, my favourite monster is Cyllabee.")
        self.assertIn("Cyllabee", self.bot.answer("What is my favourite monster?").text)
        self.bot.reset()
        self.assertNotIn("Cyllabee", self.bot.answer("What is my favourite monster?").text)

    def test_comparison_and_followup(self):
        self.assertIn("beats per minute", self.bot.answer("What’s the difference between tempo and rhythm?").text)
        self.assertIn("different tempos", self.bot.answer("Can you give an example?").text)
        self.assertEqual(self.bot.answer("What is an onion?").route, "upstream/answers")
        self.assertEqual(self.bot.answer("Give me an example.").route, "upstream/answers")

    def test_memory_reaches_upstream_between_turns(self):
        self.assertEqual(self.bot.answer("First").text, "1")
        self.assertEqual(self.bot.answer("Second").text, "2")

    def test_explicit_no_answer(self):
        bot = PyBot2(lambda *_: {"reply": "Hello!", "module": None})
        self.assertEqual(bot.answer("Unknown request").route, "uncertain")

    def test_classic_bypasses_all_routing(self):
        bot = PyBot2(self.bot.backend, classic=True)
        self.assertEqual(bot.answer(BIOS[0]).route, "upstream/answers")
        self.assertEqual(self.calls, [BIOS[0]])


@unittest.skipUnless(os.environ.get("PYBOT_UPSTREAM"), "set PYBOT_UPSTREAM to include integration checks")
class OriginalEngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.backend = staticmethod(engine_from(os.environ["PYBOT_UPSTREAM"]))

    def test_preserves_general_answers(self):
        for prompt in ("Why do onions make you cry?", "What is a rainbow?",
                       "When do cherry blossoms bloom in Japan?", "How long does it take to learn an instrument?"):
            with self.subTest(prompt=prompt):
                random.seed(7)
                classic = PyBot2(self.backend, classic=True).answer(prompt)
                random.seed(7)
                improved = PyBot2(self.backend).answer(prompt)
                self.assertTrue(classic.route.startswith("upstream/"))
                self.assertEqual(classic, improved)

    def test_the_same_bios_go_to_different_paths(self):
        for bio in BIOS:
            with self.subTest(bio=bio):
                self.assertTrue(PyBot2(self.backend, classic=True).answer(bio).route.startswith("upstream/"))
                self.assertEqual(PyBot2(self.backend).answer(bio).route, "passage")

    def test_terminal_pipe_and_reset(self):
        result = subprocess.run(
            [sys.executable, "pybot2.py", "--upstream", os.environ["PYBOT_UPSTREAM"], "-v"],
            input="My favourite monster is Fwog.\nWhat's my favourite monster?\n/reset\nWhat's my favourite monster?\n",
            text=True, capture_output=True, check=True, timeout=60,
        )
        out = result.stdout.splitlines()
        self.assertEqual(len(out), 4)
        self.assertIn("Fwog", out[1])
        self.assertNotIn("Fwog", out[3])
        self.assertIn("preference:", result.stderr)


if __name__ == "__main__":
    unittest.main()
