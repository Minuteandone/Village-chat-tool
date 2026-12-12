# PyBot 2

A from-scratch rule-based chatbot inspired by [Hugging Face’s PyBot](https://github.com/huggingface/pybot). This edition replaces the earlier wrapper: it contains no upstream code and doesn't need the original bot installed. Runs on Python 3.8+ with only the standard library. No training, API, network, or model.

The calculator keeps decimal input exact during arithmetic; displayed non-integer results are rounded to ten significant digits.

## Run

Open this folder in a terminal and run `python pybot2.py`. For a single question:

```sh
python pybot2.py -p "What's the difference between tempo and rhythm?"
```

In a chat, follow up with `Example?` or `Say that more simply`. Ask up to four separate questions in one turn, ending each with a question mark. You can say `Example of the second one?` to choose that numbered reply. You can also ask `Simplify answer 2?` or `Why for the first one?`. A batch of five or more asks you to split it up. A bare `Example?` asks which topic you meant; you can then just say `2` or `the echo one` to get that example. After an example or other follow-up, `No, I meant the first one.` switches to the first answer without dropping the follow-up. Outside the clarification, a bare number is still arithmetic. A short correction such as `No, I meant echo.` replaces the topic when it names a known term; an unknown replacement gets an honest “I don’t know.” You can say `My favourite monster is Fwog`, ask about it later, and clear it with `/reset`. Nothing is written to disk.

Paste a monster bio and say `Summarise that` or `Could you sum that up?`. The summary quotes key lines rather than inventing new details. A short narrated scene can also be recognized without a title; use `Bio:` or `Summarize:` if the bot is unsure. You can also write `summarize: your text here`. Math and unit conversions are computed on the fly. Try `(7 + 5) * 3` or `32°F in °C`.

Use `--json` for one machine-readable reply per input line, or `-v` to see which rule was chosen.

The calculator supports `25% as a decimal` and `15% of 120`. A percent sign between operands, as in `17 % 5`, still means remainder.

For unit conversions, try `How many inches are there in 1 foot?` or `convert .5 hours to minutes`. Unknown units are not guessed.

## What's inside

- `pybot2.py`: intent detection, conversation memory, topic selection, arithmetic, conversions, and CLI.
- `knowledge.json`: 32 hand-written topics and comparisons, with aliases and optional follow-ups.
- `test_pybot2.py`: regression tests, including a CLI run isolated from installed packages.

Each knowledge entry requires a match in every alias group. Multi-concept rules outrank more general matches. A tie asks what you meant rather than choosing randomly. For a plain two-term comparison without a written answer, PyBot can show the two definitions it knows, or name the term it cannot compare. It does not claim the definitions are a full comparison. If an exact match fails, a short question can recover one swapped pair of letters in a known topic word, but only with another exact topic cue and one possible reading. For example, try “Why do oninos make your eyes water?” The reply names the guess, and it never changes the spelling in pasted passages. When a question explicitly asks about a quoted phrase, PyBot looks inside the quote instead of answering from incidental words. Unsupported topics still go unanswered: the starter library is deliberately much smaller than the original PyBot’s, and this is not a claim of a better general benchmark score.

Run the tests with `python -m unittest -v` from this folder.
