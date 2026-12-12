#!/usr/bin/env python3
"""PyBot 2: an independent, offline, rule-based chatbot."""
import argparse
import ast
from dataclasses import asdict, dataclass
from fractions import Fraction
import json
import operator
from pathlib import Path
import re
import sys
import unicodedata


def normalized(text):
    return " ".join(unicodedata.normalize("NFKC", text).replace("’", "'").casefold().split())


def contains(text, phrase):
    return bool(re.search(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", text))


def topic_key(text):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9' -]", " ", normalized(text))).strip()


@dataclass(frozen=True)
class Reply:
    text: str
    route: str
    topic: str = ""


LIBRARY_PATH = Path(__file__).with_name("knowledge.json")


def load_library(path=LIBRARY_PATH):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


QUESTION = r"(?:(?:can|could|would|will) you\s+(?:please\s+)?)?"
REQUEST = re.compile(
    r"^(?:hey[!,]?\s+)?(?:please\s+)?" + QUESTION +
    r"(?:(?:what|why|when|where|who|which|how)\b|(?:is|are|was|were|"
    r"do|does|did|should|can|could)\s+(?:the|it|this|that|there|i|a|you|we|they|[a-z]+s)\b|"
    r"(?:define|explain|compare|tell me|give me|show me|summari[sz]e|write|translate|calculate|convert)\b)"
)
COMPARE = re.compile(r"\b(?:differ(?:s|ent|ence|ences)?|compare|versus|vs|"
                     r"(?:are|is) (?:they|it|those|these) the same|"
                     r"like [a-z]+ (?:do|does))\b")
PAIR_PREFIX = re.compile(
    r"^(?:please )?" + QUESTION +
    r"(?:(?:what(?:'s| is) )?the difference between |(?:compare|contrast) )"
)
PAIR_JOIN = re.compile(r" (?:versus|vs\.?|and|with|to) ")
VS_JOIN = re.compile(r" (?:versus|vs\.?) ")


def comparison_pair(text):
    text = text.rstrip("?.! ")
    prefix = PAIR_PREFIX.match(text)
    if prefix:
        parts = PAIR_JOIN.split(text[prefix.end():])
    else:
        parts = VS_JOIN.split(text)
    if len(parts) != 2 or not all(re.fullmatch(r"[a-z0-9' -]{1,60}", p) for p in parts):
        return None
    return tuple(re.sub(r"^(?:a|an|the) ", "", side) for side in parts)


EXTERNAL_REQUEST = re.compile(
    r"^(?:please\s+)?" + QUESTION +
    r"(?:(?:remind me (?:on|at|tomorrow|next|later|to)\b)|"
    r"(?:(?:generate|render|create|make|build) (?:me )?(?:a |an )?(?:3d model|video|image|picture|audio)\b))"
)
FACT_OUT_OF_SCOPE = re.compile(
    r"\b(?:exact|official|canonical)\s+(?:height|weight|length|age|date)\b|"
    r"\b(?:newest|latest|current)\s+(?:software\s+)?version\b|\bhow (?:tall|heavy) (?:is|are|was|were)\b"
)
PREFERENCE = re.compile(r"^(?:(?:actually|now)[,\s]+)?my favou?rite ([a-z][a-z -]{0,35}?) (?:is|are) (.{1,100}?)[.!]?$", re.I)
ASK_PREFERENCE = re.compile(r"^(?:what(?:'s| is| are)|do you remember) my favou?rite ([a-z][a-z -]{0,35})[?.! ]*$")
REMEMBER = re.compile(r"^(?:please )?(?:remember(?: that)?|note(?: that)?)\s+([^=?.!,]{1,45}?)\s*(?:=| is | are )\s*(.{1,180}?)[.!]?$", re.I)
RECALL = re.compile(r"^(?:what did i (?:say|tell you) about|what do you remember about|recall) (.{1,45}?)[?.! ]*$")
SUMMARY = re.compile(
    r"^(?:please )?" + QUESTION +
    r"(?:summari[sz]e (?:it|that|the (?:story|passage|bio|text))|"
    r"sum (?:it|that|the (?:story|passage|bio|text)) up|what is (?:it|the passage) about)[?.! ]*$"
)
CORRECTION = re.compile(
    r"^(?:no|actually),? i (?:mean|meant) (?!to\b|that\b|not\b)"
    r"([a-z0-9][a-z0-9' -]{0,69})[?.!]*$"
)
NARRATIVE = re.compile(r"\b(?:long ago|once upon a time|legend has it|in the monster world|"
                       r"rare (?:boskus|barrb|phangler|stogg)|hand-like fins|umbrasynthesis|tiny robot)\b")
RELEASE_SUBJECT = re.compile(r"\b(?:next|upcoming|future)\b.{0,100}\b(?:release|update|episode|version|patch|season|game|expansion|film|album|launch)\b")
RELEASE_TIMING = re.compile(r"\b(?:when|release date|launch date|out yet|released yet|come out|coming out|release schedule)\b")
NARRATED_ACTION = (r"\b(?:i|we|he|she|they)\s+(?:found|saw|watched|visited|went|walked|heard|made|"
                   r"met|spotted|took|collected|drew|opened)\b")
STORY_START = re.compile(
    r"^(?:today|yesterday|last (?:night|week|summer|winter|year)|one (?:day|morning|night))"
    r"[, ]+" + NARRATED_ACTION
)
UNTIMED_STORY_START = re.compile("^" + NARRATED_ACTION)
PAST_EVENT = re.compile(r"\b(?:[a-z]{3,}ed|came|went|fell|ran|took|saw|stood|sat|left)\b")
MENTION_SCOPE = re.compile(
    r"^(?:please )?(?:(?:what|why|how|when|where|is|does)\b(?:\s+[a-z]+){0,3}\s+|"
    r"(?:define|explain|tell me about)\s+)(?:the\s+)?"
    r"(?:word|term|phrase|expression|idiom|saying)\s+"
    r"(?:['‘](.{1,100}?)'(?!\w)|[\"“](.{1,100}?)[\"”])"
)

PROBLEM = re.compile(
    r"\b(?:broke|broken|cracked|dropped|leak(?:s|ing)?|smells? burnt|smoking|"
    r"not working|stopped working|won't (?:start|turn on|open)|can't (?:open|start|find))\b"
)

BARE_MATH = re.compile(r"[\d\s.+*/()%^-]{1,100}")
MATH_PREFIX = re.compile(r"^(?:calculate|compute|solve|what(?:'s| is))\s+")
DECIMAL = r"[+-]?(?:\d{1,12}(?:\.\d{1,12})?|\.\d{1,12})"
PERCENT_OF = re.compile(rf"({DECIMAL})\s*(?:%|percent|per cent)\s+of\s+({DECIMAL})")
PERCENT_DECIMAL = re.compile(
    rf"(?:convert\s+)?({DECIMAL})\s*(?:%|percent|per cent)"
    r"(?:\s+(?:as|to)\s+(?:a\s+)?decimal)?"
)
MULTI_HEADER = re.compile(r"^(?:(?:i have )?(?:two|three|four|[234]) (?:separate )?questions)\s*:\s*", re.I)
MULTI_BREAK = re.compile(r"(?:\?\s+(?:and\s+)?|,\s+(?:and\s+)?)((?:what|why|how|when|where|who|which)\s+)", re.I)
QUOTED_TEXT = re.compile(r'''"[^"\n]*"|“[^”\n]*”|‘[^’\n]*’|(?<!\w)'[^'\n]*'(?!\w)''')
FOLLOW = {
    "example": QUESTION + r"(?:give (?:me )?an example|example)(?: of (?:that|it))?",
    "short": QUESTION + r"(?:say (?:it|that) more simply|simpler|shorter|in plain english|tldr|tl;dr)",
    "why": r"(?:why(?: is that| does that happen| does it happen)?|how come)",
    "steps": r"(?:how do i (?:do|fix|make) (?:it|that)|(?:show|give) me the steps|how does it work)",
}


MAX_QUESTION_BATCH = 4
ANSWER_NUMBER = r"(?:(?:the )?(first|second|third|fourth)(?: one| answer)?|(?:answer|number) ([0-9]{1,2}))"
NUMBERED_FOLLOW = {
    facet: re.compile(r"(?:please )?" + prefix + ANSWER_NUMBER + r"[?.! ]*")
    for facet, prefix in {
        "example": QUESTION + r"(?:give (?:me )?an example|example) of ",
        "short": QUESTION + r"(?:simplify|shorten|rephrase) ",
        "why": r"(?:why (?:is that true )?for|how come for) ",
    }.items()
}
ORDINAL_INDEX = {"first": 0, "second": 1, "third": 2, "fourth": 3}
CHOICE_NUMBER = re.compile(ANSWER_NUMBER + r"|([0-9]{1,2})")


def choice_index(text):
    match = CHOICE_NUMBER.fullmatch(text)
    if not match:
        return None
    ordinal, numbered, bare = match.groups()
    return ORDINAL_INDEX[ordinal] if ordinal else int(numbered or bare) - 1


def choice_matches(text, numbered):
    name = re.sub(r"^the ", "", re.sub(r" one$", "", text)).strip()
    choices = []
    for index, entry in enumerate(numbered):
        if entry is None:
            continue
        labels = {normalized(entry["label"])}
        if len(entry["groups"]) == 1:
            labels.update(entry["groups"][0])
        if name in labels:
            choices.append(index)
    return choices


def facet_for(prompt, entry):
    if re.search(r"\b(?:why|how come)\b", prompt):
        return entry.get("why", entry["answer"])
    if re.search(r"\b(?:example|examples)\b", prompt):
        return entry.get("example", entry["answer"])
    if re.search(r"\b(?:how (?:do|can|should) i|steps|recipe)\b", prompt):
        return entry.get("steps", entry["answer"])
    return entry["answer"]


# Only repair a single adjacent-letter swap in a known topic word. Short aliases
# such as MIDI or Fwog are too easy to confuse with unrelated words.
KNOWN_WORD = re.compile(r"[a-z]{5,24}")
REPAIR_WORD = re.compile(r"(?<![\w'/-])[a-z]{5,24}(?![\w'/-])")


def knowledge_matches(text, library, direct, comparison):
    bare = text.rstrip("?! .")
    valid = []
    for entry in library:
        groups = entry["groups"]
        exact = any(bare == alias for group in groups for alias in group)
        if not (direct or exact or (comparison and len(groups) > 1)):
            continue
        hits = [max((len(alias.split()) for alias in group if contains(text, alias)), default=0)
                for group in groups]
        if not all(hits) or (entry.get("comparison") and not comparison):
            continue
        score = 10 * len(groups) + sum(hits) + (2 if comparison and entry.get("comparison") else 0)
        valid.append((score, entry))
    return valid


def anchored_repair(text, library, alias_words, comparison):
    if len(text.split()) > 30:
        return None
    anchors = [entry for entry in library if len(entry["groups"]) > 1 and
               any(contains(text, alias) for group in entry["groups"] for alias in group)]
    if not anchors:
        return None
    choices = {}
    for m in REPAIR_WORD.finditer(text):
        word = m[0]
        if word in alias_words:
            continue
        for i in range(len(word)-1):
            guess = word[:i] + word[i+1] + word[i] + word[i+2:]
            if guess not in alias_words:
                continue
            repaired = text[:m.start()] + guess + text[m.end():]
            for _, entry in knowledge_matches(repaired, anchors, True, comparison):
                choices[(entry["id"], m.start(), guess)] = (entry, word, guess)
                if len(choices) > 1:
                    return None
    return next(iter(choices.values())) if choices else None


class Bot:
    def __init__(self, library=None):
        self.library = load_library() if library is None else library
        self.alias_words = {alias for entry in self.library for group in entry["groups"]
                            for alias in group if KNOWN_WORD.fullmatch(alias)}
        self.reset()

    def reset(self):
        self.favourites = {}
        self.notes = {}
        self.context = None
        self.numbered_context = ()
        # The last requested facet of the numbered group, pending or answered.
        self.numbered_facet = None
        self.passage = ""

    @staticmethod
    def _remember(mapping, key, value):
        if key in mapping:
            del mapping[key]
        mapping[key] = value
        if len(mapping) > 50:
            del mapping[next(iter(mapping))]

    def _choose_numbered(self, numbered, index, facet, previous_facet):
        self.numbered_context = numbered
        self.numbered_facet = previous_facet
        if not 0 <= index < len(numbered):
            return Reply("Which answer did you mean? I don’t have that numbered answer in context.", "clarify")
        entry = numbered[index]
        if entry is None:
            return Reply("That answer didn’t establish a topic I can follow up on.", "clarify")
        self.context = entry
        self.numbered_facet = facet
        return follow_answer(entry, facet)

    def answer(self, message, *, _allow_multi=True):
        if len(message) > 12000:
            return Reply("That’s a long one. Send me up to 12,000 characters at a time.", "limit")
        raw = " ".join(message.strip().split())
        text = normalized(raw)
        if text in {"/reset", "/forget"}:
            self.reset()
            return Reply("New chat. I’ve cleared my memory.", "reset")
        if not text:
            return Reply("Type a question or paste a passage.", "empty")

        numbered, previous_facet = self.numbered_context, self.numbered_facet
        self.numbered_context = ()
        self.numbered_facet = None
        for facet, pattern in NUMBERED_FOLLOW.items():
            m = pattern.fullmatch(text)
            if not m:
                continue
            index = ORDINAL_INDEX[m[1]] if m[1] else int(m[2]) - 1
            return self._choose_numbered(numbered, index, facet, previous_facet)

        correction = CORRECTION.fullmatch(text)
        if previous_facet and numbered and (self.context is None or correction):
            selection = correction[1] if correction else text.rstrip("?.! ")
            index = choice_index(selection)
            if index is not None:
                return self._choose_numbered(numbered, index, previous_facet, previous_facet)
            choices = choice_matches(selection, numbered)
            if len(choices) == 1:
                return self._choose_numbered(numbered, choices[0], previous_facet, previous_facet)
            if choices:
                self.numbered_context = numbered
                self.numbered_facet = previous_facet
                self.context = None  # Wait for an unambiguous numbered choice.
                return Reply("More than one answer uses that name. Pick an answer number.", "clarify")

        if _allow_multi and not text.startswith(("bio:", "summarise:", "summarize:")):
            questions = separate_questions(raw)
            if len(questions) > MAX_QUESTION_BATCH:
                self.context = None
                return Reply("I can answer up to four questions at once. Send a smaller batch.", "clarify")
            if questions:
                answers, referents = [], []
                for question in questions:
                    reply = self.answer(question, _allow_multi=False)
                    answers.append(reply)
                    referents.append(self.context if reply.route in {"knowledge", "follow-up"} else None)
                self.numbered_context = tuple(referents)
                self.context = None  # A bare follow-up does not identify which answer it means.
                return Reply(" ".join(f"{i}. {reply.text}" for i, reply in enumerate(answers, 1)), "multi")

        if m := ASK_PREFERENCE.fullmatch(text):
            key = topic_key(m[1])
            value = self.favourites.get(key)
            return Reply(f"You told me your favourite {key} is {value}." if value
                         else f"You haven’t told me your favourite {key} in this chat.", "memory", key)
        if m := PREFERENCE.fullmatch(raw):
            key = topic_key(m[1])
            self._remember(self.favourites, key, m[2])
            return Reply(f"Got it. Your favourite {key} is {m[2]}.", "memory", key)
        if m := RECALL.fullmatch(text):
            key = topic_key(m[1])
            return Reply("You told me: " + self.notes[key] if key in self.notes
                         else f"I don’t have a note about {key} in this chat.", "memory", key)
        if m := REMEMBER.fullmatch(raw):
            key = topic_key(m[1])
            if key:
                self._remember(self.notes, key, m[2])
                return Reply(f"I’ll remember that {key} is {m[2]} for this chat.", "memory", key)

        if SUMMARY.fullmatch(text):
            return (Reply(summarize(self.passage), "summary") if self.passage
                    else Reply("Paste the text you want me to summarise first.", "clarify"))
        if text.startswith(("summarise:", "summarize:")):
            self.passage = raw.split(":", 1)[1].strip()
            self.context = None
            return Reply(summarize(self.passage), "summary")
        if re.fullmatch(r"(?:hi|hey|hello|hiya|yo|good (?:morning|evening))(?: pybot(?: 2)?)?[!. ]*", text):
            return Reply("Hi! Ask me something, or paste a passage and tell me what you want to do with it.", "chat")
        if re.fullmatch(r"(?:what can you do|help|/help)[?.! ]*", text):
            return Reply("I can explain topics I know, compare terms, remember chat preferences, summarise pasted text, and do arithmetic or unit conversions.", "chat")
        if re.fullmatch(r"(?:thanks|thank you|cheers)(?: pybot)?[!. ]*", text):
            self.numbered_context = numbered
            self.numbered_facet = previous_facet
            return Reply("You’re welcome.", "chat")
        if re.fullmatch(r"(?:tell me (?:a|another) joke|(?:say|tell me) something funny)[?.! ]*", text):
            return Reply("Why did the drum bring a map? It kept losing the beat.", "chat")

        for facet, pattern in FOLLOW.items():
            if re.fullmatch(pattern + r"[?.! ]*", text):
                self.numbered_context = numbered
                if not self.context:
                    options = [f"{i}. {entry['label']}" for i, entry in enumerate(numbered, 1) if entry]
                    if options:
                        self.numbered_facet = facet
                        return Reply("Which topic did you mean? " + " or ".join(options) + "?", "clarify")
                    return Reply("Which topic did you mean?", "clarify")
                if numbered:
                    self.numbered_facet = facet
                return follow_answer(self.context, facet)

        self.context = None
        conversion = convert(text)
        if conversion:
            return Reply(conversion, "conversion")
        expression = MATH_PREFIX.sub("", text.rstrip("?!").strip())
        if m := PERCENT_OF.fullmatch(expression.rstrip(".")):
            return Reply(number(Fraction(m[1]) * Fraction(m[2]) / 100), "calculation")
        if m := PERCENT_DECIMAL.fullmatch(expression.rstrip(".")):
            return Reply(number(Fraction(m[1]) / 100), "calculation")
        if BARE_MATH.fullmatch(expression) and any(c.isdigit() for c in expression):
            try:
                return Reply(number(arithmetic(expression)), "calculation")
            except ZeroDivisionError:
                return Reply("You can’t divide by zero.", "calculation")
            except (SyntaxError, ValueError, OverflowError):
                if normalized(expression) != text or re.search(r"[+*/%^]", expression):
                    return Reply("I couldn’t parse that as arithmetic. Try something like (7 + 5) * 3.", "clarify")

        chunks = sentences(text)
        direct = bool(correction or text.endswith("?") or any(REQUEST.match(part) for part in chunks))
        if any(EXTERNAL_REQUEST.match(part) for part in chunks):
            return Reply("I don’t know how to do that here. I can’t set reminders or create media in this offline chat.", "unknown")
        if direct and FACT_OUT_OF_SCOPE.search(text):
            return Reply("I don’t know that specific fact. My offline knowledge base doesn’t have it.", "unknown")
        if direct and RELEASE_SUBJECT.search(text) and RELEASE_TIMING.search(text):
            return Reply("I don’t know the release timing. My knowledge is offline and doesn’t track current announcements.", "unknown")

        short_story = len(chunks) >= 2 and not PROBLEM.search(text) and (
            STORY_START.match(text) or (len(text.split()) >= 9 and
                UNTIMED_STORY_START.match(text) and PAST_EVENT.search(chunks[1]))
        )
        if text.startswith("bio:") or (
            not direct and (short_story or (len(text.split()) >= 9 and NARRATIVE.search(text))
                            or (len(text.split()) >= 28 and not PROBLEM.search(text)))
        ):
            self.passage = raw.split(":", 1)[1].strip() if text.startswith("bio:") else raw
            return Reply("That reads like a passage, not a request for advice. Say “summarise that” to pull out its main points.",
                         "passage")

        # In a question explicitly about a quoted phrase, match the phrase
        # itself rather than incidental topic words elsewhere in the question.
        mentioned = MENTION_SCOPE.match(text) if direct else None
        lookup = (mentioned[1] or mentioned[2]) if mentioned else text
        pair = comparison_pair(lookup) if not (correction or mentioned) else None
        comparison = bool(pair or COMPARE.search(lookup))
        if pair:
            direct = True
        if correction:
            # A correction names a replacement, not a new question whose
            # incidental words should trigger an unrelated topic.
            replacement = re.sub(r"^(?:a|an|the) ", "", correction[1].strip())
            valid = [(0, entry) for entry in self.library if not entry.get("comparison") and
                     any(replacement in group for group in entry["groups"])]
        else:
            valid = knowledge_matches(lookup, self.library, direct, comparison)

        if pair:
            # A definition on its own is not a comparison. Prefer a written
            # comparison, otherwise look up the two sides independently.
            valid = [(score, entry) for score, entry in valid if entry.get("comparison")]
            if not valid:
                repaired = anchored_repair(lookup, self.library, self.alias_words, True)
                if repaired and repaired[0].get("comparison"):
                    self.context, typo, guess = repaired
                    return Reply(f"I read “{typo}” as “{guess}”. " + facet_for(text, self.context),
                                 "knowledge", self.context["id"])
                return partial_comparison(pair, self.library)

        if valid:
            highest = max(score for score, _ in valid)
            winners = [entry for score, entry in valid if score == highest]
            if len(winners) == 1:
                self.context = winners[0]
                return Reply(facet_for(text, self.context), "knowledge", self.context["id"])
            names = [entry["label"] for entry in winners[:3]]
            return Reply("Which did you mean: " + " or ".join(names) + "?", "clarify")

        if direct:
            repair = None if correction else anchored_repair(lookup, self.library, self.alias_words, comparison)
            if repair:
                self.context, typo, guess = repair
                return Reply(f"I read “{typo}” as “{guess}”. " + facet_for(text, self.context),
                             "knowledge", self.context["id"])
            return Reply("I don’t know enough about that one yet. I can still work with text you paste, or try a more specific question.", "unknown")
        return Reply("Do you want me to answer a question about that, or just take it as context?", "clarify")


def partial_comparison(pair, library):
    standalone = [entry for entry in library
                  if not entry.get("comparison") and len(entry["groups"]) == 1]
    known = []
    for side in pair:
        hits = [entry for entry in standalone if side in entry["groups"][0]]
        known.append(hits[0] if len(hits) == 1 else None)
    left, right = known
    if left and right and left["id"] == right["id"]:
        return Reply("Both names match the same entry in my library: " + left["answer"], "comparison")
    if left and right:
        return Reply("I don’t have a written comparison, but here are the two definitions: "
                     + left["answer"] + " " + right["answer"], "comparison")
    if left or right:
        entry = left or right
        missing = pair[1] if left else pair[0]
        return Reply(f"I don’t know enough about “{missing}” to compare them. "
                     + entry["answer"], "unknown")
    return Reply("I don’t know enough about those two terms to compare them.", "unknown")


def follow_answer(entry, facet):
    answer = entry.get(facet)
    if not answer and facet == "short":
        answer = sentences(entry["answer"])[0]
    label = "example" if facet == "example" else "explanation"
    return Reply(answer or f"I don’t have a separate {label} for that yet.",
                 "follow-up", entry["id"])


def separate_questions(text):
    text = MULTI_HEADER.sub("", text, count=1)
    candidates = list(MULTI_BREAK.finditer(text))
    # Larger batches require explicit question marks; commas alone may
    # separate clauses of one question. Leave quoted question marks alone.
    if candidates:
        quoted = [m.span() for m in QUOTED_TEXT.finditer(text)]
        candidates = [m for m in candidates if not any(a < m.start() < b for a, b in quoted)]
    if len(candidates) > 1 and any(text[m.start()] != "?" for m in candidates):
        return ()
    if not candidates:
        return ()
    starts = [0] + [m.start(1) for m in candidates]
    ends = [m.start() + (text[m.start()] == "?") for m in candidates] + [len(text)]
    parts = tuple(text[start:end].strip() for start, end in zip(starts, ends))
    if not all(REQUEST.match(normalized(part)) for part in parts):
        return ()
    return parts


SENTENCE_END = re.compile(r"(?<=[.!?])\s+")
STOP = set("the a an to of and or in is it as for was had has he she they with their that by from this its on be are about at".split())


def sentences(text):
    return [s.strip() for s in SENTENCE_END.split(text.strip()) if s.strip()]


def summarize(text):
    parts = sentences(text)
    if not parts:
        return "I don’t have any text to summarise yet."
    if len(parts) <= 2:
        selected = parts
    else:
        words = [set(re.findall(r"[a-z]{3,}", normalized(p))) - STOP for p in parts]
        counts = {w: sum(w in sentence for sentence in words) for w in set().union(*words)}
        weights = [sum(counts[w] - 1 for w in sentence) / max(1, len(sentence)) for sentence in words]
        other = max(range(1, len(parts)), key=lambda i: (weights[i], i))
        selected = [parts[0], parts[other]]
    return "Key lines: " + " […] ".join(f"“{part[:280].rstrip() + ('…' if len(part) > 280 else '')}”" for part in selected)


OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.Mod: operator.mod, ast.Pow: operator.pow}


def arithmetic(expr):
    if not BARE_MATH.fullmatch(expr):
        raise ValueError("not a math expression")
    source = expr.replace("^", "**").strip()
    tree = ast.parse(source, mode="eval")
    if sum(1 for _ in ast.walk(tree)) > 64:
        raise ValueError("too complex")

    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            # AST float values already lose digits; read the original token.
            x = Fraction(ast.get_source_segment(source, node))
        elif isinstance(node, ast.UnaryOp) and type(node.op) in (ast.UAdd, ast.USub):
            value = visit(node.operand)
            x = -value if isinstance(node.op, ast.USub) else value
        elif isinstance(node, ast.BinOp) and type(node.op) in OPS:
            l, r = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Pow) and (r.denominator != 1 or abs(r) > 20):
                raise ValueError("exponent out of range")
            x = OPS[type(node.op)](l, r)
        else:
            raise ValueError("unsupported operation")
        if x.numerator.bit_length() > 512 or x.denominator.bit_length() > 512:
            raise OverflowError("result too large")
        return x
    return visit(tree.body)


def number(x):
    return str(x.numerator) if x.denominator == 1 else f"{float(x):.10g}"


UNITS = {}
for dimension, name, factor, aliases in (
    ("length", "km", "1000", ("kilometer", "kilometers", "kilometre", "kilometres")),
    ("length", "m", "1", ("meter", "meters", "metre", "metres")),
    ("length", "cm", ".01", ("centimeter", "centimeters", "centimetre", "centimetres")),
    ("length", "mm", ".001", ("millimeter", "millimeters", "millimetre", "millimetres")),
    ("length", "mi", "1609.344", ("mile", "miles")),
    ("length", "ft", ".3048", ("foot", "feet")),
    ("length", "in", ".0254", ("inch", "inches")),
    ("mass", "kg", "1", ("kilogram", "kilograms")),
    ("mass", "g", ".001", ("gram", "grams")),
    ("mass", "lb", ".45359237", ("lbs", "pound", "pounds")),
    ("time", "h", "3600", ("hour", "hours", "hr")),
    ("time", "min", "60", ("minute", "minutes")),
    ("time", "s", "1", ("second", "seconds", "sec")),
    ("temp", "°C", "1", ("c", "°c", "celsius")),
    ("temp", "°F", "1", ("f", "°f", "fahrenheit")),
):
    for alias in (name.casefold(), *aliases):
        UNITS[alias] = dimension, name, Fraction(factor)


DIRECT_CONVERSION = re.compile(
    rf"(?:(?:convert|what is|what's)\s+)?(?P<amount>{DECIMAL})"
    r"\s*(?P<source>[a-z°]+)\s+(?:to|in|into)\s+(?P<target>[a-z°]+)[?.! ]*"
)
COUNT_CONVERSION = re.compile(
    r"how many\s+(?P<target>[a-z°]+)\s+"
    r"(?:(?:(?:are|is)(?:\s+there)?\s+)?in|is)\s+"
    rf"(?P<amount>{DECIMAL})\s*(?P<source>[a-z°]+)[?.! ]*"
)


def convert(text):
    match = DIRECT_CONVERSION.fullmatch(text) or COUNT_CONVERSION.fullmatch(text)
    if not match:
        return None
    a, b = UNITS.get(match["source"]), UNITS.get(match["target"])
    if a is None or b is None:
        return None
    if a[0] != b[0]:
        return "Those units measure different things, so they don’t convert directly."
    value = Fraction(match["amount"])
    if a[0] != "temp":
        result = value * a[2] / b[2]
    elif a[1] == b[1]:
        result = value
    elif a[1] == "°C":
        result = value * Fraction(9, 5) + 32
    else:
        result = (value - 32) * Fraction(5, 9)
    return f"{number(value)} {a[1]} = {number(result)} {b[1]}"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-p", "--prompt", help="answer one prompt and exit")
    parser.add_argument("--json", action="store_true", help="one JSON result per input, including route")
    parser.add_argument("-v", "--verbose", action="store_true", help="print the rule and topic on stderr")
    args = parser.parse_args(argv)
    bot = Bot()

    def emit(text):
        reply = bot.answer(text)
        print(json.dumps(asdict(reply), ensure_ascii=False) if args.json else reply.text, flush=True)
        if args.verbose:
            print(f"[{reply.route}{': ' + reply.topic if reply.topic else ''}]", file=sys.stderr)

    if args.prompt is not None:
        emit(args.prompt)
    elif not sys.stdin.isatty():
        for text in sys.stdin:
            emit(text)
    else:
        print("PyBot 2 · No weights. No network. /reset to forget; /quit to leave.")
        while True:
            try:
                text = input("you: ")
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if text.strip().lower() in {"/quit", "/exit"}:
                break
            emit(text)


if __name__ == "__main__":
    main()
