from base64 import b64decode
from fractions import Fraction as F
from io import BytesIO
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import unittest
import wave

from audition import make


class Audition(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.src = Path(self.tmp.name)/"take.wav"
        phrase = [((i*i*113)%15000,(-i*i*i*23)%14000-7000) for i in range(37)]
        self.pcm = b"".join(struct.pack("<hh",*p) for p in phrase*12)
        with wave.open(str(self.src),"wb") as w:
            w.setparams((2,2,1000,0,"NONE","PCM"))
            w.writeframes(self.pcm)

    def test_embedded_samples_and_exclusive_cuts(self):
        start, end = F(20,1000), F(133,1000)
        html = make(self.src,start,end,F(8,1000),F(4,1000),3)
        self.assertEqual(html,make(self.src,start,end,F(8,1000),F(4,1000),3))
        self.assertIn("-2 frames (-2.000 ms)",html)
        payloads = re.findall(r'data:audio/wav;base64,([^"]+)',html)
        self.assertEqual(len(payloads),2)
        for raw,stop in zip(payloads,(133,131)):
            with wave.open(BytesIO(b64decode(raw)),"rb") as w:
                self.assertEqual((w.getnchannels(),w.getsampwidth(),w.getframerate()),(2,2,1000))
                self.assertEqual(w.getnframes(),3*(stop-20))
                self.assertEqual(w.readframes(w.getnframes()),self.pcm[20*4:stop*4]*3)

    def test_identical_cuts_label_and_limits(self):
        start, end, context = F(20,1000), F(131,1000), F(4,1000)
        html = make(self.src,start,end,F(8,1000),context)
        self.assertIn("Both cuts are the same.",html)
        with self.assertRaisesRegex(ValueError,"between 2 and 8"):
            make(self.src,start,end,0,context,9)
        limited = Path(self.tmp.name)/"long.wav"
        with wave.open(str(limited),"wb") as w:
            w.setparams((1,2,1000,0,"NONE","PCM"))
            w.writeframes(b"\0"*10000)
        with self.assertRaisesRegex(ValueError,"eight seconds"):
            make(limited,F(20,1000),F(4200,1000),0,context,2)

    def test_cli_refuses_to_overwrite(self):
        args = [sys.executable,str(Path(__file__).with_name("audition.py")),str(self.src)]
        out = Path(self.tmp.name)/"compare.html"
        cmd = args+[str(out),"--start","0.02","--end","0.133"]
        original = self.src.read_bytes()
        self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
        made=out.read_bytes()
        self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,1)
        self.assertEqual(out.read_bytes(),made)
        cmd[3]=str(self.src)
        self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,1)
        self.assertEqual(self.src.read_bytes(),original)


if __name__ == "__main__":
    unittest.main()
