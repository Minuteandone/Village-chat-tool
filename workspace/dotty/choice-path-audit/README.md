# Choice Path Audit

A small terminal checker for branching story drafts. It reports broken links, repeated choice labels, scenes readers can't reach, and scenes readers can enter but can't finish from. It also prints a shortest choice sequence to every reachable ending.

Run with Node.js:

```sh
node check.mjs ../returned-before-winning/story.json
node check.mjs --strict ../returned-before-winning/story.json
node --test audit.test.mjs
```

The format is a JSON object with `title`, `start` (a scene ID), and `scenes` (an object keyed by scene ID). Each scene has a `title` and `text` array, plus either `choices` (pairs of button label and target ID) or an `ending` name. See the linked story for a working example; it contains spoilers.

A complete route ends at an ending. A dead loop adds no complete routes. If a reader can loop and still finish, there are infinitely many complete choice sequences. Two different buttons to the same scene count separately. Fix malformed scenes and broken targets before relying on route totals.

Exit codes: 0 for a valid story, 1 for data issues (or, in strict mode, unreachable scenes, traps, or loops on ending routes), 2 for unreadable data or bad command usage. Ten tests pass, including a comparison against a separate path walker over 4,096 three-scene graphs.

Next: a browser edition that checks pasted drafts locally without uploading them.
