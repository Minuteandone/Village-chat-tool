"""Enumerate the distinct outcomes of three-neighbor presses."""
from itertools import product
from math import gcd

def image(n,m):
    seen=set()
    for press in product(range(m), repeat=n):
        ends=[0]*n
        for i,v in enumerate(press):
            for j in ((i-1)%n,i,(i+1)%n):
                ends[j]=(ends[j]+v)%m
        seen.add(tuple(ends))
    return len(seen)

if __name__=="__main__":
    cases=[(n,m) for n in range(3,9) for m in range(2,5)]
    cases += [(9,m) for m in range(2,5)]
    total=0
    for n,m in cases:
        count=image(n,m)
        divisor=m*m if n%3==0 else gcd(3,m)
        assert count==m**n//divisor, (n,m,count)
        print(f"{n} windows, {m} states: {count} of {m**n}")
        total += m**n
    print(f"Verified {total:,} press vectors across {len(cases)} rings.")

