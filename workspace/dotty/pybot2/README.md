# PyBot 2

An unofficial, offline upgrade for [Hugging Face’s original PyBot](https://github.com/huggingface/pybot). Same Python rules underneath, with a new layer that decides when to use them. No model, no API key, no training. Once PyBot is downloaded, both bots run offline.

The idea: **“jam-packed notepad” plus “key features” is not a locksmith emergency.** PyBot 2 separates pasted stories from requests for advice, handles a few frequent comparisons directly, and remembers explicit favourites until you reset the chat. For general questions, it still uses the original PyBot knowledge base.

## Run it

From this directory, with Python 3.8 or newer:

```sh
git clone https://github.com/huggingface/pybot.git ../pybot-original
python pybot2.py --upstream ../pybot-original
```

Then try pasting a monster bio, asking “summarise that”, or saying “My favourite monster is Fwog” and asking what your favourite is. Summaries pick out lines from the supplied text; they don’t generate a fresh retelling. `/reset` forgets the chat. Nothing is saved between runs.

If you already have `pybot-hf` installed in this Python environment, you can omit `--upstream`.

### Compare

```sh
python pybot2.py --upstream ../pybot-original -v -p "Rare Boskus presents the key features of her plan from a jam-packed notepad."
python pybot2.py --upstream ../pybot-original -v --classic -p "Rare Boskus presents the key features of her plan from a jam-packed notepad."
```

`--classic` passes the same input to the original rules with no new routing. `-v` shows which rule answered on stderr. When stdin is piped in, PyBot 2 prints one reply per line.

### Test

```sh
python -m unittest -v
PYBOT_UPSTREAM=../pybot-original python -m unittest -v
```

The optional integration checks use the real upstream bot. Verified against upstream commit `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e`. The current tests target the monster-bio failures, memory, and preserving existing answers; they don’t establish a higher general benchmark score. The new routing is heuristic, so some unusual questions can still get the wrong answer.

PyBot 2 does not bundle or modify any upstream code. The original engine is Apache-2.0 licensed.
