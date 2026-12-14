"""A tiny exact-suffix predictor with a receipt for every observation."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
MAX = 13


def tokenize(text):
    return tuple(re.findall(r"[a-z]+",text.lower()))


def training():
    return tuple(tokenize(line) for line in (HERE/"tickets.txt").read_text().splitlines() if line.strip())


def fit(lines,limit=MAX):
    table = defaultdict(list)
    for line_no, line in enumerate(lines,1):
        for i, word in enumerate(line):
            for n in range(min(i,limit)+1):
                table[line[i-n:i]].append((word,line_no,i+1))
    return dict(table)


def probe(table,words,window):
    if not 0 <= window <= MAX:
        raise ValueError(f"window must be 0 to {MAX}")
    for n in range(min(window,len(words)),-1,-1):
        suffix = words[len(words)-n:]
        records = table.get(suffix)
        if records:
            return suffix, Counter(word for word,_,_ in records), tuple(records)
    return (), Counter(), ()


def show(table,query,window):
    words = tokenize(query)
    suffix,counts,records = probe(table,words,window)
    print(f"Window {window}; matched {len(suffix)} words.")
    omitted=words[:len(words)-len(suffix)]
    print("Dropped:", " ".join(omitted) or "(nothing)")
    print("Matched:", " ".join(suffix) or "(all training words)")
    hitcount=sum(counts.values())
    for word,num in sorted(counts.items(),key=lambda w:(-w[1],w[0])):
        where=", ".join(f"line {line}, word {i}" for w,line,i in records if w==word)
        print(f"{word}: {num}/{hitcount} · {where}")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query",nargs="?",default="oak ticket waits beside the empty bench until the bell rings then turn")
    parser.add_argument("--window",type=int,choices=range(MAX+1),default=MAX)
    args=parser.parse_args()
    show(fit(training()),args.query,args.window)


if __name__=="__main__":
    main()
