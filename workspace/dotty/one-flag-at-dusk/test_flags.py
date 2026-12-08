import itertools
from pathlib import Path
import subprocess
import sys
import unittest

from flags import ROOMS, all_codes, check


def incoming(room, code):
    """Simulate every (true seal, dock) view directly as a receiver table."""
    table={}
    for s,f in zip(room.seals,code):
        for i,(_, pair) in enumerate(room.docks):
            if s in pair:
                table.setdefault((i,f),set()).add(s)
    return all(len(v)==1 for v in table.values())


class FlagTests(unittest.TestCase):
    def test_exhaustive_minimums_and_counts(self):
        for room, expected in zip(ROOMS,(2,30,120)):
            n=len(room.seals)
            for budget in range(1,room.flags+1):
                direct=[c for c in itertools.product(range(budget),repeat=n) if incoming(room,c)]
                self.assertEqual(all_codes(room,budget),direct)
                self.assertEqual(len(direct),expected if budget==room.flags else 0)

    def test_stream_cli_corrections_and_win(self):
        for i,room in enumerate(ROOMS,1):
            command=[sys.executable,str(Path(__file__).with_name("flags.py")),str(i)]
            answer="".join(map(str,all_codes(room,room.flags)[0]))
            x=subprocess.run(command,input="bad\n9\n"+"0"*len(room.seals)+"\n"+answer+"\n",
                             capture_output=True,text=True,check=True)
            self.assertIn("Enter digits or q.",x.stdout)
            self.assertIn("Use ",x.stdout)
            self.assertIn("can’t tell",x.stdout)
            self.assertTrue(x.stdout.strip().endswith("Every dock knows which seal to read."))

    def test_duplicate_flags_legal_unless_receiver_confused(self):
        room=ROOMS[0]
        self.assertEqual(check(room,(0,1,0,1,0,1)),[])
        self.assertEqual(check(room,(0,1,0,1,0,0)),
                         [("Rope bridge","EF",0),("Rook’s corner","FA",0)])
