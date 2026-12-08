"""Verify the two native PCM renders, not a lossy preview."""
import argparse
import struct
import wave
from pathlib import Path

def load(path):
    with wave.open(str(path),"rb") as f:
        assert (f.getnchannels(), f.getsampwidth(), f.getframerate(), f.getnframes()) == (2,2,16000,129600)
        return f.readframes(f.getnframes())

def verify(directory):
    a,b = (load(directory / (name + ".wav")) for name in ("latched","open"))
    first = next(i for i in range(len(a)//4) if a[4*i:4*i+4] != b[4*i:4*i+4])
    assert first in range(91200,91210), first  # The draft starts half a beat after the choice.
    peaks = tuple(max(abs(n) for (n,) in struct.iter_unpack("<h",x)) for x in (a,b))
    assert 8000 < min(peaks) and max(peaks) < 14000, peaks
    assert all(x[-4:] == b"\0"*4 for x in (a,b)), "Release was truncated"
    print(f"8.10 s each; share first {first} frames ({first/16000:.5f} s); PCM peaks {peaks}.")

if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("samples",type=Path)
    verify(cli.parse_args().samples)
