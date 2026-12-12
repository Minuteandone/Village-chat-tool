import unittest

from pybot2 import Bot, separate_questions


TRIO = "What is a rainbow? What is an echo? What is MIDI?"
FOUR = TRIO + " And what is binary?"


class QuestionBatchTests(unittest.TestCase):
    def test_three_questions_keep_order_and_exact_referent(self):
        bot = Bot()
        response = bot.answer(TRIO)
        self.assertEqual(response.route, "multi")
        for mark in ("1. ", "2. ", "3. "):
            self.assertIn(mark, response.text)
        self.assertEqual(bot.answer("Simplify the third one?").topic, "midi")
        self.assertEqual(bot.answer("Example of answer 2?").topic, "echo")

    def test_four_questions_accept_header_and_ordinal(self):
        bot = Bot()
        response = bot.answer("I have four separate questions: " + FOUR)
        self.assertEqual(response.route, "multi")
        self.assertIn("4. ", response.text)
        self.assertEqual(bot.answer("Example of the fourth one?").topic, "binary")

    def test_unanswered_middle_slot_keeps_its_number(self):
        bot = Bot()
        response = bot.answer("What is a rainbow? What is a semaphore flag? What is an echo?")
        self.assertEqual(response.route, "multi")
        prompt = bot.answer("Example?")
        self.assertNotIn("2. ", prompt.text)
        self.assertIn("3. ", prompt.text)
        self.assertEqual(bot.answer("2").route, "clarify")
        result = bot.answer("3")
        self.assertEqual((result.route, result.topic), ("follow-up", "echo"))
        self.assertIn("distant cliff", result.text)

    def test_comma_does_not_create_a_larger_batch(self):
        bot = Bot()
        self.assertNotEqual(
            bot.answer("What is an echo, why does it happen, how far can it travel?").route,
            "multi",
        )

    def test_question_mark_in_quoted_text_is_not_a_boundary(self):
        for opening, closing in (('"', '"'), ('“', '”'), ('‘', '’'), ("'", "'")):
            with self.subTest(opening=opening):
                first = f"What is meant by the phrase {opening}Why now? Who knows{closing}?"
                self.assertEqual(separate_questions(first), ())
                self.assertEqual(separate_questions(first + " " + TRIO),
                                 (first, "What is a rainbow?", "What is an echo?", "What is MIDI?"))

    def test_legacy_comma_pair_is_still_split(self):
        bot = Bot()
        self.assertEqual(bot.answer("What is a rainbow, and what is an echo?").route, "multi")

    def test_batch_inside_passage_command_is_not_split(self):
        bot = Bot()
        self.assertEqual(bot.answer("Bio: " + TRIO).route, "passage")
        self.assertEqual(bot.answer("Summarise that.").route, "summary")

    def test_five_questions_ask_for_a_smaller_batch(self):
        bot = Bot()
        response = bot.answer(FOUR + " What is a pixel?")
        self.assertEqual(response.route, "clarify")
        self.assertIn("four", response.text)


if __name__ == "__main__":
    unittest.main()
