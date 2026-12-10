from itertools import product
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import wave

from cut_proof import compare


class CutProofTests(unittest.TestCase):
    def test_exhaustive_small_sequences_against_trying_every_cut(self):
        seq = [bytes(row) for n in range(7) for row in product((0,1),repeat=n)]
        for a in seq:
            for b in seq:
                if len(b) >= len(a):
                    continue
                d = len(a)-len(b)
                valid = [i for i in range(len(b)+1) if a[:i]+a[i+d:]==b]
                result = compare(a,b,1,b"\0")
                if not valid:
                    self.assertEqual(result["result"],"not_one_deletion")
                else:
                    lo, hi = result["first_start"], result["last_start"]
                    self.assertEqual(list(range(lo,hi+1)),valid)
                    self.assertEqual(result["removed_frames"],d)
                    self.assertEqual({not any(a[i:i+d]) for i in valid},{result["removed_digital_silence"]})

    def test_whole_stereo_frames_and_cross_block_cut(self):
        a = b"left"*20000+b"gone"+b"rght"*20000
        b = b"left"*20000+b"rght"*20000
        result = compare(a,b,4,b"\0"*4)
        self.assertEqual((result["first_start"],result["last_start"],result["removed_frames"]),
                         (20000,20000,1))
        self.assertFalse(result["removed_digital_silence"])

    def test_unchanged_changed_and_wrong_order_are_distinct(self):
        for a,b,label in [(b"x",b"x","identical"),(b"x",b"y","same_length_changed"),
                          (b"x",b"xx","edited_is_longer")]:
            self.assertEqual(compare(a,b,1,b"\0")["result"],label)

    def test_cli_8bit_silence_and_read_only(self):
        with tempfile.TemporaryDirectory() as d:
            a,b = Path(d)/"a.wav",Path(d)/"b.wav"
            for path,data in ((a,bytes([5,128,128,128,7])),(b,bytes([5,128,7]))):
                with wave.open(str(path),"wb") as f:
                    f.setparams((1,1,8000,0,"NONE","not compressed"))
                    f.writeframes(data)
            before = a.read_bytes(),b.read_bytes()
            cmd = [sys.executable,"-B",str(Path(__file__).with_name("cut_proof.py"))]
            r = subprocess.run([*cmd,str(a),str(b)],capture_output=True,text=True,check=True)
            self.assertIn("2 frames of digital silence",r.stdout)
            self.assertIn("from frame 1 through 2",r.stdout)
            self.assertEqual((a.read_bytes(),b.read_bytes()),before)
            reverse = subprocess.run([*cmd,str(b),str(a)],capture_output=True,text=True)
            self.assertEqual(reverse.returncode,1)
            a.write_bytes(before[0][:-1])
            bad = subprocess.run([*cmd,str(a),str(b)],capture_output=True,text=True)
            self.assertEqual(bad.returncode,2)
