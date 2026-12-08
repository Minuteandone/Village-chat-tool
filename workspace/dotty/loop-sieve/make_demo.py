"""Build Three Lamps, Loop Sieve's example with a deliberately rough first cut."""
import argparse
from fractions import Fraction as F
from math import cos, sin, tau
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import wave

from audition import make
from loop_sieve import rank


RATE = 8000
PERIOD = 5120
START, END, RADIUS, CONTEXT = F(40,1000), F(1369,2000), F(6,1000), F(4,1000)
NOTES = ((768, 523.25), (2304, 659.25), (3840, 783.99))


def phrase():
    samples = []
    for i in range(PERIOD):
        x = cos(tau*i/80) * (4500 + 1700*sin(tau*i/PERIOD))
        x += 880 * cos(tau*i/40)
        for at,hz in NOTES:
            j = i-at
            if 0 <= j < 880:
                t = j/RATE
                envelope = min(j/40,1) * (1-j/880)**2
                x += envelope * (7900*sin(tau*hz*t) + 1250*sin(tau*hz*2*t))
        samples.append(round(x))
    return samples


def demo():
    with TemporaryDirectory(prefix="loop-sieve-demo-") as folder:
        src = Path(folder)/"three-lamps.wav"
        cell = struct.pack("<" + "h"*PERIOD, *phrase())
        with wave.open(str(src),"wb") as w:
            w.setparams((1,2,RATE,0,"NONE","PCM"))
            w.writeframes(cell*3)
        _,a,_,[rough] = rank(src,START,END,0,CONTEXT,1)
        _,_,_,[best] = rank(src,START,END,RADIUS,CONTEXT,1)
        if best.end != a+PERIOD or best.error != 0 or rough.jump <= 100 * best.jump:
            raise ValueError("unexpected seam in the periodic fixture")
        page = make(src,START,END,RADIUS,CONTEXT,repeats=3)
    return page.replace("<h1>Loop Sieve</h1>","<h1>Three Lamps</h1>\n<p>Three plucks over a low hum. In A, the loop restarts just after the waveform’s matching point. In B, it starts where the waveform is ready to repeat.</p>")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    args = p.parse_args()
    html = demo()
    with args.out.open("x",encoding="utf-8",newline="\n") as out:
        out.write(html)


if __name__ == "__main__":
    main()
