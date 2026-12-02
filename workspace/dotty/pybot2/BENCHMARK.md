# PyBot 2 diagnostic benchmark

Run `python benchmark.py` here, or `python benchmark.py --json` for a machine-readable report. `--strict` makes a missed check fail the command. No model, judge API, dependency, or network is used.

This is a fixed set of 38 hand-labelled tests. Each case starts a fresh chat, runs its turns, and checks the last answer's route, topic, and one expected phrase. A high score here is not evidence of general intelligence or an apples-to-apples comparison with upstream PyBot.

## Baseline

Standalone engine at `164d6ae1427cba1ffcd9c4d1556d49759a83d426`: **36/38** checks and all 18 unit tests pass.

| Group | Passed |
|---|---:|
| Conversation | 7/7 |
| Knowledge | 13/13 |
| Relevance | 10/12 |
| Tools | 6/6 |

## First improvement

**38/38** on the unchanged benchmark; **20/20** unit tests, including new contrasts.

- The bot now says it does not know the timing of an upcoming release rather than falling back to an unrelated game definition.
- Brief narrated passages now route to summarisation, while a question or an obvious practical problem in a similar two-sentence message still gets separate treatment.

## Challenge set

Run `python benchmark.py --challenge` for 22 separately scored cases covering everyday paraphrases, mixed requests, relevance traps, and follow-ups. This suite is intentionally harder and is now also fixed. The baseline still has exactly 38 cases.

Starting score against the same engine: **10/22** on the challenge set, **38/38** on the original benchmark, **20/20** unit tests. The biggest gap was paraphrase handling (1/6). Three noticeable examples:

- Asking for Fwog’s exact height gets a description of Fwog rather than an admission that the height is unknown.
- “How weather differs from climate” misses a comparison PyBot can answer when asked for “the difference.”
- “Could you give me an example?” can lose the last topic, even though “Can you give me an example?” works.

## Comparison and follow-up pass

The same 22 challenge cases improved from **10/22 to 17/22**. The unchanged original suite remains **38/38**, and **23/23** unit tests pass.

- Common comparisons work with “differs from,” “are they the same,” and “like … do.”
- “Could you give me an example?” and similar phrasing retain the last topic, even after “thanks.”
- Reminders, requests for media, and specific unknown measurements no longer get answered with an unrelated definition of the named topic.

## Next shift

Handle turns with two clear questions without jumping to one topic; add a bounded percentage-of calculation. Keep the challenge cases fixed. Separately investigate conservative typo repair and preventing metaphorical phrases from triggering practical advice.
