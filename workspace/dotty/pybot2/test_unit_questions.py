import unittest

from pybot2 import Bot


class UnitQuestionTests(unittest.TestCase):
    def check(self, prompt, text):
        reply = Bot().answer(prompt)
        self.assertEqual((reply.route, reply.text), ("conversion", text))

    def test_natural_length_question(self):
        self.check("How many centimeters are in 1.5 meters?", "1.5 m = 150 cm")

    def test_optional_there_and_inch_unit(self):
        self.check("How many inches are there in 1 foot?", "1 ft = 12 in")
        self.check("How many in in 1 ft?", "1 ft = 12 in")

    def test_decimal_without_leading_zero_in_both_forms(self):
        self.check("How many minutes in .5 hours?", "0.5 h = 30 min")
        self.check("convert .5 hours to minutes", "0.5 h = 30 min")

    def test_signed_temperature_keeps_offset(self):
        self.check("How many °F is -40 °C?", "-40 °C = -40 °F")
        self.check("How many Fahrenheit in 20 Celsius?", "20 °C = 68 °F")

    def test_mixed_dimensions_still_explain_mismatch(self):
        self.check("How many seconds are in 3 meters?",
                   "Those units measure different things, so they don’t convert directly.")

    def test_unknown_unit_has_no_invented_conversion(self):
        reply = Bot().answer("How many rods are in 1 foot?")
        self.assertEqual(reply.route, "unknown")

    def test_more_than_a_quantity_or_quantity_outside_bounds_does_not_match(self):
        for prompt in ("How many centimeters are in 2 + 3 meters?",
                       "How many centimeters are in 1234567890123 meters?",
                       "How many seconds are in 1 minute on Mars?"):
            with self.subTest(prompt=prompt):
                self.assertNotEqual(Bot().answer(prompt).route, "conversion")

    def test_conversion_in_a_batch_does_not_claim_a_knowledge_topic(self):
        bot = Bot()
        reply = bot.answer("How many centimeters are in 1.5 meters? What is MIDI?")
        self.assertEqual(reply.route, "multi")
        self.assertIn("1. 1.5 m = 150 cm", reply.text)
        self.assertIn("2. MIDI describes", reply.text)
        self.assertEqual(bot.answer("Example of the first one?").route, "clarify")
        self.assertEqual(bot.answer("Example of the second one?").topic, "midi")

    def test_old_syntax_and_identical_units(self):
        self.check("Convert 32 F to C", "32 °F = 0 °C")
        self.check("Convert 2 meters into m", "2 m = 2 m")


if __name__ == "__main__":
    unittest.main()
