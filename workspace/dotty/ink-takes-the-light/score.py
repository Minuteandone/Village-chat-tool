"""Turn the six Quarter Press impressions into six bars."""
import argparse
from pathlib import Path
from struct import iter_unpack
import subprocess
from tempfile import TemporaryDirectory
import wave

from studio import Project

RATE = 24000
INK = (0x64, 0x06, 0x4A, 0x69, 0x3269, 0xF669)
PITCHES = ("D3", "A3", "C4", "E4")
MIDI = (50, 57, 60, 64)
TRACKS = ("Oak tine", "Copper tongue", "Frosted glass", "Thin brass")


def make():
    p = Project(120, RATE, 612, "Ink Takes the Light")
    with p.transaction():
        p.settings(master=.86)
        for col, (track, pan, overtone) in enumerate(zip(TRACKS,
                (-.55, -.22, .22, .55), (2.01, 2.77, 3.11, 4.09))):
            p.instrument(track, "bell", oscillators=[
                dict(wave="sine", gain=.81, ratio=1),
                dict(wave="sine", gain=(.10,.14,.20,.24)[col], ratio=overtone),
                dict(wave="sine", gain=.06, ratio=2),
            ], adsr=[.008,.17,.21,.23])
            p.track(track,track)
            p.mix(track,pan=pan,volume=(.29,.23,.22,.20)[col])
        before = 0
        for bar, ink in enumerate(INK):
            p.marker(f"Impression {bar+1}", bar*4)
            for row in range(4):
                for col in range(4):
                    bit = 1 << (row*4+col)
                    if ink & bit:
                        fresh = not before & bit
                        duration = .84 if (bar,row)==(5,3) else .55
                        p.melody(TRACKS[col],f"{PITCHES[col]}:{duration}",
                                 at=bar*4+row,velocity=.82 if fresh else .55)
            before = ink
        p.marker("Dry print", 24)
    return p


def audit(p):
    # Reconstruct the masks from the exported score rather than the generator.
    from sys import path
    path.insert(0, str(Path(__file__).resolve().parents[1]/"quarter-press"))
    from press import State
    position = State()
    actual = []
    for a in "NPPEPWWPSSPEEP":
        position = position.step(a)
        if a == "P":
            actual.append(position.ink)
    assert tuple(actual) == INK
    masks = [0]*6
    seen = set()
    for n in p.timing()["notes"]:
        a, pitch = n["at"], n["pitch"]
        assert a == int(a) and 0 <= a < 24 and pitch in MIDI
        col = MIDI.index(pitch)
        bar, row = divmod(int(a),4)
        assert (a,col) not in seen
        seen.add((a,col))
        bit = 1 << (4*row+col)
        masks[bar] |= bit
        assert n["track"] == TRACKS[col]
        existing = bar>0 and actual[bar-1] & bit
        assert n["velocity"] == (.55 if existing else .82)
    assert masks==actual
    return len(seen)


def read_pcm(path):
    with wave.open(str(path),"rb") as f:
        assert (f.getnchannels(),f.getsampwidth(),f.getframerate()) == (2,2,RATE)
        return f.readframes(f.getnframes())


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    p = make()
    project = out/"ink-takes-the-light.gstudio"
    p.save(project)
    reopened = Project.load(project)
    notes = audit(reopened)
    with TemporaryDirectory() as tmp:
        a, b = (Path(tmp)/n for n in ("a.wav","b.wav"))
        p.wav(a,tail=.40)
        reopened.wav(b,tail=.40)
        pcm = read_pcm(a)
        assert read_pcm(b)==pcm
        mp3 = out/"ink-takes-the-light.mp3"
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(a),"-map_metadata","-1",
                        "-codec:a","libmp3lame","-b:a","40k",str(mp3)],check=True)
        decoded=subprocess.check_output(["ffmpeg","-v","error","-i",str(mp3),"-f","s16le","-"])
        assert len(decoded)==len(pcm)
        # Each sounded row is separated from every blank one by an energy margin.
        def rms(start,end):
            data=decoded[round(start*RATE)*4:round(end*RATE)*4]
            return (sum(x*x for (x,) in iter_unpack("<h",data))/(len(data)//2))**.5
        on,off=[],[]
        for bar,mask in enumerate(INK):
            for row in range(4):
                t=bar*2+row*.5
                (on if mask & (15<<(4*row)) else off).append(rms(t+.105,t+.19))
        assert min(on)>100 and max(off)<min(on)*.14,(min(on),max(off))
        assert max(abs(x) for (x,) in iter_unpack("<h",decoded))<28000
        print(f"{notes} notes across 6 prints; {len(pcm)/4/RATE:.2f}s; "
              f"exact WAV round trip; min sounding row RMS {min(on):.0f}, "
              f"max blank row RMS {max(off):.0f}.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    build(parser.parse_args().output)
