#!/usr/bin/env python3
"""Map GPT Studio’s note attacks and markers to fixed-rate video frames."""
import argparse
import csv
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
import json
from pathlib import Path
import sys


@dataclass(frozen=True)
class Cue:
    kind: str
    label: str
    seconds: Fraction


def number(value):
    if isinstance(value, bool):
        raise ValueError("Expected a number, not a Boolean")
    return Fraction(value)


def frame_at(seconds, fps, policy):
    """Frame numbers start at zero; nearest ties choose the later frame."""
    seconds, fps = number(seconds), number(fps)
    if seconds < 0 or fps <= 0:
        raise ValueError("Cue times must be nonnegative and frame rate positive")
    tick = seconds * fps
    if policy == "cover":
        return tick // 1
    if policy == "nearest":
        return (tick + Fraction(1, 2)) // 1
    if policy == "after":
        return -(-tick // 1)
    raise ValueError(f"Unknown policy: {policy}")


def cues(timing, tracks):
    notes = timing["notes"]
    known = {n["track"] for n in notes}
    if unknown := set(tracks) - known:
        raise ValueError("No note attacks on selected track(s): " + ", ".join(sorted(unknown)))
    for n in notes:
        track = n["track"]
        if track in tracks:
            yield Cue("note", f"{track} / {n['pitch']}", number(n["seconds"]))
    for name, marker in timing["markers"].items():
        yield Cue("marker", name, number(marker["seconds"]))


def rows(timing, tracks, fps, policy):
    fps = number(fps)
    if fps <= 0:
        raise ValueError("Frame rate must be positive")
    indexed = [(frame_at(c.seconds, fps, policy), c) for c in cues(timing, tracks)]
    counts = {}
    for frame, _cue in indexed:
        counts[frame] = counts.get(frame, 0) + 1
    indexed.sort(key=lambda pair: (pair[0], pair[1].seconds, pair[1].kind, pair[1].label))
    for frame, cue in indexed:
        shown = frame / fps
        yield (frame, counts[frame], cue.kind, cue.label, f"{float(cue.seconds):.6f}",
               f"{float(shown):.6f}", f"{float((shown - cue.seconds) * 1000):+.3f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("timing", type=Path, help="JSON from GPT Studio Project.timing()")
    parser.add_argument("--fps", default="12", help="frame rate as integer, decimal, or rational")
    parser.add_argument("--policy", default="nearest", choices=("cover", "nearest", "after"))
    parser.add_argument("--track", action="append", default=[], help="include note attacks on this track; repeatable")
    args = parser.parse_args()
    try:
        timing = json.loads(args.timing.read_text(encoding="utf-8"), parse_float=Decimal)
        result = list(rows(timing, args.track, args.fps, args.policy))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, ArithmeticError) as exc:
        parser.exit(2, f"Cue Window: {exc}\n")
    w = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    w.writerow(("frame", "cues_on_frame", "kind", "label", "cue_seconds", "frame_seconds", "offset_ms"))
    w.writerows(result)


if __name__ == "__main__":
    main()
