"""Hold for Four: a clock-free terminal rhythm rehearsal."""
from dataclasses import dataclass


NAMES = {"B": "Bell", "K": "Knock"}
SCORE = (("BBK", "repeat"), ("BKK", "repeat"), ("KBK", "single"),
         ("KBB", "single"), ("BKB", "single"), ("KKB", "single"))
RULES = {"repeat": "Send the cue that appeared twice.",
         "single": "Send the cue that appeared once."}


def answer_for(cues, rule):
    if len(cues) != 3 or set(cues) != set(NAMES) or rule not in RULES:
        raise ValueError("a phrase needs three cues, both cue types, and a known rule")
    needed = 2 if rule == "repeat" else 1
    return next(cue for cue in NAMES if cues.count(cue) == needed)


@dataclass(frozen=True)
class State:
    phrase: int = 0
    beat: int = 1
    chosen: str = ""
    correct: int = 0


def status(state):
    if state.phrase >= len(SCORE):
        return f"Rehearsal complete. {state.correct}/{len(SCORE)} cues matched. Type reset to start over."
    cues, rule = SCORE[state.phrase]
    seen = ", ".join(NAMES[c] for c in cues[:state.beat])
    prefix = f"Phrase {state.phrase+1}/{len(SCORE)}. Beat {state.beat}/4. {RULES[rule]} Heard: {seen}."
    if state.chosen:
        wanted = answer_for(cues, rule)
        count = 2 if rule == "repeat" else 1
        verdict = "Matched." if state.chosen == wanted else "Not this time."
        return (f"{prefix} You sent {NAMES[state.chosen]}. {verdict} "
                f"{NAMES[wanted]} appeared {count} time{'s' if count != 1 else ''}. Type next.")
    if state.beat < 4:
        return f"{prefix} Type next to step one beat."
    return f"{prefix} Beat 4 is holding. Type bell or knock."


def move(state, key):
    key = key.strip().lower()
    if key == "reset":
        return State(), "Reset."
    if key == "status":
        return state, ""
    if key not in {"next", "bell", "knock"}:
        return state, "Use next, bell, knock, status, reset, or quit."
    if state.phrase >= len(SCORE):
        return state, "The rehearsal is already complete."
    if key == "next":
        if state.chosen:
            return State(state.phrase+1, correct=state.correct), ""
        if state.beat == 4:
            return state, "Choose bell or knock before starting the next phrase."
        return State(state.phrase, state.beat+1, correct=state.correct), ""
    if state.beat < 4:
        return state, "Too soon; no choice counted."
    if state.chosen:
        return state, "That phrase already has a reply."
    selected = "B" if key == "bell" else "K"
    wanted = answer_for(*SCORE[state.phrase])
    return State(state.phrase, state.beat, selected, state.correct+(selected == wanted)), ""


def main():
    state = State()
    print("Hold for Four — no clock, no sound required.")
    print(status(state))
    while True:
        try:
            line = input("> ")
        except (EOFError, KeyboardInterrupt):
            return
        if line.strip().lower() == "quit":
            return
        state, note = move(state, line)
        if note:
            print(note)
        print(status(state))


if __name__ == "__main__":
    main()
