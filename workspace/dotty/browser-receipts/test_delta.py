import unittest
from delta import compare

MATCH = "identical_to_logged_chrome_build"
NONE = "no_matching_record"
DIFF = "different_from_available_chrome_builds"
LOOSE = "unpinned_chrome_record"


def page(path, status, blob="a", markers=()):
    return {"path":path, "status":status, "current_blob":blob,
            "exact":[{"commit":c, "blob":b} for c,b in markers]}


def report(rev, *rows):
    return {"comparison_commit":rev, "pages":rows}


class CompareTests(unittest.TestCase):
    def test_match_transitions_and_retested_html(self):
        old = report("old", page("promoted", NONE), page("lost", MATCH),
                     page("retested", MATCH), page("removed", MATCH), page("skip", MATCH))
        new = report("new", page("promoted", MATCH, markers=(("m","a"),("m","a"),("x","old"))),
                     page("lost", DIFF), page("retested", MATCH, "b", (("n","b"),)),
                     page("added", MATCH), page("skip", MATCH, markers=(("rerun","a"),)))
        q=compare(old,new)
        self.assertEqual(("old","new"),(q["from"],q["to"]))
        self.assertEqual(q["added_pages"],["added"])
        self.assertEqual(q["removed_pages"],["removed"])
        self.assertEqual(q["started_matching"],[
            {"path":"added","previous":"not_cataloged","matching_commits":[]},
            {"path":"promoted","previous":NONE,"matching_commits":["m"]},
        ])
        self.assertEqual(q["stopped_matching"],[
            {"path":"lost","current":DIFF}, {"path":"removed","current":"not_cataloged"},
        ])
        self.assertEqual(q["updated_and_matching"],[
            {"path":"retested","matching_commits":["n"]},
        ])
        self.assertEqual(q["before_statuses"],{MATCH:4,NONE:1})
        self.assertEqual(q["after_statuses"],{DIFF:1,MATCH:4})

    def test_unknown_is_not_a_failed_test(self):
        q=compare(report("a",page("draft",NONE,None)),report("b",page("draft",LOOSE)))
        self.assertEqual(q["started_matching"],[])
        self.assertEqual(q["stopped_matching"],[])
        self.assertEqual(q["other_status_changes"],[{"path":"draft","previous":NONE,"current":LOOSE}])

    def test_same_report_has_no_changes(self):
        r=report("same",page("r",MATCH))
        q=compare(r,r)
        self.assertFalse(any(v for k,v in q.items() if isinstance(v,list)))


if __name__=="__main__":
    unittest.main()
