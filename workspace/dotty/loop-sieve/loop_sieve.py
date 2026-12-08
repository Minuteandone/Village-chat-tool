"""Rank nearby WAV loop endpoints without modifying the source."""
import argparse
from array import array
from dataclasses import dataclass
from fractions import Fraction
import heapq
from math import sqrt
from pathlib import Path
import sys
import wave


@dataclass(frozen=True)
class Candidate:
    end: int
    error: int
    context_samples: int
    jump: int

    @property
    def rms(self):
        return sqrt(self.error / self.context_samples) / 32768


def frames(seconds, rate):
    return round(seconds * rate)


def seconds(text):
    try:
        t = Fraction(text)
    except (ValueError, ZeroDivisionError) as exc:
        raise argparse.ArgumentTypeError("expected seconds as a number") from exc
    if not 0 <= t <= 86400:
        raise argparse.ArgumentTypeError("seconds must be in [0, 86400]")
    return t


def read_values(w, frame, count):
    w.setpos(frame)
    raw = w.readframes(count)
    if len(raw) != count * w.getnchannels() * 2:
        raise ValueError("WAV is truncated near the requested cut")
    samples = array("h")
    samples.frombytes(raw)
    if sys.byteorder != "little":
        samples.byteswap()
    return samples


def rank(path, start, target, radius, context, limit=5):
    """Times in seconds; return rate, start frame, comparison count, and candidates."""
    if not 1 <= limit <= 50:
        raise ValueError("limit must be between 1 and 50")
    if not 0 <= radius <= Fraction(1, 4) or not 0 < context <= Fraction(1, 20):
        raise ValueError("radius must be 0–0.25 seconds; context must be above 0 and at most 0.05")
    with wave.open(str(path), "rb") as w:
        rate, channels = w.getframerate(), w.getnchannels()
        if w.getsampwidth() != 2 or channels not in (1, 2) or not 1 <= rate <= 96000:
            raise ValueError("use mono or stereo 16-bit PCM WAV at up to 96 kHz")
        a, b = (frames(v, rate) for v in (start, target))
        r, n = frames(radius, rate), max(1, frames(context, rate))
        if not n <= a < b <= w.getnframes() - n or b - a < 2*n:
            raise ValueError("both cuts need audio on either side; the loop must be at least twice the context duration")
        low = max(a + 2*n, b-r)
        high = min(w.getnframes()-n, b+r)
        count = high-low+1
        size = 2*n*channels
        if count * size > 24_000_000:
            raise ValueError("too many comparisons; reduce the radius or context")
        left = read_values(w, a-n, 2*n)
        sweep = read_values(w, low-n, high-low+2*n)
    pivot = n*channels
    window = memoryview(sweep)

    def scores():
        for endpoint in range(low, high+1):
            j = (endpoint-low)*channels
            cost = sum((x-y)**2 for x,y in zip(left,window[j:j+size]))
            i = j+pivot-channels
            jump = max(abs(left[pivot+c]-sweep[i+c]) for c in range(channels))
            yield Candidate(endpoint,cost,size,jump)

    # Primary match uses both channels and both sides of the seam, not just a zero crossing.
    # Prefer closer durations on exact ties; then the earlier endpoint for stability.
    best = heapq.nsmallest(limit,scores(),key=lambda q:(q.error,abs(q.end-b),q.end))
    return rate,a,count,best


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("wav", type=Path)
    p.add_argument("--start", required=True, type=seconds, help="fixed loop start in seconds, inside the recording")
    p.add_argument("--end", required=True, type=seconds, help="approximate loop end in seconds")
    p.add_argument("--radius", type=seconds, default="0.01", help="seconds either side of the end (default 0.01)")
    p.add_argument("--context", type=seconds, default="0.004", help="seconds either side of each cut (default 0.004)")
    p.add_argument("--limit", type=int, default=5, help="number of endpoints to show")
    args = p.parse_args()
    try:
        rate,a,count,best = rank(args.wav,args.start,args.end,args.radius,args.context,args.limit)
    except (OSError, EOFError, ValueError, wave.Error) as exc:
        p.exit(1,f"Loop Sieve: {exc}\n")
    target = frames(args.end,rate)
    print(f"Start frame {a} · {a/rate:.6f}s · compared {count} endpoints · end is exclusive")
    print("End frame    End seconds    Offset frames    Context RMS    Wrap step (PCM)")
    for q in best:
        print(f"{q.end:9d}    {q.end/rate:11.6f}    {q.end-target:+13d}    {q.rms:11.6f}    {q.jump:15d}")


if __name__ == "__main__":
    main()
