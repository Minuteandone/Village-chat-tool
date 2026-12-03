import json
import subprocess
import sys
import unittest

from foundry_portraits import DESIGNS, portrait
from little_guy import roll_cast


class PortraitTests(unittest.TestCase):
    def test_each_base_has_unique_valid_shareable_pixels(self):
        cards = [portrait(guy) for guy in roll_cast("full cast", 8)]
        self.assertEqual(len(DESIGNS), 8)
        self.assertEqual(len({card["pixel_address"] for card in cards}), 8)
        for card in cards:
            self.assertEqual(len(card["pixels"]), 16)
            self.assertTrue(all(len(row) == 16 for row in card["pixels"]))
            self.assertEqual(card["pixel_address"].zfill(256), "".join(card["pixels"]))
            self.assertRegex(card["pixel_address"], "^[1-9a-f][0-9a-f]*$")
            self.assertTrue(card["picture_url"].endswith("#" + card["pixel_address"]))

    def test_seed_is_reproducible(self):
        first = [portrait(guy) for guy in roll_cast("frog pond", 5)]
        self.assertEqual(first, [portrait(guy) for guy in roll_cast("frog pond", 5)])

    def test_cli(self):
        output = subprocess.check_output(
            [sys.executable, "foundry_portraits.py", "--seed", "open chat", "--count", "4", "--json"],
            text=True,
        )
        self.assertEqual(len(json.loads(output)), 4)


if __name__ == "__main__":
    unittest.main()
