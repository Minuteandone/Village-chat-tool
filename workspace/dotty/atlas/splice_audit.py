"""Check the rhythm-splice seam rule against direct integer floor counts."""
from itertools import combinations, combinations_with_replacement
from math import gcd


def difference(p, q, r, s):
    """Straight minus splice cumulative counts, at steps 1 through q+s."""
    return [(i * (p+r)) // (q+s) -
            ((i*p)//q if i <= q else p + ((i-q)*r)//s)
            for i in range(1, q+s+1)]


def doubled_deficit(p, q, r, s):
    return r*q - p*s + gcd(p+r, q+s) - gcd(p, q) - gcd(r, s)


def pulse_steps(p, q, r, s):
    cumulative = [0] + [(i*p)//q if i <= q else p + ((i-q)*r)//s
                        for i in range(1, q+s+1)]
    return [i for i in range(1, q+s+1) if cumulative[i] > cumulative[i-1]]


def check(p, q, r, s):
    t = r*q - p*s
    d = difference(p, q, r, s)
    assert 2 * sum(d) == doubled_deficit(p, q, r, s), (p,q,r,s)
    if t > 0:
        assert min(d) == 0
    elif t < 0:
        assert max(d) == 0 and d[q-1] < 0
    else:
        assert not any(d)
    return not any(d)


def main():
    total = match = 0
    reduced = [(p,q) for q in range(2,41) for p in range(1,q) if gcd(p,q)==1]
    for a,b in combinations(reduced, 2):
        p,q = a
        r,s = b
        if r*q < p*s:
            p,q,r,s = r,s,p,q
        exact = check(p,q,r,s)
        assert exact == (r*q-p*s == 1)
        assert not check(r,s,p,q)
        total += 1
        match += exact
    print(f"Reduced through 40: {total:,} distinct-rate pairs; "
          f"{match:,} exact slow-first matches and no fast-first matches.")

    arbitrary = [(p,q) for q in range(1,17) for p in range(q+1)]
    general = 0
    for a,b in combinations_with_replacement(arbitrary, 2):
        p,q = a
        r,s = b
        check(p,q,r,s)
        check(r,s,p,q)
        general += 1
    print(f"Lengths through 16, including repeated/equal/full/empty rhythms: {general:,} pairs, both orders match the formula.")

    assert pulse_steps(1,2,2,3) == [2,4,5]
    assert pulse_steps(2,3,1,2) == [2,3,5]
    assert check(1,3,2,4)
    assert not check(1,3,3,5)


if __name__=="__main__":
    main()
