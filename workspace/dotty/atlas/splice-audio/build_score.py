"""Render a controlled listening demo of an unchanged and a shifted beat."""
from argparse import ArgumentParser
import math
from pathlib import Path
from struct import iter_unpack
import wave

RATE = 24000
FRAMES_PER_STEP = RATE // 2  # 120 quarter notes/minute
PASSES = (
    ("A Slow then fast", 0, (2, 4, 5)),
    ("B Straight three in five", 12, (2, 4, 5)),
    ("C Fast then slow", 24, (2, 3, 5)),
)


def check_pcm(audio):
    with wave.open(str(audio), "rb") as fp:
        assert (fp.getframerate(), fp.getnchannels(), fp.getsampwidth()) == (RATE,2,2)
        pcm = fp.readframes(fp.getnframes())
    width = 4 * FRAMES_PER_STEP
    clips = [pcm[start * width : (start+10) * width] for _,start,_ in PASSES]
    a,b,c = clips
    assert len(a) == len(b) == len(c) == 10*width
    assert a == b, "The two exact splices must produce identical samples."
    assert [i+1 for i in range(10) if a[i*width:(i+1)*width] != c[i*width:(i+1)*width]] == [3,4,8,9]
    get = lambda x,k: x[(k-1)*width : k*width]
    assert get(a,3) == get(c,4) and get(a,4) == get(c,3)
    assert get(a,8) == get(c,9) and get(a,9) == get(c,8)
    for k in (10,11,22,23):
        assert not any(pcm[k*width:(k+1)*width]), "Leave a full two-step pause."
    peak = max(abs(s) for (s,) in iter_unpack("<h",pcm))
    rms = math.sqrt(sum(s*s for (s,) in iter_unpack("<h",pcm))/(len(pcm)//2))
    assert .1 < peak/32768 < .9 and rms > 64
    print(f"A and B identical across {len(a)//4:,} frames. In C only steps 3 and 4 swap in each repetition. Peak {peak/32768:.3f}.")


def render(out):
    from studio import Project

    out.mkdir(parents=True, exist_ok=True)
    p = Project(120, RATE, 13, "One seam, two directions")
    with p.transaction():
        p.instrument("Wood knock", "marimba", oscillators=[
            {"wave":"sine","gain":.8},{"wave":"sine","ratio":2.81,"gain":.20},
            {"wave":"sine","ratio":5.12,"gain":.075},
        ], adsr=[.001,.079,.03,.052])
        p.instrument("Time bead", "marimba", oscillators=[
            {"wave":"sine","gain":.75},{"wave":"sine","ratio":1.87,"gain":.09},
        ], adsr=[.001,.022,.0,.018])
        p.track("Knocks", "Wood knock")
        p.track("Clock", "Time bead")
        p.mix("Knocks", volume=.78)
        p.mix("Clock", volume=.20)
        p.pattern("Five time beads", 5)
        for i in range(5):
            p.note("Five time beads","A5",i,duration=.045,velocity=.65)
        for label, start, steps in PASSES:
            p.pattern(label, 5)
            for step in steps:
                p.note(label,"D3",step-1,duration=.19,velocity=.84)
            p.place("Knocks",label,at=start,repeat=2)
            p.place("Clock","Five time beads",at=start,repeat=2)
            p.marker(label,start)
            p.section(label,start,start+10)
    project, wav = out / "one-seam.gstudio", out / "one-seam.wav"
    p.save(project)
    p.wav(wav)
    reopened = Project.load(project)
    timing = reopened.timing()
    found = sorted(n["at"] for n in timing["notes"] if n["track"]=="Knocks")
    want = [start + repeat + step-1 for _,start,steps in PASSES
            for repeat in (0,5) for step in steps]
    assert found == want
    retry = out / "verify.wav"
    reopened.wav(retry)
    assert retry.read_bytes() == wav.read_bytes()
    retry.unlink()
    check_pcm(wav)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, nargs="?", default=Path("out"))
    render(parser.parse_args().out)
