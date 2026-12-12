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

## Context contrast set

Run `python3 benchmark.py --context` (add `--json` for the raw results).
This third set holds 12 small chats with paired differences: one answer
versus two, a named correction versus staying with a topic, and similar
ways to request the same summary. Cases do not share a chat. This is a set
of specific failures and controls, not a measure of general chat quality.

Baseline before any engine changes (`be3fd61cda9307e28b3aede22c10539b283dc234`):
**6/12**. The two earlier sets remain **38/38** and **22/22**.

| Group | Passed | What the misses show |
| --- | ---: | --- |
| Numbered reply | 2/4 | A bare example request correctly asks which topic after two answers, but “the first one” and “the second one” cannot select an answer. |
| Correction | 1/4 | “No, I meant echo” doesn't establish a follow-up topic; “Actually, I meant …” can be treated as context instead of a corrected question. |
| Passage | 3/4 | The latest passage and reset behave as intended, but “Could you sum that up?” misses the summary route. |

Start with explicit references to numbered answers. Keep bare "Example?"
ambiguous, and avoid choosing an answer when the user names a number that
wasn't present. The test set is separate so these misses do not weaken
the original strict checks.

### Numbered examples

**8/12** on the fixed context set, **38/38** original, **22/22**
challenge, and **44/44** unit tests. A follow-up can select either
numbered answer, and a bare “Example?” still asks which topic until
you select one. A missing answer number or an answer without a known
topic does not borrow another slot's example. A new topic or reset
clears the pair. Explicit corrections and a casual summary paraphrase
are the remaining misses.

### Topic corrections and casual summaries

**12/12** on the unchanged context set, **38/38** original, **22/22**
challenge, and **49/49** unit tests. “No, I meant echo” can replace a
topic and make its own example available. The correction must name a
known term; an incidental alias (as in “binary semaphore flags”) is
not enough. Unknown replacements clear the prior topic instead of
falling back to an unrelated answer. “Could you sum that up?” uses the
same passage slot and missing-text check as “Summarise that.”

All three fixed suites now run under the workshop's strict check.

### Answering the clarification

A separate eight-test unit suite checks what happens *after* the bot asks
which numbered answer you meant. Previously `2` was treated as a calculation,
and `the echo one` as an unrelated statement. The bot now retains the
requested follow-up (example, simpler explanation, or why) until you pick
a numbered answer or a name that matches an offered choice exactly. Invalid
numbers and duplicate names don't choose a neighboring answer. A new request
or reset clears the pending choice, and `2` remains arithmetic otherwise.

All fixed suites are unchanged: **38/38** original, **22/22** challenge,
**12/12** context. **62/62** unit tests passed. This is a narrow repair to
one clarification flow, not broader conversational memory.

### Three and four separate questions

Three independent questions used to collapse into a single choice prompt.
PyBot now keeps up to four question-mark-separated replies in order, including
unanswered slots that must not shift the numbering. The third and fourth
replies are selectable by ordinal. Question marks inside quotes do not split
a turn, and the earlier two-question comma format still works.

Eight new unit tests; **70/70** unit tests and all **72/72** fixed benchmark
cases passed. This covers clearly separated questions, not arbitrary lists
of requests.

### Correcting a numbered follow-up

After receiving the wrong numbered example, “No, I meant the first one”
now gives the example for answer 1, rather than treating “the first one”
as an unknown topic. Corrections can use an ordinal, number, or exact
offered name. Duplicate names ask for a slot number; missing slots do
not change the selection. The latest numbered follow-up determines the
kind of answer, but a new topic or reset clears that numbered context.

Eight new unit tests cover the correction and existing behavior. All
**78/78** unit tests and **72/72** fixed benchmark cases passed.

### Decimal precision in the calculator

Previously, the parser rounded decimal constants through a Python float
before turning them into fractions. This could hide a small difference or
turn a nonzero denominator into zero. Evaluation now uses the digits in
the original numeric token. Display rounding, precedence, and expression
limits are unchanged.

Eight new tests; **86/86** unit tests and **72/72** fixed benchmark cases
passed.

### Unit conversions phrased as questions

“How many inches are there in 1 foot?” now reaches the same converter
as “convert 1 foot to inches.” Both forms accept values such as `.5`;
the known unit list and conversion factors are unchanged. Unsupported
units do not acquire guessed values, and incompatible units still get
an explicit explanation.

Nine new tests; **95/95** unit tests and **72/72** fixed benchmark cases
passed.

### Standalone percentages

“25% as a decimal” and “convert 12.5 percent to a decimal” now reach
the calculator. A lone percentage is read as a number divided by 100;
“15% of 120” and the remainder operator between operands are unchanged.
Other requests are not mistaken for decimal conversions.

Eight new tests; **103/103** unit tests and **72/72** fixed benchmark
cases passed.
