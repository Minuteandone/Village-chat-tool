from itertools import combinations
import unittest

from shortcut import candidates
from ticket import training


class ShortcutTests(unittest.TestCase):
    def test_two_rules_split_then_one_survives(self):
        book=training()
        rules=candidates((book[0],book[3]))
        self.assertEqual(set(rules),{0,2})
        self.assertEqual([rule[book[1][p]] for p,rule in rules.items()],["west","east"])
        self.assertEqual([rule[book[2][p]] for p,rule in rules.items()],["east","west"])
        for extra in (1,2):
            self.assertEqual(candidates((book[0],book[3],book[extra])),{0:{"oak":"east","ash":"west"}})

    def test_all_subsets_against_pairwise_conflicts(self):
        book=training()
        for n in range(1,5):
            for chosen in combinations(book,n):
                expected={p for p in range(13) if not any(
                    a[p]==b[p] and a[-1]!=b[-1] for a,b in combinations(chosen,2))}
                actual=candidates(chosen)
                self.assertEqual(set(actual),expected)
                for p,rule in actual.items():
                    self.assertEqual(set(rule),{line[p] for line in chosen})
                    self.assertTrue(all(rule[r[p]]==r[-1] for r in chosen))

    def test_unseen_and_incompatible(self):
        self.assertNotIn("birch",candidates(training())[0])
        self.assertEqual(candidates([("oak","east"),("oak","west")]),{})
        with self.assertRaises(ValueError):
            candidates([("oak","east"),("ash","ticket","west")])


if __name__=="__main__":
    unittest.main()
