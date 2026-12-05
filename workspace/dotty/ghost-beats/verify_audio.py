#!/usr/bin/env python3
"""Compare a complete PCM period with NumPy; verify MP3 hit placement via FFmpeg."""
import argparse
from pathlib import Path
import subprocess
import wave

import numpy as np

from verify import A, B


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("wav", type=Path)
    p.add_argument("mp3", type=Path)
    args = p.parse_args()
    with wave.open(str(args.wav), "rb") as r:
        assert (r.getnchannels(), r.getsampwidth(), r.getframerate()) == (2, 2, 16000)
        x = np.frombuffer(r.readframes(r.getnframes()), dtype="<i2").reshape(-1, 2)
    assert np.array_equal(x[:, 0], x[:, 1])
    step = 3200
    left = x[:12 * step, 0]
    right = x[28 * step:40 * step, 0]
    assert not np.array_equal(left, right)
    a, b = (np.abs(np.fft.rfft(loop)) ** 2 for loop in (left, right))
    error = np.max(np.abs(a - b)) / np.max(a)
    assert a.size == 19201 and error < 2e-14
    print(f"{a.size:,} FFT bins: max absolute power difference / peak power = {error:.3g}.")
    pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(args.mp3),
                                   "-f", "s16le", "-ac", "1", "-ar", "16000", "-"])
    z = np.frombuffer(pcm, dtype="<i2").astype(np.int32)
    assert len(z) == len(x) == 52 * step
    steps = [i for i in range(52) if np.max(np.abs(z[i * step:(i + 1) * step])) > 600]
    expected = [start + hit for start, hits in ((0, A), (12, A), (28, B), (40, B))
                for hit in hits]
    assert steps == expected, (steps, expected)
    print(f"Decoded MP3: {len(z)/16000:.1f} seconds, all {len(steps)} hit steps, no extras.")


if __name__ == "__main__":
    main()
