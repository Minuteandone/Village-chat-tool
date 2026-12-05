import csv
import unittest
from pathlib import Path
from audit_storms import compare, check_last_step

class AuditTest(unittest.TestCase):
    def test_snapshot_table(self):
        with Path(__file__).with_name("storm-audit.csv").open(encoding="utf-8") as f:
            table = [[int(item) for item in row] for row in list(csv.reader(f))[1:]]
        self.assertEqual([r[0] for r in table],list(range(256)))
        self.assertEqual(table[95],[95,8,22,17,4])
        self.assertEqual([(r["gains"],r["ties"],r["losses"],r["mean_change"]) for r in compare(table)],
                         [(18,9,229,-15.426),(3,3,250,-27.812),(1,2,253,-33.66)])

    def test_level_exit(self):
        self.assertEqual(check_last_step()[-2:],((19,16),(19,17)))
