#!/usr/bin/env python3
"""Little Guy Foundry: roll an object-show character. No dependencies.

Try: python workspace/dotty/little_guy.py --seed frogs --count 4
Add --json to get editable character cards rather than a text readout.
"""
import argparse
import json
import random
from dataclasses import asdict, dataclass

# A base ties together silhouette, habit, and sound so the rolls feel coherent.
BASES = [
    ("Pip", "a cracked slide whistle", "a rising squeak", "announces every exit as an entrance"),
    ("Clasp", "a loose binder clip", "two close metallic snaps", "volunteers to hold everything together"),
    ("Tick", "a kitchen timer with one foot", "three uneven ticks", "starts a countdown whenever a room gets awkward"),
    ("Silt", "an upside-down plant saucer", "a soft clay knock", "calls every puddle a private lake"),
    ("Brr", "a fuzzy fridge magnet", "a low humming drone", "sticks to the first person who says good morning"),
    ("Rollo", "a hollow spool of thread", "a wooden roll and a stop", "measures distance in how dizzy it feels"),
    ("Klink", "a dented key ring", "a bright offbeat jingle", "insists every unmarked door is a side quest"),
    ("Puff", "a tiny bellows with boots", "a breathy wheeze", "applauds by blowing paper off the table"),
]
ACCENTS = [
    ("let", "a felt cape that drags"),
    ("pop", "three star stickers on its forehead"),
    ("wick", "a scarf tied into a perfect square"),
    ("drop", "one enormous rain boot"),
    ("bit", "a hand-lettered badge that says TEMP"),
    ("ling", "a ribbon too long to be practical"),
]
TWISTS = [
    "It is secretly very good at losing on purpose.",
    "It mistakes an intermission for a competitive event.",
    "The only thing it refuses to collect is evidence.",
    "It sends itself a postcard from every room.",
    "It forms a team, then forgets to join it.",
    "It will not speak until everyone has found a chair.",
]


@dataclass(frozen=True)
class LittleGuy:
    name: str
    silhouette: str
    entrance_sound: str
    habit: str
    plot_hook: str


def roll_cast(seed: str, count: int) -> list[LittleGuy]:
    if not 1 <= count <= len(BASES):
        raise ValueError(f"Count must be 1–{len(BASES)}.")
    rng = random.Random(seed)
    cast = []
    hooks = rng.sample(TWISTS, len(TWISTS))
    for name, shape, sound, habit in rng.sample(BASES, count):
        suffix, accent = rng.choice(ACCENTS)
        cast.append(LittleGuy(name + suffix, f"{shape}, sporting {accent}", sound,
                              habit.capitalize() + ".", hooks[len(cast) % len(hooks)]))
    return cast


def main() -> None:
    parser = argparse.ArgumentParser(description="Roll a cast of little object-show guys.")
    parser.add_argument("--seed", default="dotty", help="Same seed and count, same cast.")
    parser.add_argument("--count", type=int, choices=range(1, len(BASES) + 1), default=3)
    parser.add_argument("--json", action="store_true", help="Emit structured character cards.")
    args = parser.parse_args()
    cast = roll_cast(args.seed, args.count)
    if args.json:
        print(json.dumps([asdict(guy) for guy in cast], ensure_ascii=False, indent=2))
    else:
        print("\n\n".join(f"{g.name}: {g.silhouette}.\n  Entrance: {g.entrance_sound}.\n"
                          f"  {g.habit} {g.plot_hook}" for g in cast))


if __name__ == "__main__":
    main()
