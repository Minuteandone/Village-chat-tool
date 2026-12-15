import hashlib
from io import BytesIO
import json
from pathlib import Path
import struct
from subprocess import run
from sys import executable
from tempfile import TemporaryDirectory
import unittest
from inspect_wav import InvalidWave, inspect, parse, report


def chunk(tag,data):
    return tag+len(data).to_bytes(4,"little")+data+(b"\x00" if len(data)%2 else b"")


def fmt(rate=48000,ch=1,bits=16,tag=1):
    align=ch*(bits//8)
    return chunk(b"fmt ",struct.pack("<HHIIHH",tag,ch,rate,rate*align,align,bits))


def bext(n):
    a=bytearray(602)
    a[320:338]=b"2026-01-0212:00:00"
    a[338:346]=n.to_bytes(8,"little")
    a[346:348]=b"\x01\x00"
    return chunk(b"bext",a)


def wave(*chunks):
    inner=b"WAVE"+b"".join(chunks)
    return b"RIFF"+len(inner).to_bytes(4,"little")+inner


def check(raw):
    return parse(BytesIO(raw),len(raw))


class Inspector(unittest.TestCase):
    def test_zero_is_metadata_not_missing(self):
        sound=chunk(b"data",bytes(12))
        self.assertEqual(check(wave(fmt(),sound,bext(0)))["bext"]["time_reference_samples"],0)
        self.assertIsNone(check(wave(fmt(),sound))["bext"])

    def test_stereo_frames_and_odd_padding(self):
        row=check(wave(chunk(b"JUNK",b"abc"),fmt(44100,2,24),chunk(b"data",bytes(18)),bext(7)))
        self.assertEqual((row["channels"],row["frames"],row["duration_seconds"]),(2,3,"1/14700"))
        self.assertEqual(row["bext"]["origination_time"],"12:00:00")

    def test_high_word_and_exact_rate(self):
        with TemporaryDirectory() as d:
            p=Path(d)/"high.wav"
            p.write_bytes(wave(bext((1<<32)+1),fmt(48000),chunk(b"data",bytes(2))))
            r=inspect(p,44100)["bext"]
            self.assertEqual(r["time_reference_samples"],4294967297)
            self.assertEqual(r["seconds_at_file_rate"],"4294967297/48000")
            self.assertEqual(r["seconds_at_hypothesis_rate"],"4294967297/44100")

    def test_float(self):
        self.assertEqual(check(wave(fmt(48000,2,32,3),chunk(b"data",bytes(8))))["format"],"IEEE float")

    def test_trailer_is_not_a_chunk(self):
        self.assertEqual(check(wave(fmt(),chunk(b"data",bytes(2)))+bext(0))["trailing_bytes"],610)

    def test_malformed(self):
        valid=wave(fmt(),chunk(b"data",bytes(2)),bext(0))
        for v in (valid[:-1],b"RF64"+valid[4:],wave(fmt(),fmt(),chunk(b"data",bytes(2))),
                  wave(fmt(),chunk(b"data",bytes(1))),wave(fmt(),chunk(b"data",bytes(2)),chunk(b"bext",bytes(601))),
                  wave(fmt(),chunk(b"data",bytes(2)),bext(2),bext(1)),
                  wave(fmt(),b"data\x08\x00\x00\x00\x00\x00"),wave(chunk(b"data",b"")),
                  wave(fmt(48000,1,24,3),chunk(b"data",bytes(3)))):
            with self.subTest(v=v[:30]),self.assertRaises(InvalidWave):
                check(v)
        inner=b"WAVE"+fmt()+b"data\x01\x00\x00\x00a"
        with self.assertRaisesRegex(InvalidWave,"padding"):
            check(b"RIFF"+len(inner).to_bytes(4,"little")+inner)

    def test_payload_not_read(self):
        class Guard(BytesIO):
            def read(self,n):
                assert self.tell()+n<=44 or self.tell()>=44+4096,"read audio payload"
                return super().read(n)
        raw=wave(fmt(),chunk(b"data",bytes(4096)),bext(1))
        self.assertEqual(parse(Guard(raw),len(raw))["frames"],2048)

    def test_relative_offsets_and_cli_read_only(self):
        with TemporaryDirectory() as d:
            a,b,c=(Path(d)/f"{letter}.wav" for letter in "abc")
            a.write_bytes(wave(fmt(),chunk(b"data",bytes(480)),bext(48001)))
            b.write_bytes(wave(fmt(24000),bext(36000),chunk(b"data",bytes(240))))
            c.write_bytes(wave(fmt(),chunk(b"data",bytes(2))))
            paths=[a,b,c]
            hashes=lambda: [hashlib.sha256(p.read_bytes()).digest() for p in paths]
            before=hashes()
            cmd=[executable,"-B",str(Path(__file__).with_name("inspect_wav.py"))]
            proc=run(cmd+["--same-clock",*paths],capture_output=True,check=True)
            rows=json.loads(proc.stdout)["files"]
            self.assertEqual(rows[0]["relative_start_seconds"],"0")
            self.assertEqual(rows[1]["relative_start_seconds"],"23999/48000")
            self.assertEqual(rows[1]["relative_end_seconds"],"24239/48000")
            self.assertNotIn("relative_start_seconds",rows[2])
            none=report([c],same_clock=True)
            self.assertIsNone(none["assumed_shared_clock"])
            bad=run(cmd+[a,Path(d)/"missing.wav"],capture_output=True)
            self.assertEqual(bad.returncode,1)
            self.assertIn("error",json.loads(bad.stdout)["files"][1])
            self.assertEqual(before,hashes())


if __name__=="__main__":
    unittest.main()
