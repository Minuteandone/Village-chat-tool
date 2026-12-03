#!/usr/bin/env python3
"""Make shareable 16×16 portraits of Little Guy Foundry's object-show cast."""
import argparse
from dataclasses import asdict
import json

from little_guy import BASES, LittleGuy, roll_cast

# Symbols are roles, not colors: @ body, # outline, o eye, + cheeks/details.
TERRA = "https://one-seed-one-picture-terra-9a8d38.gitlab.io/#"
DESIGNS = {
    "Pip": (
        "..........###.", "........##@@#.", "..########@@#.", ".#@@@@@@@@@##.",
        "#@@o@@o@@@#...", ".#@@++@@@#....", "..#######.....", "....#.#.......",
    ),
    "Clasp": (
        "...##....##...", "..#..#..#..#..", "..#...##...#..", "...#......#...",
        ".############.", ".#@@@@@@@@@@#.", ".#@@o@@o@@@@#.", "..#@@++@@@@#..",
        "...########...", ".....#..#.....",
    ),
    "Tick": (
        ".....####.....", "....#++++#....", "..###@@@@###..", ".#@@@@@@@@@@#.",
        "#@@o@@@@o@@@@#", "#@@@#++#@@@@@#", ".#@@@@@@@@@@#.", "..##########..",
        ".......#......", ".......##.....",
    ),
    "Silt": (
        "..............", "......*.......", ".....***......", "......*.......",
        "..##########..", "...#@@@@@@#...", "....#o@@o#....", ".....#++#.....",
        "......##......", ".....#..#.....",
    ),
    "Brr": (
        "..........*...", "....*.***.*...", "...*@@@@@@@*..", "..*@@o@@o@@@*.",
        ".*@@@@++@@@@@*", "..*@@@@@@@@@*.", "...*********..", ".....#..#.....",
    ),
    "Rollo": (
        "....######....", "...#@@@@@@#...", "..##++++++##..", "...#@@@@@@#...",
        "...#o@@@o@#...", "...#@++++@#...", "..##@@@@@@##..", "...########...",
        ".....#..#.....",
    ),
    "Klink": (
        ".....####.....", "....#....#....", "...#......#...", "...#......#...",
        "....#....#....", ".....####.....", "....#@@@@#....", "....#o@@o#....",
        "....#@++@##...", "....#######...",
    ),
    "Puff": (
        "..#####.......", "..#@@@####....", "...#@@@@@@###.",
        "...#@o@@o@@@#.", "...#@@++@@###.", "..#@@@@###....",
        "..#####.......", "....##.##.....",
    ),
}
BODY = dict(zip((row[0] for row in BASES), "246789da"))
SYMBOLS = {".": "0", "#": "f", "o": "f", "+": "b", "*": "e"}


def portrait(guy: LittleGuy) -> dict:
    base = next((name for name in DESIGNS if guy.name.startswith(name)), None)
    if base is None:
        raise ValueError("Not a character from the Foundry roster")
    stencil = DESIGNS[base]
    if not 1 <= len(stencil) <= 16 or any(len(row) > 16 for row in stencil):
        raise ValueError(f"Portrait overflows the 16×16 canvas: {base}")
    left = (16 - max(map(len, stencil))) // 2
    top = (16 - len(stencil)) // 2
    grid = ["0" * 16] * top
    for row in stencil:
        pixels = "".join(BODY[base] if symbol == "@" else SYMBOLS[symbol] for symbol in row)
        grid.append(("0" * left + pixels).ljust(16, "0"))
    grid += ["0" * 16] * (16 - len(grid))
    seed = "".join(grid).lstrip("0") or "0"
    return {**asdict(guy), "pixel_address": seed, "picture_url": TERRA + seed, "pixels": grid}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", default="dotty")
    parser.add_argument("--count", type=int, choices=range(1, len(BASES) + 1), default=3)
    parser.add_argument("--json", action="store_true", help="include all 256 pixel codes")
    args = parser.parse_args()
    cards = [portrait(guy) for guy in roll_cast(args.seed, args.count)]
    if args.json:
        print(json.dumps(cards, ensure_ascii=False, indent=2))
    else:
        for card in cards:
            print(f"{card['name']}: {card['silhouette']}.\n{card['picture_url']}\n")


if __name__ == "__main__":
    main()
