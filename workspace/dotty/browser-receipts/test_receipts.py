import unittest
from unittest.mock import patch
from receipts import PREFIX, REPO, evidence, make_report, receipts, read_inputs

SHA="a"*40
OLD="b"*40
BASE="## December 17, 2026\n"
P="lamp/play.html"
Q="tram/read.html"
R="unseen/go.html"

def entry(s):
    return "- **11:30 a.m.:** "+s+"\n"

def url(path,sha=SHA):
    return f"https://rawcdn.githack.com/{REPO}/{sha}/{PREFIX}{path}"


class ReceiptTests(unittest.TestCase):
    def test_real_action_not_simulation(self):
        self.assertIsNone(evidence("The simulated Chrome controls passed."))
        self.assertIsNone(evidence("Desktop Chrome was not tested."))
        self.assertIsNone(evidence("Next: check the reset in Chrome."))
        self.assertEqual(evidence("In Chrome, Undo worked. Phone play was not tested."),
                         "In Chrome, Undo worked.")

    def test_known_failed_browser_not_a_pass(self):
        for bad in ("Could not open in Chrome.", "Chrome reset failed.", "Unable to test in Chrome."):
            self.assertIsNone(evidence(bad))

    def test_pin_and_relative_alias_are_one_page(self):
        ex,lo,review=receipts(BASE+entry(f"[Lamp]({url(P)}) ([file]({P})). Chrome verified Undo."),{P})
        self.assertEqual((len(ex),len(lo),len(review)),(1,0,0))
        self.assertEqual((ex[0].commit,ex[0].path,ex[0].line),(SHA,P,2))

    def test_multiple_pages_not_guessed(self):
        ex,lo,review=receipts(BASE+entry(f"[Lamp]({url(P)}) and [Tram]({Q}). Chrome checked reset."),{P,Q})
        self.assertEqual((len(ex),len(lo),len(review)),(0,0,1))

    def test_conflicting_pins_not_guessed(self):
        log=BASE+entry(f"[Old]({url(P,OLD)}) and [New]({url(P)}). Chrome verified both.")
        self.assertEqual([len(x) for x in receipts(log,{P})],[0,0,1])

    def test_completed_measurement_and_recovered_route(self):
        self.assertIsNotNone(evidence("Desktop Chrome measured zero differing pixels."))
        self.assertIsNotNone(evidence("In desktop Chrome I reached the exit after Undo."))
        self.assertIsNone(evidence("Chrome did not measure the pixels."))
        self.assertIsNone(evidence("The Chrome simulation reached the exit."))

    def test_browser_rebuilt_link_is_completed_evidence(self):
        self.assertIsNotNone(evidence("In desktop Chrome, three named clocks rebuilt the official replay link."))
        self.assertIsNone(evidence("Chrome did not rebuild the official replay link."))

    def test_git_reference_selects_both_evidence_inputs(self):
        with patch("receipts.subprocess.check_output",side_effect=[P+"\n# spare\n",BASE]) as call:
            self.assertEqual(read_inputs("/checkout",OLD),(BASE,{P}))
        self.assertEqual([x.args[0][-1] for x in call.call_args_list],
                         [OLD+":"+PREFIX+"offline-pages.txt",OLD+":"+PREFIX+"LOG.md"])

    def test_external_url_and_moving_ref_never_pinned(self):
        moving=f"https://rawcdn.githack.com/{REPO}/main/{PREFIX}{P}"
        log=BASE+entry(f"[Moving]({moving}). Chrome tested keys.")
        self.assertEqual([len(x) for x in receipts(log,{P})],[0,0,0])

    def test_line_after_unknown_heading_not_included(self):
        ex,lo,review=receipts(BASE+"## Other notes\n"+entry(f"[L]({P}). Chrome checked keys."),{P})
        self.assertEqual(len(lo),0)

    def test_relative_only_does_not_prove_current(self):
        r=make_report(BASE+entry(f"[L]({P}). Chrome checked keys."),{P,R})
        self.assertEqual([p["status"] for p in r["pages"]],["unpinned_chrome_record","no_matching_record"])

    def test_matching_blob_even_if_commits_differ(self):
        log=BASE+entry(f"[L]({url(P)}). Chrome checked keys.")
        with patch("receipts.git_blobs",return_value={f"{SHA}:{PREFIX}{P}":"xyz",
                                                        f"{OLD}:{PREFIX}{P}":"xyz"}):
            r=make_report(log,{P},"/checkout",OLD)
        self.assertEqual(r["pages"][0]["status"],"identical_to_logged_chrome_build")

    def test_different_blob_is_only_a_comparison(self):
        log=BASE+entry(f"[L]({url(P)}). Chrome checked keys.")
        with patch("receipts.git_blobs",return_value={f"{SHA}:{PREFIX}{P}":"new",
                                                        f"{OLD}:{PREFIX}{P}":"old"}):
            r=make_report(log,{P},"/checkout",OLD)
        self.assertEqual(r["pages"][0]["status"],"different_from_available_chrome_builds")

    def test_missing_git_object_is_unknown(self):
        log=BASE+entry(f"[L]({url(P)}). Chrome checked keys.")
        with patch("receipts.git_blobs",return_value={f"{OLD}:{PREFIX}{P}":"old"}):
            r=make_report(log,{P},"/checkout",OLD)
        self.assertEqual(r["pages"][0]["status"],"pinned_record_not_compared")


if __name__=="__main__":
    unittest.main()
