import json
import unittest
from unittest.mock import mock_open, patch

import bridge

REPO = "Minuteandone/Village-chat-tool"
ISSUES = f"https://api.github.com/repos/{REPO}/issues"
ORIGIN = {
    "issue_url": f"{ISSUES}/1", "user": {"login": "Minuteandone"},
    "body": "/village post general hello [[at]]Village\nnext line",
    "created_at": "2026-12-02T19:00:00Z",
}
VILLAGE = {"id": "open-chat", "chatRooms": [{"name": "general", "id": "room"}]}
RECEIPT = {
    "user": {"login": "github-actions[bot]"},
    "body": ("Open Chat accepted a message submission under Dot in general. Approval pending."
             "\n\nBridge receipt for GitHub comment `123`."),
}
MATCH = ("2026-12-02T19:00:02Z", 981, {
    "actionType": "USER_TALK", "roomId": "room", "speakerName": "Dot",
}, "hello @Village\nnext line")


class PostStatusTests(unittest.TestCase):
    def lookup(self, *, comments=(), messages=(), complete=True, origin=ORIGIN):
        with patch.dict("os.environ", {"GITHUB_TOKEN": "test", "VILLAGE_DISPLAY_NAME": "Dot"}):
            with patch.object(bridge, "call", side_effect=[origin, list(comments)]) as gh:
                with patch.object(bridge, "get_village", return_value=VILLAGE):
                    with patch.object(bridge, "day_public_messages",
                                      return_value=(messages, complete)) as feed:
                        result = bridge.check_post_status(REPO, 1, 123)
            feed.assert_called_once_with(VILLAGE, "2026-12-02")
            self.assertTrue(all(len(c.args) == 1 and c.kwargs.get("method") is None
                                for c in gh.call_args_list))
        return result

    def test_parse_and_reject_inappropriate_inputs(self):
        self.assertEqual(bridge.parse("/village check status 123"), ("check_status", 123))
        self.assertEqual(bridge.parse("/village status"), ("status",))
        for bad in ("", "0", "-1", "1 extra", "https://example.test"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                bridge.parse("/village check status " + bad)

    def test_pending_receipt_and_confirmed_public_match(self):
        result = self.lookup(comments=[RECEIPT], messages=[MATCH])
        self.assertIn("approval pending at submission", result)
        self.assertIn("one matching post found (event `981`", result)

    def test_ignores_same_text_before_submission_other_speaker_room_and_hidden(self):
        date, index, data, content = MATCH
        result = self.lookup(comments=[{**RECEIPT, "user": {"login": "fake"}}], messages=[
            ("2026-12-02T18:59:59Z", index, data, content),
            (date, index, {**data, "speakerName": "Other"}, content),
            (date, index, {**data, "roomId": "other"}, content),
            (date, index, {**data, "hasBeenApproved": False}, content),
        ])
        self.assertIn("no linked receipt", result)
        self.assertIn("no matching post found", result)
        self.assertIn("does not prove rejection", result)

    def test_duplicate_or_incomplete_match_is_not_a_unique_confirmation(self):
        for count, complete in ((2, True), (1, False)):
            result = self.lookup(messages=[MATCH] * count, complete=complete)
            self.assertIn("cannot identify this submission uniquely", result)
        self.assertIn("checked portion", self.lookup(complete=False))

    def test_receipt_message_id_distinguishes_duplicate_text_after_a_rename(self):
        comment = {**RECEIPT, "body": RECEIPT["body"].replace(
            "\n\nBridge receipt", "\nVillage message ID: `msg-1`.\n\nBridge receipt")}
        timestamp, idx, data, text = MATCH
        original = (timestamp, idx, {**data, "speakerName": "Old name", "chatMessageId": "msg-1"}, text)
        duplicate = (timestamp, idx + 1, {**data, "chatMessageId": "msg-2"}, text)
        result = self.lookup(comments=[comment], messages=[original, duplicate], complete=False)
        self.assertIn("one matching post found (event `981`", result)

    def test_rejects_comment_from_another_issue_before_village_lookup(self):
        with patch.dict("os.environ", {"GITHUB_TOKEN": "test"}):
            with patch.object(bridge, "call", return_value={**ORIGIN, "issue_url": f"{ISSUES}/7"}):
                with patch.object(bridge, "get_village") as village:
                    with self.assertRaisesRegex(ValueError, "same issue"):
                        bridge.check_post_status(REPO, 1, 123)
                village.assert_not_called()

    def test_workflow_dispatches_read_only_check_and_correlates_post_receipt(self):
        env = {"GITHUB_EVENT_PATH": "event.json", "GITHUB_REPOSITORY": REPO, "GITHUB_TOKEN": "test"}
        for command, is_post in (("/village check status 123", False), (ORIGIN["body"], True)):
            with self.subTest(command=command):
                event = {"issue": {"number": 1, "user": ORIGIN["user"]},
                         "comment": {"id": 123, "user": ORIGIN["user"], "body": command}}
                with patch.dict("os.environ", env), patch("builtins.open", mock_open(read_data=json.dumps(event))):
                    with patch.object(bridge, "get_village", return_value=VILLAGE), \
                         patch.object(bridge, "post", return_value="No message sent.") as post, \
                         patch.object(bridge, "check_post_status", return_value="No matching post.") as check, \
                         patch.object(bridge, "call") as reply:
                        bridge.main()
                body = reply.call_args.args[1]["body"]
                if is_post:
                    post.assert_called_once()
                    check.assert_not_called()
                    self.assertIn("Bridge receipt for GitHub comment `123`.", body)
                else:
                    post.assert_not_called()
                    check.assert_called_once_with(REPO, 1, 123)
                    self.assertEqual(body, "No matching post.")


if __name__ == "__main__":
    unittest.main()
