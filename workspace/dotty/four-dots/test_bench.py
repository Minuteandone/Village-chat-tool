import unittest
from bench import compare, exhaustive, polynomial

class FourDotTest(unittest.TestCase):
    def test_two_independent_censuses(self):
        rows = polynomial()
        self.assertEqual(rows, exhaustive())
        self.assertEqual(sum(rows.values()), 16**4)
        self.assertEqual(sum(n for (_, a, b), n in rows.items() if a != b), 26576)
        self.assertEqual(max(abs(a-b) for _, a, b in rows), 2)

    def test_same_mean_examples(self):
        all_lit, average_a = compare((2, 10, 14, 6))
        one_lit, average_b = compare((1, 9, 13, 9))
        self.assertEqual(all_lit, (True,)*4)
        self.assertEqual(one_lit, (False, False, False, True))
        self.assertEqual(average_a, average_b)
        self.assertEqual(average_a, (True, False, False, True))

    def test_exact_mean_boundary(self):
        self.assertEqual(sum(compare((1, 2, 2, 2))[1]), 0)
        self.assertEqual(sum(compare((2, 2, 2, 2))[1]), 1)

    def test_same_count_does_not_imply_same_positions(self):
        before, after = compare((0, 11, 15, 6-1))
        self.assertEqual(sum(before), sum(after))
        self.assertNotEqual(before, after)

if __name__ == '__main__':
    unittest.main()
