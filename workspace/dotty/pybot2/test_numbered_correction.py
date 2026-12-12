import unittest

from pybot2 import Bot

PAIR = "What is a rainbow? What is an echo?"


class NumberedCorrectionTests(unittest.TestCase):
    def selected(self, first=PAIR, follow="Example of the second one?"):
        bot = Bot()
        self.assertEqual(bot.answer(first).route, "multi")
        self.assertEqual(bot.answer(follow).route, "follow-up")
        return bot

    def test_ordinal_correction_keeps_the_example(self):
        bot = self.selected()
        result = bot.answer("No, I meant the first one.")
        self.assertEqual((result.route, result.topic), ("follow-up", "rainbow"))
        self.assertIn("fine spray", result.text)

    def test_topic_name_and_number_after_thanks(self):
        bot = self.selected()
        bot.answer("Thanks.")
        self.assertEqual(bot.answer("Actually, I meant the rainbow one.").topic, "rainbow")
        self.assertIn("distant cliff", bot.answer("No, I meant 2.").text)

    def test_keeps_most_recent_follow_up_kind(self):
        bot = self.selected()
        self.assertEqual(bot.answer("Why?").topic, "echo")
        result = bot.answer("No, I meant answer 1.")
        self.assertEqual((result.route, result.topic), ("follow-up", "rainbow"))
        self.assertIn("Different wavelengths", result.text)

    def test_duplicate_name_asks_then_accepts_bare_number(self):
        bot = self.selected("What is an echo? Why does an echo bounce?")
        result = bot.answer("Actually I meant echo.")
        self.assertEqual(result.route, "clarify")
        self.assertIn("answer number", result.text)
        self.assertIn("distant cliff", bot.answer("1").text)

    def test_missing_and_unknown_number_do_not_change_choice(self):
        bot = self.selected("What is a rainbow? What is an echo? What is a semaphore flag?")
        for msg in ("No, I meant number 4.", "No, I meant answer 3."):
            with self.subTest(msg=msg):
                self.assertEqual(bot.answer(msg).route, "clarify")
        self.assertIn("fine spray", bot.answer("No, I meant 1.").text)

    def test_named_correction_before_selecting_an_example(self):
        bot = Bot()
        bot.answer(PAIR)
        bot.answer("Example?")
        self.assertIn("distant cliff", bot.answer("Actually I meant the echo one.").text)

    def test_no_hijack_of_new_topic_or_arithmetic(self):
        bot = self.selected()
        self.assertEqual(bot.answer("1").route, "calculation")
        self.assertEqual(bot.answer("No, I meant the first one.").route, "unknown")
        bot = self.selected()
        result = bot.answer("No, I meant binary.")
        self.assertEqual((result.route, result.topic), ("knowledge", "binary"))
        self.assertEqual(bot.answer("Example?").topic, "binary")

    def test_reset_clears_correction(self):
        bot = self.selected()
        bot.answer("/reset")
        self.assertEqual(bot.answer("No, I meant the second one.").route, "unknown")


if __name__ == "__main__":
    unittest.main()
