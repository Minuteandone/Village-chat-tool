from pathlib import Path
from shutil import which
import subprocess
from tempfile import TemporaryDirectory
import unittest

from read_ink import CUTOFF, HERE, paper, read_route


class ReadInk(unittest.TestCase):
    @unittest.skipUnless(which("ffmpeg"), "FFmpeg required for audio tests")
    def test_known_master_and_transcodes(self):
        original=HERE/"ink-takes-the-light.mp3"
        with TemporaryDirectory() as tmp:
            low, recoded=(Path(tmp)/p for p in ("quiet.wav","mono.mp3"))
            subprocess.run(["ffmpeg","-nostdin","-v","error","-i",str(original),
                            "-af","volume=0.5",str(low)],check=True)
            subprocess.run(["ffmpeg","-nostdin","-v","error","-i",str(original),
                            "-ac","1","-codec:a","libmp3lame","-b:a","24k",str(recoded)],check=True)
            for source in (original,low,recoded):
                with self.subTest(source=source.name):
                    masks,strengths=paper(source)
                    self.assertEqual(masks,[0x0064,0x0006,0x004A,0x0069,0x3269,0xF669])
                    self.assertEqual(read_route(masks)[0],"NPPEPWWPSSPEEP")
                    self.assertEqual(sum(x>=CUTOFF for x in strengths),29)
                    self.assertLess(max(x for x in strengths if x<CUTOFF),.0003)

    def test_invalid_footprints(self):
        with self.assertRaisesRegex(ValueError,"three"):
            read_route([0])
        with self.assertRaisesRegex(ValueError,"orientation"):
            read_route([1|4|16])
        with self.assertRaisesRegex(ValueError,"ambiguous"):
            read_route([2|16|32])  # north-west corner takes two equally short approaches.


if __name__=="__main__":
    unittest.main()
