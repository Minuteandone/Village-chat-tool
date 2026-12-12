from fractions import Fraction
import unittest

from pybot2 import Bot, arithmetic


class DecimalPrecisionTests(unittest.TestCase):
    def test_subtraction_keeps_digits_below_float_precision(self):
        self.assertEqual(arithmetic("0.10000000000000001 - 0.1"), Fraction(1, 10**17))

    def test_small_decimal_difference_does_not_become_zero_division(self):
        self.assertEqual(arithmetic("1 / (.30000000000000001 - .3)"), 10**17)

    def test_decimal_near_large_integer_does_not_round_to_it(self):
        self.assertEqual(arithmetic("10000000000000000.1 - 10000000000000000"), Fraction(1, 10))

    def test_offsets_use_the_caret_rewritten_expression(self):
        self.assertEqual(arithmetic(" 2^2 + .10000000000000001 - .1 "), 4 + Fraction(1, 10**17))

    def test_division_and_unary_with_leading_or_trailing_decimal_point(self):
        self.assertEqual(arithmetic("-2. / +.5"), -4)
        self.assertEqual(arithmetic("3 ^ -2"), Fraction(1, 9))

    def test_existing_complexity_and_size_limits(self):
        for source, error in (("2^21", ValueError), ("+".join("1"*25), ValueError),
                              ("(10000000000000000^20)^2", OverflowError)):
            with self.subTest(source=source):
                with self.assertRaises(error):
                    arithmetic(source)

    def test_user_facing_calculation(self):
        reply = Bot().answer("What is 0.10000000000000001 - 0.1?")
        self.assertEqual((reply.route, reply.text), ("calculation", "1e-17"))

    def test_real_zero_division_is_still_explained(self):
        reply = Bot().answer("Calculate 1 / (.5 - 0.50)")
        self.assertEqual((reply.route, reply.text), ("calculation", "You can’t divide by zero."))


if __name__ == "__main__":
    unittest.main()
