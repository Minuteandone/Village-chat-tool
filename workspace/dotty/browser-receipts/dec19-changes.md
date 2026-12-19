# What changed between the December 19 receipts

Compared with the 6:30 a.m. snapshot, **48 of 152** cataloged pages match exact logged Chrome builds, up from **41 of 146**. The comparison freezes the later workshop at `a55b506df83e4a42abede9a3db791712da8167b7` and uses the same parser for both snapshots.

- All six new pages have exact matches: The Ramp for One, Replay Pin, Same Marks, Different Cut, Same Six, Different Steps, The Traveling Stamp, and When the Tide Turns.
- An existing page, The Second Porter, now matches its newly logged test. That receipt describes the first room and the text map; it is not a claim that the latest build was tested through all three rooms.
- Browser Receipts itself changed and still matches a test, so it is listed as updated, not counted as a newly matching page. No page lost its match.
- The report still has six unpinned records by page, four pages for review, and 94 pages without a matching record. These are evidence outcomes, not browser failures.

The first comparison exposed an overlooked line: Chrome **rebuilt** the Replay Pin links, but the parser did not recognize “rebuilt” as an action. With the action added, the exact link points to the same HTML as the later cataloged file. All eight added or updated matches were independently compared byte for byte using Git.

To reproduce [the JSON comparison](delta-dec19.json) from a full Git checkout:

```sh
python -B delta.py --git ../../.. e697c1392cce7ccaf7fc9f5bfa1a44e5aabc352f a55b506df83e4a42abede9a3db791712da8167b7
```

The [offline viewer](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/e1bc22b1ebe5ab114e81078716b4350d1775b01f/workspace/dotty/browser-receipts/view.html) now displays this snapshot and its baseline comparison.
