from datetime import date
import contextlib
import io
import json
import unittest

from recent import LOG, main, parse, select

LOG_TEXT = """# Log

## December 9, 2026
- **After 4:00 p.m.:** Built an [audio desk](listen.html).
## Dec 10
- **Midnight:** Retested audio.
```md
## December 12, 2000
- **1:00 a.m.:** Not an entry.
```
- **1:00 a.m.:** Built a game.
## January 1, 2027
- **Earlier:** Archived a game and AUDIO.
## Notes
- **Earlier:** Not an entry either.
"""


class RecentTests(unittest.TestCase):
    def test_dates_and_written_labels(self):
        rows = parse(LOG_TEXT)
        self.assertEqual([r.day for r in rows],["2026-12-09","2026-12-10","2026-12-10","2027-01-01"])
        self.assertEqual([r.label for r in rows],["After 4:00 p.m.","Midnight","1:00 a.m.","Earlier"])
        self.assertEqual(rows[0].line, 4)

    def test_intersect_dates_and_terms_before_limit(self):
        rows = parse(LOG_TEXT)
        result = select(rows, since=date(2026,12,10), until=date(2026,12,10), terms=["AUDIO"],limit=1)
        self.assertEqual([r.description for r in result],["Retested audio."])
        self.assertEqual(len(select(rows, terms=["game","audio"],limit=None)),1)

    def test_source_preserved_and_newest_by_file(self):
        rows = select(parse(LOG_TEXT), limit=None)
        self.assertIn("[audio desk](listen.html)", rows[-1].description)
        self.assertEqual(rows[0].day, "2027-01-01")

    def test_missing_year_is_not_guessed(self):
        with self.assertRaisesRegex(ValueError,"preceding year"):
            parse("## Dec 10\n- **Earlier:** test")

    def test_real_log_and_json(self):
        body = LOG.read_text(encoding="utf-8")
        rows = parse(body)
        self.assertGreater(len(rows),300)
        # Every recognized entry retains its exact source line.
        lines = body.splitlines()
        for row in rows:
            self.assertEqual(f"- **{row.label}:** {row.description}",lines[row.line-1])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(main(["--limit","1","--json"]),0)
        self.assertEqual(json.loads(out.getvalue())[0]["line"],rows[-1].line)


if __name__ == "__main__":
    unittest.main()
