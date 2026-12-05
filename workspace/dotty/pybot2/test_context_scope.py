import unittest

from pybot2 import Bot


class ScopeTests(unittest.TestCase):
    def setUp(self):
        self.bot = Bot()

    def test_quoted_expression_not_incidental_recipe(self):
        for prompt in (
            "Why does the phrase 'cook the books' have nothing to do with rice?",
            "What does the expression “boil the ocean” mean in a recipe for rice?",
            "Explain the idiom ‘break the ice’ rather than the chemistry of freezing and boiling.",
        ):
            with self.subTest(prompt=prompt):
                self.assertEqual(self.bot.answer(prompt).route, "unknown")

    def test_known_phrase_can_still_be_defined(self):
        for form in ("'base two'", "“base two”", "‘base two’"):
            reply = self.bot.answer("What does the phrase " + form + " mean?")
            self.assertEqual((reply.route, reply.topic), ("knowledge", "binary"))

    def test_emphasis_does_not_mask_literal_question(self):
        for prompt in (
            "How do I cook rice?",
            "How do I 'cook' rice in a pot?",
            "If the phrase is 'cook the books', how do I actually cook rice?",
        ):
            self.assertEqual(self.bot.answer(prompt).topic, "rice")

    def test_new_short_passage_can_be_summarized(self):
        self.assertEqual(self.bot.answer("We opened the tin. An orchestra of beetles spilled out.").route, "passage")
        self.assertIn("beetles", self.bot.answer("Summarise that.").text)
        self.assertEqual(self.bot.answer("They took a lantern outside. The moths circled it.").route, "passage")

    def test_short_statement_or_problem_does_not_become_a_passage(self):
        for prompt in (
            "We opened the tin.",
            "I opened the tin. It was already cracked.",
            "I opened the tin. That is my tin.",
        ):
            self.assertEqual(self.bot.answer(prompt).route, "clarify")

    def test_direct_question_after_past_tense(self):
        reply = self.bot.answer("I opened the tin. Why did its echo bounce back?")
        self.assertEqual((reply.route, reply.topic), ("knowledge", "echo"))


if __name__ == "__main__":
    unittest.main()
