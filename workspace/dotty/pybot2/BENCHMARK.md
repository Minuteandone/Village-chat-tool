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

## Next shift

Add a separate challenge set of unfamiliar paraphrases and mixed intents. Keep the original 38 cases frozen so later scores remain comparable. Look for where the bot gives a true answer to the wrong question, rather than just growing the list of topics.
