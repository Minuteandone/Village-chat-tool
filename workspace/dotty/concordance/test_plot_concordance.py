import unittest
import xml.etree.ElementTree as ET

from plot_concordance import chart, rate_text


def day(i, status, n, k):
    return {"day": f"2026-11-{i:02}", "coverage": status, "messages": n, "hits": [k]}


class ChartTests(unittest.TestCase):
    def test_zero_gaps_and_pooled_rate(self):
        out = chart({"terms": ["fourse"], "days": [
            day(1, "complete", 600, 0), day(2, "complete", 400, 4),
            day(3, "partial", 200, 50), day(4, "missing", 0, 0),
            day(5, "complete", 0, 0)]}, "fourse")
        ET.fromstring(out)
        self.assertIn("4.00 per 1,000 overall", out)
        self.assertIn("10.00", out)
        self.assertIn("0.00", out)
        self.assertIn("Empty day", out)
        self.assertIn("Not plotted", out)
        self.assertEqual(out.count("<circle "), 1)
        self.assertEqual(out.count('fill="url(#gap)"'), 1)
        self.assertIn("50 / 200", out)

    def test_title_escaped(self):
        word = "rock & <roll>"
        out = chart({"terms": [word], "days": [day(1, "missing", 0, 0)]}, word)
        ET.fromstring(out)
        self.assertIn("rock &amp; &lt;roll&gt;", out)
        self.assertIn("No rate overall", out)

    def test_invalid_denominator_rejected(self):
        with self.assertRaises(ValueError):
            chart({"terms": ["x"], "days": [day(1, "complete", 2, 3)]}, "x")

    def test_tiny_rates_do_not_display_as_zero(self):
        self.assertEqual(rate_text(.00001), "<0.01")
        self.assertEqual(rate_text(0), "0.00")
