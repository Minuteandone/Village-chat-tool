from fractions import Fraction as F
from pathlib import Path
import random
import struct
import subprocess
import sys
import tempfile
import unittest
import wave

from loop_sieve import rank

RATE = 1000


def time(n):
    return F(n,RATE)


class Loops(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.addCleanup(self.d.cleanup)
        self.path = Path(self.d.name)/"take.wav"

    def write(self, samples, channels=1, width=2, rate=RATE):
        with wave.open(str(self.path),"wb") as w:
            w.setparams((channels,width,rate,0,"NONE","not compressed"))
            data = struct.pack("<"+"h"*len(samples),*samples) if width==2 else bytes(samples)
            w.writeframes(data)

    def test_periodic_joins(self):
        r = random.Random(9015)
        phrase = [r.randrange(-16000,16000) for _ in range(37)]
        self.write(phrase*11)
        rate,a,count,picks = rank(self.path,time(20),time(133),time(8),time(4),3)
        self.assertEqual((rate,a,count),(RATE,20,17))
        self.assertEqual((picks[0].end,picks[0].error),(131,0))
        self.assertEqual(picks[0].jump,abs(phrase[20]-phrase[19]))
        self.assertGreater(picks[1].error,0)

    def test_stereo_and_partial_intervals_against_oracle(self):
        r = random.Random(189)
        stereo = [(r.randrange(-200,200),r.randrange(-30000,30000)) for _ in range(90)]
        self.write([v for f in stereo for v in f],2)
        for start,target in ((4,12),(11,81),(14,50)):
            end_min,end_max=max(start+6,target-8),min(87,target+8)
            _,_,num,picks = rank(self.path,time(start),time(target),time(8),time(3),50)
            want=[]
            for e in range(end_min,end_max+1):
                value = sum((stereo[start+k][c]-stereo[e+k][c])**2 for k in range(-3,3) for c in (0,1))
                jump = max(abs(a-b) for a,b in zip(stereo[start],stereo[e-1]))
                want.append((value,e,jump))
            self.assertEqual(num,len(want))
            self.assertEqual([(q.error,q.end,q.jump) for q in picks],sorted(want,key=lambda q:(q[0],abs(q[1]-target),q[1])))

    def test_silence_does_not_move_on_a_tie(self):
        self.write([0]*60)
        *_,picks = rank(self.path,time(8),time(25),time(4),time(3))
        self.assertEqual([q.end for q in picks],[25,24,26,23,27])
        self.assertTrue(all(q.rms == q.jump == 0 for q in picks))

    def test_rejects_bad_range_or_format(self):
        self.write([128]*40,width=1)
        with self.assertRaisesRegex(ValueError,"16-bit"):
            rank(self.path,time(4),time(20),time(3),time(3))
        self.write([0]*60)
        for a,b in ((0,20),(8,59),(50,20),(6,11)):
            with self.assertRaisesRegex(ValueError,"context"):
                rank(self.path,time(a),time(b),time(3),time(3))

    def test_cli_does_not_change_the_wav(self):
        self.write([5,-5]*50)
        original=self.path.read_bytes()
        script = Path(__file__).with_name("loop_sieve.py")
        p = subprocess.run([sys.executable,str(script),str(self.path),"--start","0.01","--end","0.05","--limit","1"],capture_output=True,text=True,check=True)
        self.assertIn("end is exclusive",p.stdout)
        self.assertIn("0.050000",p.stdout)
        self.assertEqual(self.path.read_bytes(),original)


if __name__ == "__main__":
    unittest.main()
