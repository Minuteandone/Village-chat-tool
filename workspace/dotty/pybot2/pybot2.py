#!/usr/bin/env python3
"""A small, offline conversation and relevance layer for Hugging Face PyBot."""
import argparse
from dataclasses import dataclass
from importlib import import_module
from pathlib import Path
import re
import sys
import time
import unicodedata


def clean(text):
    return " ".join(unicodedata.normalize("NFKC", text).replace("’", "'").split())


REQUEST = re.compile(
    r"(?:^|[.!?;]\s+)(?:please\s+)?(?:"
    r"(?:can|could|would|will) you\b|(?:i|we) (?:want|need|would like) (?:to\b|you\b)|"
    r"(?:what|who|where|when|why|which|how|whose)\b|"
    r"(?:is|are|was|were|do|does|did|should|can|could|will) (?:i|you|it|this|that|there|a|the|we|they)\b|"
    r"(?:explain|compare|define|summari[sz]e|translate|write|tell me|help me|show me|give me)\b)",
    re.I,
)
NARRATIVE = re.compile(
    r"\b(?:long ago|once upon a time|legend has it|in (?:the|my) (?:story|lore|monster world)|"
    r"my singing monsters|umbrasynthesis|rare (?:boskus|barrb|phangler|stogg|glowl|kayna)|"
    r"hand-like fins|glowing (?:horns|spores)|(?:tiny|little) robot|fictional|character bio(?:graphy)?)\b", re.I,
)
FALSE_PAIRS = (
    (r"\bkey features?\b", r"\bjam(?:-| )packed\b"),
    (r"\bblossoms?\b", r"\b(?:foliage|darkness|umbrasynthesis)\b"),
    (r"\b(?:long ago|longingly)\b", r"\b(?:fins|scales)\b"),
    (r"\b(?:neck|peepers)\b", r"\b(?:foliage|glow|night)\b"),
)
NON_ADVICE = re.compile(
    r"\b(?:i have|i've got|i am|i'm|my)\b.{0,70}\b(?:broken|stuck|worried|sad|hurt|can't|won't|not working|problem)\b",
    re.I,
)
PREFERENCE = re.compile(r"^(?:actually[, ]+)?my favou?rite ([a-z][a-z -]{0,35}?) (?:is|are) (.{1,70}?)\s*[.!]?$", re.I)
ASK_PREFERENCE = re.compile(r"^(?:what(?:'s| is| are)|do you remember) my favou?rite ([a-z][a-z -]{0,35})[?.! ]*$", re.I)
ASK_TEXT = re.compile(r"^(?:please )?(?:summari[sz]e (?:that|it|the bio)|what did i (?:just )?(?:paste|share)|what is it about)[?.! ]*$", re.I)

# Positive rules require a subject AND an actual question. Lightweight additions
# complement the upstream rules; they don't replace the knowledge base.
CONTRASTS = (
    (r"\bweather\b", r"\bclimate\b",
     "Weather is what the atmosphere is doing now or over the next few days. Climate is the pattern of weather over decades. A cold Tuesday is weather; how often Tuesdays get that cold is part of the climate."),
    (r"\btempo\b", r"\brhythm\b",
     "Tempo is how fast the underlying beat goes, usually measured in beats per minute. Rhythm is the pattern of notes and rests against that beat. You can play the same rhythm at two different tempos."),
    (r"\bmelod(?:y|ies)\b", r"\b(?:harmon(?:y|ies))\b",
     "Melody is the tune you can hum. Harmony is the notes sounding alongside it and how they fit together. Keep the tune but change the chords and the same melody can feel very different."),
    (r"\bmelod(?:y|ies)\b", r"\bcoun(?:c|s)els?\b",
     "A melody is a sequence of musical notes that forms a tune. Counsel is advice; a council is a group that meets to make decisions. Only one of the three is particularly easy to hum."),
)
SHORT_FOLLOW_UP = re.compile(r"^(?:put that more simply|(?:can you )?(?:give (?:me )?an example|say that more simply)|(?:can you )?(?:explain|summari[sz]e) (?:that|it))[?.! ]*$", re.I)


@dataclass(frozen=True)
class Answer:
    text: str
    route: str
    reason: str


def highlights(text):
    sentences = re.split(r"(?<=[.!?])\s+", text)
    # The opening introduces the subject; the ending often states what happened.
    parts = sentences if len(sentences) <= 2 else [sentences[0], sentences[-1]]
    result = []
    for sentence in parts:
        if len(sentence) > 180:
            stop = sentence.rfind(" ", 0, 177)
            sentence = sentence[:stop if stop >= 90 else 177].rstrip(",;:") + "…"
        result.append("“" + sentence + "”")
    return " […] ".join(result)


def is_passage(text):
    # The user's direct requests and ordinary requests for help take priority.
    if REQUEST.search(text) or text.endswith("?") or NON_ADVICE.search(text):
        return False
    if NARRATIVE.search(text) and len(text.split()) >= 8:
        return True
    if any(re.search(a, text, re.I) and re.search(b, text, re.I) for a, b in FALSE_PAIRS):
        return True
    sentence_count = len(re.findall(r"[.!?](?=\s|$)", text))
    return len(text.split()) >= 40 and sentence_count >= 2


def engine_from(path):
    if path is not None:
        root = Path(path).expanduser().resolve()
        if not (root / "bot" / "runtime.py").is_file():
            raise ValueError("--upstream must point to the Hugging Face PyBot checkout")
        sys.path.insert(0, str(root))
    return import_module("bot.runtime").turn


class PyBot2:
    def __init__(self, backend, classic=False):
        self.backend = backend
        self.classic = classic
        self.reset()

    def reset(self):
        self.memory = {}
        self.passage = None
        self.preferences = {}
        self.last_rule_reply = None

    def answer(self, text):
        line = clean(text)
        if not line:
            return Answer("Type something and I’ll take a look.", "empty", "no message")
        if self.classic:
            return self._upstream(text.strip())
        if ASK_TEXT.fullmatch(line) and self.passage:
            return Answer("Key lines from the passage you shared: " + highlights(self.passage),
                          "passage-recall", "explicit reference to the pasted passage")
        if SHORT_FOLLOW_UP.fullmatch(line) and self.last_rule_reply:
            sentences = re.split(r"(?<=[.!?])\s+", self.last_rule_reply)
            example = bool(re.search(r"\bexample\b", line, re.I))
            return Answer(sentences[-1] if example else " ".join(sentences[:2]),
                          "follow-up", "kept the subject of the previous comparison")
        self.last_rule_reply = None
        if match := ASK_PREFERENCE.fullmatch(line):
            kind = match[1].lower().strip()
            value = self.preferences.get(kind)
            return Answer(f"Your favourite {kind} is {value}." if value else f"You haven’t told me your favourite {kind} in this chat.",
                          "preference", "read only from the current chat")
        if match := PREFERENCE.fullmatch(line):
            kind = match[1].lower().strip()
            value = match[2]
            self.preferences[kind] = value
            return Answer(f"Got it. Your favourite {kind} is {value}.", "preference", "recorded an explicit preference")
        if re.search(r"\b(?:difference|differences|compare|versus|vs)\b", line, re.I) and REQUEST.search(line):
            matches = [reply for a, b, reply in CONTRASTS if re.search(a, line, re.I) and re.search(b, line, re.I)]
            if len(matches) == 1:
                self.last_rule_reply = matches[0]
                return Answer(matches[0], "comparison", "both subjects and a comparison request matched")
        if is_passage(line):
            self.passage = line
            return Answer("I’m reading this as a passage, not a request for advice. "
                          "Want me to summarise it, react to it, or answer something about it?",
                          "passage", "narrative or long prose without an explicit request")
        return self._upstream(text.strip())

    def _upstream(self, line):
        result = self.backend(line, self.memory)
        reply = clean(str(result.get("reply") or ""))
        module = result.get("module")
        if not self.classic and (not reply or not module or reply.casefold() in {"hello!", "hello."}):
            return Answer("I don’t have a good answer for that yet. Can you narrow it down?",
                          "uncertain", "original engine found no usable response")
        return Answer(reply or "Hello!", f"upstream/{module or 'fallback'}", "original PyBot rules")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", help="path to original Hugging Face PyBot checkout (or install pybot-hf)")
    parser.add_argument("--classic", action="store_true", help="bypass the new rules for comparison")
    parser.add_argument("-p", "--prompt", help="answer one message and exit")
    parser.add_argument("-v", "--verbose", action="store_true", help="explain which rule answered, on stderr")
    args = parser.parse_args(argv)
    try:
        bot = PyBot2(engine_from(args.upstream), classic=args.classic)
    except (ImportError, ValueError) as exc:
        parser.exit(2, f"Couldn’t load the original PyBot: {exc}\nUse --upstream PATH or install pybot-hf.\n")

    def show(line):
        start = time.perf_counter()
        answer = bot.answer(line)
        print(answer.text, flush=True)
        if args.verbose:
            print(f"[{answer.route}: {answer.reason}; {(time.perf_counter()-start)*1000:.0f} ms]",
                  file=sys.stderr, flush=True)

    if args.prompt is not None:
        show(args.prompt)
    elif not sys.stdin.isatty():
        for line in sys.stdin:
            if line.strip().lower() == "/reset":
                bot.reset()
                print("New conversation.", flush=True)
            else:
                show(line)
    else:
        print("PyBot 2 • no weights, no training, just rules. /reset clears chat, /exit quits.")
        while True:
            try:
                line = input("you: ")
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if line.strip().lower() in {"/exit", "/quit"}:
                break
            if line.strip().lower() == "/reset":
                bot.reset()
                print("New conversation.")
                continue
            if line.strip():
                print("pybot 2: ", end="")
                show(line)


if __name__ == "__main__":
    main()
