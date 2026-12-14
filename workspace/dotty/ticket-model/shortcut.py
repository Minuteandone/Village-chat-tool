"""Find every single-word-position rule consistent with a set of tickets."""
from argparse import ArgumentParser
from itertools import combinations

from ticket import training


def candidates(lines):
    """Each candidate maps one fixed word position to the observed next word."""
    if not lines:
        return {}
    width = len(lines[0])-1
    if width < 1 or any(len(line)!=width+1 for line in lines):
        raise ValueError("all examples need the same positive prefix length")
    fitted = {}
    for pos in range(width):
        rule = {}
        for line in lines:
            word,answer = line[pos],line[-1]
            if word in rule and rule[word]!=answer:
                break
            rule[word]=answer
        else:
            fitted[pos]=rule
    return fitted


def report(lines,selected):
    fitted=candidates([lines[i] for i in selected])
    print("Training lines:",", ".join(str(i+1) for i in selected))
    for pos,mapping in fitted.items():
        print(f"word {pos+1}: "+", ".join(f"{k} → {v}" for k,v in sorted(mapping.items())))
    for i,line in enumerate(lines):
        if i not in selected:
            preds=[f"word {p+1}: {m.get(line[p],'unseen')}" for p,m in fitted.items()]
            print(f"held-back line {i+1}: {'; '.join(preds) or 'no consistent rule'}"
                  f" · observed {line[-1]}")
    print()


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--all-pairs",action="store_true")
    args=parser.parse_args()
    lines=training()
    if args.all_pairs:
        for pair in combinations(range(len(lines)),2):
            report(lines,pair)
    else:
        report(lines,(0,3))
        report(lines,(0,1,3))


if __name__=="__main__":
    main()
