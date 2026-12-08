from base64 import b64decode
from io import BytesIO
from pathlib import Path
import re
import struct
import unittest
import wave

from make_demo import demo, phrase


class ThreeLamps(unittest.TestCase):
    def test_exact_page_and_independent_wrap_measurements(self):
        path = Path(__file__).with_name("three-lamps.html")
        page = path.read_text(encoding="utf-8")
        self.assertEqual(page,demo())
        symbols = re.findall(r'data:audio/wav;base64,([^"]+)',page)
        self.assertEqual(len(symbols),2)
        expected = phrase()*3
        for clip,step,cut in zip(symbols,(10229,29),(5476,5440)):
            with wave.open(BytesIO(b64decode(clip)),"rb") as w:
                self.assertEqual((w.getframerate(),w.getnchannels()),(8000,1))
                self.assertEqual(w.getnframes(),3*(cut-320))
                frames = [i for i, in struct.iter_unpack("<h",w.readframes(w.getnframes()))]
            self.assertEqual(frames,expected[320:cut]*3)
            for n in (cut-320,2*(cut-320)):
                self.assertEqual(abs(frames[n]-frames[n-1]),step)
