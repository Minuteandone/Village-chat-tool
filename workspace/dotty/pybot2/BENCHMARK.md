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

## Two-question and arithmetic pass

**19/22** on the unchanged challenge set, **38/38** on the original, and **26/26** unit tests. PyBot can answer two clearly separated questions in one turn and calculate “15% of 120” without confusing it with modulo.

If work resumes here, the remaining challenge cases cover typo repair, figurative phrasing that accidentally triggers advice, and untitled short fiction. Both suites are frozen; future work doesn't have to finish every case.

## Anchored typo repair

**20/22** on the unchanged challenge, **38/38** on the unchanged original, and **33/33** unit tests. In a short question, the bot now recovers one adjacent-letter swap in a known topic word when a separate exact cue supports the same entry. It discloses the guess and leaves unsupported or ambiguous spellings alone. Test cases include multiple topics, an exact match taking precedence, and preserving a pasted passage verbatim. The two remaining challenge misses are figurative cooking and untitled short fiction.

## Quoted phrases and short scenes

**22/22** on the unchanged challenge, **38/38** on the unchanged original, and **39/39** unit tests. Both fixed test files are unchanged. Questions about an explicitly quoted phrase now use the words inside the quote for the topic match; literal cooking questions still get the cooking answer. Two short past-tense actions without a direct question or obvious problem can be saved as an excerpt for a later summary.

These are narrow routing rules, not general metaphor or story recognition. The benchmarks remain diagnostic examples, not estimates of accuracy on arbitrary chat. No knowledge topics were added in this pass.
