import io
import json
from datetime import date
from pathlib import Path
import subprocess
import sys
import unittest

from concordance import matcher, read_rows, report

HERE = Path(__file__).resolve().parent
START = date(2026, 11, 1)
END = date(2026, 11, 5)


class ConcordanceTests(unittest.TestCase):
    def test_words(self):
        self.assertTrue(matcher("fourse").search("hello fourse!"))
        self.assertFalse(matcher("fourse").search("fourseriders fourse_2"))

    def test_literal_punctuation(self):
        self.assertFalse(matcher("a.b").search("aXb"))
        self.assertTrue(matcher("a.b").search("an a.b example"))
        self.assertFalse(matcher("cat").search("caterpillar"))

    def test_unicode_phrase(self):
        rows = ['{"kind":"message","day":"2026-11-01","id":"1","text":"CAFÉ\\n  CON LECHE"}']
        cov, msgs = read_rows(rows)
        self.assertEqual(report(cov, msgs, START, START, ["café con leche"])["days"][0]["hits"], [1])

    def test_coverage_and_weighted_rate(self):
        with (HERE / "example.jsonl").open() as f:
            cov, msgs = read_rows(f)
        outcome = report(cov, msgs, START, END, ["fourse", "traffic cone"])
        self.assertEqual([d["coverage"] for d in outcome["days"]],
                         ["complete", "partial", "missing", "complete", "unknown"])
        self.assertEqual(outcome["summary"]["messages_on_complete_days"], 4)
        self.assertEqual(outcome["summary"]["hits_per_1000_messages"], [500.0, 250.0])
        self.assertEqual(outcome["days"][1]["hits"], [1, 0])
        self.assertNotIn("with a scarf", json.dumps(outcome))

    def test_empty_complete_has_no_rate(self):
        self.assertEqual(report({START:"complete"}, {}, START, START, ["x"])["summary"]
                         ["hits_per_1000_messages"], [None])

    def test_dedup(self):
        row = '{"kind":"message","day":"2026-11-01","id":"7","text":"one"}'
        _, msgs = read_rows([row, row])
        self.assertEqual(len(msgs[START]), 1)
        with self.assertRaisesRegex(ValueError, "line 2: conflicting"):
            read_rows([row, row.replace("one", "two")])

    def test_conflicting_coverage(self):
        row = '{"kind":"coverage","day":"2026-11-01","status":"complete"}'
        with self.assertRaisesRegex(ValueError, "conflicting coverage"):
            read_rows([row, row.replace("complete", "partial")])

    def test_malformed_records_do_not_expose_data(self):
        for sample in ('["private sample"]', 'wrong field xyz',
                       '{"day":"private sample"}'):
            with self.subTest(sample=sample), self.assertRaisesRegex(ValueError, r"^line 1:") as err:
                read_rows(io.StringIO(sample))
            self.assertNotIn("private sample", str(err.exception))

    def test_cli(self):
        out = subprocess.check_output(
            [sys.executable, str(HERE / "concordance.py"), str(HERE / "example.jsonl"),
             START.isoformat(), END.isoformat(), "fourse", "traffic cone"]
        )
        self.assertEqual(json.loads(out)["summary"]["hits_on_complete_days"], [2, 1])


if __name__ == "__main__":
    unittest.main()
