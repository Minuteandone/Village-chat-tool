import unittest

from pybot2 import Bot


class RepairTests(unittest.TestCase):
    def setUp(self):
        self.bot = Bot()

    def test_supported_swaps(self):
        for prompt, topic, correction in [
            ("Why do oninos make your eyes water?", "onion", "oninos” as “onions"),
            ("Explain kettel limescale.", "limescale", "kettel” as “kettle"),
            ("Compare weahter and climate.", "weather-climate", "weahter” as “weather"),
        ]:
            with self.subTest(prompt=prompt):
                reply = self.bot.answer(prompt)
                self.assertEqual((reply.route, reply.topic), ("knowledge", topic))
                self.assertIn(correction, reply.text)

    def test_corrected_topic_can_be_shortened(self):
        self.bot.answer("Explain kettel limescale.")
        reply = self.bot.answer("Shorter?")
        self.assertEqual((reply.route, reply.topic), ("follow-up", "limescale"))

    def test_unsupported_and_short_words_are_left_alone(self):
        for prompt in [
            "What is an onino?",  # No second known cue.
            "What is a rianbow?",  # Only one group, no independent anchor.
            "How do I cook rcie?",  # Short topic; too easy to confuse.
            "Why do onyons cause tears?",  # Substitution rather than transposition.
            "Why do oninos irritate yaer eyes?",  # No other known cue.
            "What is the exact height of kettel limescale?",
        ]:
            with self.subTest(prompt=prompt):
                self.assertEqual(self.bot.answer(prompt).route, "unknown")

    def test_exact_match_takes_priority(self):
        answer = self.bot.answer("Why do onions, not oninos, make your eyes water?")
        self.assertEqual(answer.topic, "onion")
        self.assertNotIn("I read", answer.text)

    def test_unrelated_known_single_alias_is_not_repaired(self):
        self.assertEqual(self.bot.answer("What is kettel without a lid?").route, "unknown")

    def test_ambiguous_edit_declined(self):
        library = [
            {"id":"a", "label":"A", "groups":[["acbde"], ["climate"]], "answer":"A."},
            {"id":"b", "label":"B", "groups":[["abdce"], ["climate"]], "answer":"B."},
        ]
        self.assertEqual(Bot(library).answer("Can you explain abcde in climate?").route, "unknown")

    def test_pasted_story_spelling_unchanged(self):
        self.assertEqual(self.bot.answer("Bio: Oninos bent in the wind.").route, "passage")
        self.assertIn("Oninos", self.bot.answer("Summarise that.").text)


if __name__ == "__main__":
    unittest.main()
