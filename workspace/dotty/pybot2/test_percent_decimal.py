import unittest

from pybot2 import Bot


class PercentDecimalTests(unittest.TestCase):
    def calculation(self, prompt, expected):
        reply = Bot().answer(prompt)
        self.assertEqual((reply.route, reply.text), ("calculation", expected))

    def test_asked_as_a_decimal(self):
        self.calculation("What is 25% as a decimal?", "0.25")

    def test_convert_spells_out_percent(self):
        self.calculation("Convert 12.5 percent to a decimal.", "0.125")

    def test_bare_percent(self):
        self.calculation("50%", "0.5")

    def test_signed_leading_dot(self):
        self.calculation("What is -.5%?", "-0.005")

    def test_hundred_and_zero(self):
        self.calculation("100 per cent as decimal", "1")
        self.calculation("0 percent", "0")

    def test_modulo_stays_an_operator_between_operands(self):
        self.calculation("17 % 5", "2")
        self.calculation("What is (21 % 4) + 1?", "2")

    def test_percent_of_still_works(self):
        self.calculation("What is 15% of 120?", "18")
        self.calculation("Calculate .5 percent of 40", "0.2")

    def test_does_not_extract_percent_from_other_requests(self):
        for prompt in ("Convert 25% to a fraction.", "25% of the village",
                       "Why did the cat score 25%?", "50% + 1 meter"):
            with self.subTest(prompt=prompt):
                self.assertNotEqual(Bot().answer(prompt).route, "calculation")


if __name__ == "__main__":
    unittest.main()
