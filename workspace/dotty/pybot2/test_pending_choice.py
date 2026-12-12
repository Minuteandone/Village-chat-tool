import unittest

from pybot2 import Bot

PAIR = "What is a rainbow? What is an echo?"


class PendingChoiceTests(unittest.TestCase):
    def pick(self, selection, question="Example?", first=PAIR):
        bot = Bot()
        self.assertEqual(bot.answer(first).route, "multi")
        prompt = bot.answer(question)
        self.assertEqual(prompt.route, "clarify")
        self.assertIn("Which topic", prompt.text)
        return bot.answer(selection)

    def test_replies_by_number_ordinal_or_exact_name(self):
        for selection in ("2", "answer 2", "the second one", "echo", "the echo one"):
            with self.subTest(selection=selection):
                result = self.pick(selection)
                self.assertEqual((result.route, result.topic), ("follow-up","echo"))
                self.assertIn("distant cliff", result.text)

    def test_resumes_the_requested_facet(self):
        result = self.pick("first", "Why?")
        self.assertEqual((result.route, result.topic), ("follow-up","rainbow"))
        self.assertIn("Different wavelengths", result.text)
        result = self.pick("echo", "Say that more simply")
        self.assertEqual((result.route, result.topic), ("follow-up","echo"))
        self.assertIn("sound that bounces back", result.text)

    def test_prompts_with_choices_and_retains_after_thanks(self):
        bot = Bot()
        bot.answer(PAIR)
        prompt = bot.answer("Example?")
        self.assertIn("1.", prompt.text)
        self.assertIn("2.", prompt.text)
        self.assertIn("rainbow", prompt.text.lower())
        self.assertIn("echo", prompt.text.lower())
        bot.answer("Thanks.")
        self.assertIn("fine spray", bot.answer("1").text)
        self.assertIn("distant cliff", bot.answer("Example of answer 2?").text)

    def test_out_of_range_does_not_choose_an_adjacent_slot(self):
        bot = Bot()
        bot.answer(PAIR)
        bot.answer("Example?")
        for missing in ("0","3","number 99"):
            self.assertEqual(bot.answer(missing).route,"clarify")
        self.assertIn("distant cliff",bot.answer("answer 2").text)
        self.assertEqual(bot.answer("2").route,"calculation")

    def test_unanswered_slot_never_inherits_another_topic(self):
        bot=Bot()
        bot.answer("What is an echo? What is a semaphore flag?")
        bot.answer("Example?")
        self.assertEqual(bot.answer("2").route,"clarify")
        self.assertIn("distant cliff",bot.answer("1").text)

    def test_duplicate_name_requests_a_specific_number(self):
        bot=Bot()
        bot.answer("What is an echo? Why does an echo bounce?")
        bot.answer("Example?")
        self.assertIn("answer number",bot.answer("echo").text)
        self.assertIn("distant cliff",bot.answer("2").text)

    def test_nonmatching_reply_continues_as_a_new_turn(self):
        bot=Bot()
        bot.answer(PAIR)
        bot.answer("Example?")
        result=bot.answer("MIDI")
        self.assertEqual((result.route,result.topic),("knowledge","midi"))
        self.assertEqual(bot.answer("2").route,"calculation")

    def test_arithmetic_without_choice_is_unchanged(self):
        for mid in ((), ("What is MIDI?",), ("/reset",), ("2 + 2",)):
            with self.subTest(mid=mid):
                bot=Bot()
                bot.answer(PAIR)
                if mid:
                    bot.answer("Example?")
                for line in mid:
                    bot.answer(line)
                result=bot.answer("2")
                self.assertEqual((result.route,result.text),("calculation","2"))


if __name__ == "__main__":
    unittest.main()
