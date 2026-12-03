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
- Next: connect the existing read-only Village feed to this format and validate coverage against a small known date span. No real transcript is included here.
