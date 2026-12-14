"""Recover this piece's puzzle impressions from its recorded notes, not the score."""
import argparse
from math import cos, hypot, pi, sin
from pathlib import Path
from struct import iter_unpack
import subprocess

RATE = 24000
MIDI = (50, 57, 60, 64)
GAPS = ((0,0),(0,1),(1,1),(1,0))
CUTOFF = .0015  # Full-scale amplitude, specific to this recording.
HERE = Path(__file__).resolve().parent


def paper(source):
    pcm = subprocess.check_output(
        ["ffmpeg", "-nostdin", "-v", "error", "-i", str(Path(source).resolve()),
         "-t", "12.41", "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"])
    samples = [v/32768 for (v,) in iter_unpack("<h",pcm)]
    if len(samples)<12*RATE:
        raise ValueError("recording is too short for six impressions")
    size = int(.20*RATE)
    window = [.5-.5*cos(2*pi*k/(size-1)) for k in range(size)]
    coefficients = []
    for note in MIDI:
        theta = 2*pi*440*2**((note-69)/12)/RATE
        coefficients.append(tuple((w*cos(theta*k), w*sin(theta*k))
                                  for k,w in enumerate(window)))
    factor = 2/sum(window)
    masks = [0]*6
    strengths = []
    for beat in range(24):
        start = (beat*RATE)//2 + int(.10*RATE)
        chunk = samples[start:start+size]
        for column, pair in enumerate(coefficients):
            x = sum(v*a for v,(a,_) in zip(chunk,pair))
            y = sum(v*b for v,(_,b) in zip(chunk,pair))
            amplitude = factor*hypot(x,y)
            strengths.append(amplitude)
            if amplitude>=CUTOFF:
                masks[beat//4] |= 1 << ((beat%4)*4+column)
    return masks,strengths


def read_route(masks):
    """Nearest slides between recovered presses; no assumption about the goal."""
    ink,at = 0,(1,1)
    details = []
    seq = []
    for number,mask in enumerate(masks):
        changed = {(i//4,i%4) for i in range(16) if (mask^ink)&(1<<i)}
        if len(changed)!=3:
            raise ValueError(f"impression {number+1} does not toggle exactly three squares")
        r=min(a for a,b in changed)
        c=min(b for a,b in changed)
        footprint={(r+a,c+b) for a,b in GAPS}
        expected_gap=(r+GAPS[number%4][0],c+GAPS[number%4][1])
        if changed!=footprint-{expected_gap}:
            raise ValueError(f"impression {number+1} has the wrong footprint or orientation")
        dr,dc = r-at[0],c-at[1]
        if dr and dc:
            raise ValueError("a diagonal gap leaves the shortest slide order ambiguous")
        slides = "N"*(-dr) + "S"*dr + "W"*(-dc) + "E"*dc
        seq.append(slides+"P")
        details.append((r,c,expected_gap))
        ink,at=mask,(r,c)
    return "".join(seq),details


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording",type=Path,nargs="?",default=HERE/"ink-takes-the-light.mp3")
    args=parser.parse_args()
    masks, strengths=paper(args.recording)
    route, details=read_route(masks)
    for i, (mask,(r,c,_)) in enumerate(zip(masks,details),1):
        print(f"Impression {i}, die at {'ABC'[c]}{r+1}")
        for row in range(4):
            print("".join("#" if mask>>(row*4+col)&1 else "." for col in range(4)))
    dark=max(x for x in strengths if x<CUTOFF)
    ink=min(x for x in strengths if x>=CUTOFF)
    print(f"Quietest ink {ink:.5f}; loudest blank {dark:.5f}; threshold {CUTOFF:.5f}.")
    print("Shortest route between the heard presses:",route)


if __name__=="__main__":
    main()
