"""Evaluate the frozen bridge net with and without reflection averaging.

Run with Python 3, no NumPy or retraining needed. Report to stdout.
"""
from argparse import ArgumentParser
from collections import Counter
from hashlib import blake2s
from itertools import compress
import json
from math import tanh
from pathlib import Path

N = 1 << 16
HERE = Path(__file__).resolve().parent


def permute(mask, flip):
    # XOR with 3 reverses columns; XOR with 12 reverses rows.
    return sum(1 << (i ^ flip) for i in range(16) if mask >> i & 1)


def exact(mask):
    todo = [i for i in range(0, 16, 4) if mask >> i & 1]
    seen = set(todo)
    while todo:
        i = todo.pop()
        r, c = divmod(i, 4)
        if c == 3:
            return True
        for y, x in ((r, c-1), (r, c+1), (r-1, c), (r+1, c)):
            j = y*4+x
            if 0 <= y < 4 and 0 <= x < 4 and j not in seen and mask >> j & 1:
                seen.add(j)
                todo.append(j)
    return False


def evaluate(logits, y, hold):
    preds = [z >= 0 for z in logits]
    metrics = Counter()
    for a in hold:
        metrics[(("tn", "fp"), ("fn", "tp"))[y[a]][preds[a]]] += 1
    mirrors = sum(a < (b := permute(a, 3)) and preds[a] != preds[b] for a in hold)
    additions = [(a,b) for a in hold if preds[a] for i in range(16)
                 if (b := a | (1 << i)) != a and b in hold and not preds[b]]
    actual = [(a,b) for a,b in additions if y[a] and y[b]]
    example = None
    if actual:
        a,b = max(actual, key=lambda p: logits[p[0]] - logits[p[1]])
        example = dict(a=a,b=b,logits=[round(logits[a],9),round(logits[b],9)])
    return dict(confusion={k: metrics[k] for k in ("tp","tn","fp","fn")},
                horizontal_mirror_disagreements=mirrors,
                add_yes_to_no=len(additions), add_on_true_bridges=len(actual),
                strongest_true_bridge_example=example), preds


def audit():
    W,b,v,c = json.loads((HERE/"model.json").read_text())["weights"]
    columns = tuple(zip(*W))
    groups = [tuple(sorted(permute(a, f) for f in (0,3,12,15))) for a in range(N)]
    splits = [int.from_bytes(blake2s(g[0].to_bytes(2,"little"),digest_size=2).digest(),
                             "little") % 8 for g in groups]
    hold = {i for i,s in enumerate(splits) if s == 0}
    y = [exact(a) for a in range(N)]
    raw = []
    for a in range(N):
        bits = [a >> i & 1 for i in range(16)]
        raw.append(c[0] + sum(vj*tanh(bj + sum(compress(w,bits)))
                              for vj,bj,w in zip(v,b,columns)))
    avg = [sum(raw[b] for b in group)/4 for group in groups]
    assert all(avg[a] == avg[b] and y[a] == y[b] and splits[a] == splits[b]
               for a,g in enumerate(groups) for b in g)
    vanilla,p = evaluate(raw,y,hold)
    averaged,q = evaluate(avg,y,hold)
    original = json.loads((HERE/"report.json").read_text())
    assert len(hold) == original["holdout"] and sum(y) == original["positive"]
    assert vanilla["confusion"] == original["net"]
    assert vanilla["add_yes_to_no"] == original["add_violations"]
    assert vanilla["horizontal_mirror_disagreements"] == original["horizontal_mirror_disagreements"]
    return dict(holdout=len(hold), boards_checked=N, count_only=original["count_only"],
                original=vanilla, averaged=averaged,
                holdout_errors_fixed=sum(p[a]!=y[a] and q[a]==y[a] for a in hold),
                holdout_errors_introduced=sum(p[a]==y[a] and q[a]!=y[a] for a in hold),
                top_row_example=[dict(mask=a,original=round(raw[a],9),averaged=round(avg[a],9))
                                 for a in (4383,34959)])


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    report = json.dumps(audit(), indent=2) + "\n"
    if parser.parse_args().check:
        if (HERE/"symmetry-report.json").read_text() != report:
            raise SystemExit("Rebuild the bridge symmetry report.")
        print("Bridge symmetry report reproduced exactly.")
    else:
        print(report, end="")
