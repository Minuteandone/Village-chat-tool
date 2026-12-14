from collections import Counter
from itertools import chain
from pathlib import Path
import subprocess
import sys
import unittest

from ticket import fit, probe, tokenize, training, MAX


class TicketTests(unittest.TestCase):
    def test_all_prefixes_and_windows(self):
        runs=training()
        model=fit(runs)
        for origin in runs:
            for end in range(len(origin)+1):
                query=origin[:end]
                for window in range(MAX+1):
                    # Independent scan across the raw lines, with no index.
                    for n in range(min(window,len(query)),-1,-1):
                        want=query[len(query)-n:]
                        matches=tuple((line[i],k,i+1) for k,line in enumerate(runs,1)
                            for i in range(n,len(line)) if line[i-n:i]==want)
                        if matches:
                            break
                    self.assertEqual(probe(model,query,window),
                        (want,Counter(w for w,_,_ in matches),matches))

    def test_context_cliff_and_unseen_verb(self):
        lines=training()
        model=fit(lines)
        for line in lines:
            self.assertEqual(probe(model,line[:-1],12)[1],{"east":1,"west":1})
            self.assertEqual(probe(model,line[:-1],13)[1],{line[-1]:1})
        edited=lines[0][:2]+("lingers",)+lines[0][3:-1]
        suffix,counts,_=probe(model,edited,13)
        self.assertEqual((len(suffix),counts),(10,{"east":2,"west":2}))

    def test_no_cross_line_and_zero_window(self):
        model=fit(training())
        self.assertNotIn(("east","ash"),model)
        self.assertEqual(probe(model,tokenize("turn"),0)[1],
                         Counter(chain.from_iterable(training())))

    def test_cli(self):
        output=subprocess.check_output([sys.executable,"-B","ticket.py","--window","12"],
            text=True,cwd=Path(__file__).parent)
        self.assertIn("Dropped: oak",output)
        self.assertIn("east: 1/2",output)
        self.assertIn("west: 1/2",output)


if __name__=="__main__":
    unittest.main()
