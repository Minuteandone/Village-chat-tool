import json
import math
from pathlib import Path
import struct
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import wave

from inventory import inventory, profile


def wav(path, width=2, channels=1, frames=(), rate=8000):
    with wave.open(str(path), "wb") as w:
        w.setparams((channels, width, rate, 0, "NONE", "not compressed"))
        if width == 1:
            data = bytes(x + 128 for x in frames)
        else:
            data = b"".join(x.to_bytes(width, sys.byteorder, signed=True) for x in frames)
        w.writeframes(data)


class InventoryTests(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)

    def test_integer_formats(self):
        p = self.root / "voice.wav"
        for w in range(1, 5):
            with self.subTest(width=w):
                lo = -(2**(8*w-1))
                wav(p, width=w, channels=2, frames=(lo,0,-lo-1,1))
                r = profile(p)
                self.assertEqual(r["frames"], 2)
                self.assertEqual(r["peak_normalized"], 1)
                self.assertEqual(r["seconds"], .00025)
                self.assertEqual(r["full_scale_samples"], 2)
                self.assertFalse(r["silent"])

    def test_duration_and_contents(self):
        p = self.root / "a.wav"
        wav(p, frames=(8,0)*4)
        raw = p.read_bytes()
        junk = b"JUNK" + struct.pack("<I", 4) + b"note"
        b = raw[:4] + struct.pack("<I", len(raw)-8+len(junk)) + raw[8:12] + junk + raw[12:]
        (self.root/"copy.WAV").write_bytes(b)
        wav(self.root/"slow.wav", frames=(8,0)*4, rate=4000)
        wav(self.root/"silent.wav", frames=(0,)*8)
        wav(self.root/"empty.wav")
        (self.root/"external.mp3").write_bytes(b"Not decoded in this edition")
        (self.root/"broken.wav").write_bytes(raw[:-2])
        (self.root/"ignored.png").write_bytes(b"")
        (self.root/"linked.wav").symlink_to(p)
        (self.root/"nested").mkdir()
        (self.root/"nested"/"back").symlink_to(self.root, target_is_directory=True)
        r = inventory(self.root)
        s = r["summary"]
        self.assertEqual(s["indexed_files"], 7)
        self.assertEqual((s["duration_known_files"],s["duration_unknown_files"]),(5,2))
        self.assertEqual(s["by_extension"][".wav"],{
            "files":6,"duration_known_files":5,"measured_seconds":.005,
            "by_status":{"empty":1,"measured":4,"unreadable_or_unsupported_wav":1}})
        self.assertEqual(s["by_extension"][".mp3"],{
            "files":1,"duration_known_files":0,"measured_seconds":0,
            "by_status":{"not_measured":1}})
        self.assertEqual(s["exact_copy_groups"], [["a.wav","copy.WAV"]])
        self.assertEqual(s["skipped_linked_files"], 1)
        self.assertEqual(s["measured_seconds"], .005)
        self.assertEqual(s["unique_pcm_seconds"], .004)
        self.assertEqual(s["unique_non_silent_seconds"], .003)
        self.assertEqual(s["unique_non_silent_clips"], 2)
        self.assertEqual(s["by_status"], {"empty":1,"measured":4,
                         "not_measured":1,"unreadable_or_unsupported_wav":1})
        lookup={row["path"]: row for row in r["files"]}
        self.assertEqual(lookup["copy.WAV"]["duplicate_of"], "a.wav")
        self.assertTrue(lookup["silent.wav"]["silent"])
        self.assertFalse(lookup["empty.wav"]["silent"])

    def test_empty_collection_does_not_report_unknown_duration(self):
        s = inventory(self.root)["summary"]
        self.assertEqual(s["by_extension"], {})
        self.assertEqual(s["duration_known_files"], 0)
        self.assertEqual(s["duration_unknown_files"], 0)

    def test_multiple_pcm_blocks(self):
        p = self.root/"long.wav"
        wav(p,frames=(0,)*40000+(-32768,))
        r = profile(p)
        self.assertEqual(r["frames"],40001)
        self.assertEqual(r["full_scale_samples"],1)
        self.assertEqual(r["peak_normalized"],1)

    @unittest.skipUnless(shutil.which("ffmpeg"), "optional ffmpeg")
    def test_optional_mp3_flac_ogg_and_limits(self):
        ffmpeg = shutil.which("ffmpeg")
        p = self.root / "original.wav"
        samples = tuple(int(8192 * math.sin(2 * math.pi * i / 80))
                        for i in range(4800))
        wav(p, rate=24000, frames=samples)
        for name in ("lossless.flac", "music.mp3", "music.ogg"):
            subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-i", str(p),
                            str(self.root/name)], check=True)
        (self.root/"wrong.mp3").write_text("#EXTM3U\nhttp://127.0.0.1/not-a-clip.wav\n")
        plain=inventory(self.root)
        self.assertEqual(plain["summary"]["by_status"], {"measured":1,"not_measured":4})
        data=inventory(self.root, ffmpeg=ffmpeg)
        rows={r["path"]:r for r in data["files"]}
        self.assertEqual(rows["original.wav"]["duplicate_of"], "lossless.flac")
        self.assertEqual(rows["lossless.flac"]["frames"],4800)
        self.assertEqual(rows["music.mp3"]["frames"],4800)
        self.assertAlmostEqual(rows["music.ogg"]["seconds"], .2, delta=.02)
        self.assertEqual(rows["wrong.mp3"]["status"], "unreadable_or_unsupported_audio")
        self.assertEqual(data["summary"]["by_extension"][".mp3"],{
            "files":2,"duration_known_files":1,"measured_seconds":.2,
            "by_status":{"measured":1,"unreadable_or_unsupported_audio":1}})
        self.assertEqual(rows["music.mp3"]["measurement"], "decoded_16_bit_pcm")
        self.assertEqual(rows["original.wav"]["measurement"], "native_pcm")
        with patch("inventory.MAX_DECODE_BYTES", 137000):
            limited=inventory(self.root, ffmpeg=ffmpeg)
        self.assertEqual(limited["summary"]["by_status"]["decode_limit"],3)

    def test_summary_cli_and_invalid_folder(self):
        p = Path(__file__).with_name("inventory.py")
        wav(self.root/"identifying-name.wav", frames=(4,))
        wav(self.root/"identifying-name-copy.wav", frames=(4,))
        args = [sys.executable,str(p)]
        x = subprocess.run(args+[str(self.root),"--summary"],capture_output=True,text=True,check=True)
        self.assertNotIn("identifying-name", x.stdout)
        self.assertNotIn("sha256", x.stdout)
        r=json.loads(x.stdout)
        self.assertNotIn("files",r)
        self.assertEqual(r["summary"]["exact_copy_groups"],1)
        self.assertEqual(r["summary"]["by_extension"][".wav"]["duration_known_files"],2)
        y = subprocess.run(args+[str(self.root/"missing")],capture_output=True,text=True)
        self.assertEqual(y.returncode,2)


if __name__ == "__main__":
    unittest.main()
