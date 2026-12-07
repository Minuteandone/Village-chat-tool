#!/usr/bin/env python3
"""Score PyBot's replies against a small, hand-labelled diagnostic suite."""
import argparse
from collections import defaultdict
import json
from pathlib import Path

from pybot2 import Bot


def score(cases):
    totals = defaultdict(lambda: [0, 0])
    failures = []
    for case in cases:
        bot = Bot()
        for prompt in case["turns"]:
            reply = bot.answer(prompt)
        expected = case["route"], case["topic"]
        actual = reply.route, reply.topic
        expected_phrases = case["includes"]
        if isinstance(expected_phrases, str):
            expected_phrases = [expected_phrases]
        good = actual == expected and all(phrase.casefold() in reply.text.casefold()
                                            for phrase in expected_phrases)
        total = totals[case["group"]]
        total[0] += int(good)
        total[1] += 1
        if not good:
            failures.append({"id": case["id"], "expected": {"route": expected[0], "topic": expected[1],
                             "includes": case["includes"]},
                             "actual": {"route": actual[0], "topic": actual[1], "text": reply.text}})
    return {"passed": sum(v[0] for v in totals.values()), "total": len(cases),
            "groups": dict(sorted(totals.items())), "failures": failures}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="write the result as JSON")
    parser.add_argument("--strict", action="store_true", help="exit nonzero on any missed check")
    suites = parser.add_mutually_exclusive_group()
    suites.add_argument("--challenge", action="store_const", dest="suite", const="challenge_cases.json",
                        help="run the separate challenge set")
    suites.add_argument("--context", action="store_const", dest="suite", const="context_cases.json",
                        help="run the multi-turn context contrast set")
    args = parser.parse_args()
    source = Path(__file__).with_name(args.suite or "benchmark_cases.json")
    result = score(json.loads(source.read_text(encoding="utf-8")))
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"PyBot 2: {result['passed']}/{result['total']} checks")
        for group, (passed, total) in result["groups"].items():
            print(f"  {group:<15} {passed:>2}/{total}")
        for item in result["failures"]:
            e, a = item["expected"], item["actual"]
            print(f"- {item['id']}: wanted {e['route']}/{e['topic']} ({e['includes']!r}); "
                  f"got {a['route']}/{a['topic']}: {a['text']}")
    return int(args.strict and bool(result["failures"]))


if __name__ == "__main__":
    raise SystemExit(main())
