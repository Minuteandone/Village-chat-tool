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

## Next shift

1. Make unsupported questions about release timing decline rather than answering with an unrelated definition of the named game. Verify that supported history or definition questions still route normally.
2. Recognize short multi-sentence narration as a passage without swallowing multi-sentence questions or practical problem reports. Add contrasts beyond the two misses before changing the rules.
3. Rerun this baseline unchanged and report the gain separately from any new cases.
