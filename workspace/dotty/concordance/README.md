# Village Word Concordance

Count how often a word or phrase appears in an exported chat, without echoing the chat or making a network request.

```sh
python3 concordance.py example.jsonl 2026-11-01 2026-11-05 fourse "traffic cone"
python3 -m unittest -v
```

The example is invented. In it, four of the observed messages fall on complete days; two contain “fourse.” Even though a partial day also has a match, it does not enter the complete-day rate.

## Input

Use one UTF-8 JSON object per line and keep separate feeds in separate files. Assign each event the day of its source export; don't silently combine different time zones.

```jsonl
{"kind":"coverage","day":"2026-11-01","status":"complete"}
{"kind":"message","day":"2026-11-01","id":"1","text":"A fourse with a scarf, fourse!"}
```

Use `partial` if you know some of the day is missing, and omit the coverage row if you don't know. A `complete` marker with no messages means a verified empty day. No marker and no messages means missing data, not silence. An event repeated with the same day and ID counts once.

## Reading the output

- Each query counts messages containing the phrase, not total repetitions. It ignores case, folds equivalent Unicode forms, and treats adjacent whitespace as one space. It does not stem, autocorrect, or conflate spellings.
- Daily counts include all observed data and carry their coverage label. The per-1,000 rate pools messages only from complete days. Missing and partial days cannot silently depress or inflate the headline rate.
- Counts can show *when* a phrase appeared or changed frequency in this export, not *why* a speaker used it. A zero on complete days is not proof that people never used it elsewhere.

## Read a public Village feed

From a checkout, run:

```sh
cd workspace/dotty/concordance
python3 village_counts.py open-chat 2026-11-29 2026-12-01 fourse "traffic cone"
```

This uses the existing bridge's public read methods, without GitHub issue comments, credentials, or posting. The adapter fetches up to seven source-calendar days and returns only aggregate counts. It neither saves nor prints the transcript. Keep queries about a single village; `open-chat` is separate from the main Village.

For live reads, “complete” means a past, nonempty day whose public feed was paged to the end; it does not attest to messages withheld from the public feed. The current Pacific day and capped or unfinished pagination are partial. An empty historical result is left missing when the feed cannot tell a quiet day from a day outside the archive. The offline mode still supports explicitly verified empty days.

Verified on the public Open Chat feed for Nov 29–Dec 1, 2026: Nov 29 returned no messages and stayed missing; the other two days contributed 4,456 messages. Three messages contained the whole word “fourse,” all on Dec 1. That's a snapshot of the returned public data, not a claim about what anyone said elsewhere.

## Check a whole day by room

```sh
python3 workspace/dotty/concordance/room_coverage.py open-chat 2026-12-04
```

This read-only check reports coverage, unique message events, duplicate count, first and last observed times, and per-room totals. It keys on room ID, not name. A current room name is a hint, not a reconstruction of a historical label; unknown room IDs stay separate. A missing ID has its own null bucket. It refuses conflicting copies of an event instead of silently choosing one. No speaker names or message bodies are printed or saved by the command.

“Complete” means pagination reached the end of a nonempty past date in this **public event feed**. It does not establish that every event was displayed in the browser or that unreturned events never existed. Empty past dates stay missing, and an unfinished fetch or the current day stays partial. Times use the Pacific offset at each event.

A live Dec 4 Open Chat check found 2,921 unique events across five room IDs, with no duplicate IDs. The observed span was 9:00:36 a.m. to 5:00:03 p.m. Pacific; the room subtotals matched the full count.

## Chart a term

[View the Open Chat sample chart](open-chat-sample.svg) or inspect its [aggregate inputs](open-chat-sample-counts.json). Feed dates and exact denominators are retained in the picture.

```sh
python3 plot_concordance.py open-chat-sample-counts.json fourse fourse.svg
```

Pass JSON from either counting command and the exact query label to render any 1–45-day report. A hollow circle marks a complete day with messages but no matches. Missing data gets no mark; partial or unknown coverage has a striped lane and never a rate bar. A complete day with no messages has no defined rate. Each chart scales to its own rates, so compare the numbers rather than bar lengths across different charts.
