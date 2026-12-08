import unittest
from search import search, verify


class SearchTests(unittest.TestCase):
    def test_first_match_against_bitmask_oracle(self):
        span, checked, pairs = search()
        self.assertEqual(span, 11)
        count=0
        for n in range(5, span+1):
            seen={}
            collisions=[]
            width=n+1
            for bits in range((1<<n)+1, 1<<width, 2):
                if bits.bit_count()!=6:
                    continue
                # Reverse by moving each occupied bit directly, independent of tuple generation.
                reflected=sum(1<<(n-i) for i in range(width) if bits & (1<<i))
                rep=min(bits,reflected)
                corr=tuple((bits & (bits>>lag)).bit_count() for lag in range(width))
                peers=seen.setdefault(corr,set())
                if rep not in peers and peers:
                    collisions.append((set(peers),rep))
                peers.add(rep)
            count+=sum(map(len,seen.values()))
            self.assertEqual(len(collisions),int(n==span))
        self.assertEqual(count,checked)
        self.assertEqual(len(pairs),1)
        self.assertEqual(verify(span,pairs[0]),[6,2,2,1,1,2,2,1,1,1,1,1])
        self.assertIsNone(search(10)[0])
