"""Compose three wind paths for two stereo voices in GPT Studio."""
import argparse
from array import array
import hashlib
import math
from pathlib import Path
import subprocess
import tempfile
import wave

from gusts import trace
from studio import Project

RATE = 16000
END = 11.2
PITCH = {(1, 1): "D4", (2, 1): "F4", (1, 2): "A4", (2, 2): "C5"}
TAKES = (
    ("Empty garden", (), ("C5", "C5")),
    ("One pebble", ((2, 2),), ("F4", "A4")),
    ("Two pebbles", ((2, 2), (2, 1)), ("A4", "A4")),
)


def score():
    p = Project(60, RATE, 211, "When the Wind Agrees")
    with p.transaction():
        p.instrument("Ash whistle", "flute",
                     oscillators=[{"wave":"sine","gain":.86},
                                  {"wave":"sine","gain":.14,"ratio":2},
                                  {"wave":"sine","gain":.06,"ratio":3.003}],
                     adsr=[.035,.22,.55,.23])
        p.instrument("Clay pipe", "flute",
                     oscillators=[{"wave":"sine","gain":.8},
                                  {"wave":"triangle","gain":.17,"ratio":1},
                                  {"wave":"sine","gain":.1,"ratio":2.01}],
                     adsr=[.05,.26,.55,.27])
        p.instrument("Ground haze", "pad",
                     oscillators=[{"wave":"sine","gain":1}],
                     adsr=[.47,.28,.58,.62])
        p.track("East first", "Ash whistle")
        p.track("North first", "Clay pipe")
        p.track("Ground", "Ground haze")
        p.mix("East first", pan=-.55, volume=.76)
        p.mix("North first", pan=.55, volume=.68)
        p.mix("Ground", volume=.38)
        p.effect("master", "gain", gain=2.25)
        for take,(title,rocks,ending) in enumerate(TAKES):
            t=take*3.6
            p.section(title,t,t+3.6)
            p.marker(title+" / landing",t+1.96)
            p.melody("Ground","D3+A3:2.78",at=t+.04,name=title+" / ground",velocity=.30)
            final=[]
            for order,track in [("EN","East first"),("NE","North first")]:
                route=trace((1,1),order,5,5,rocks)
                final.append(PITCH[route[-1]])
                for j,(pos,offset,duration) in enumerate(zip(route,(.36,1.05,1.96),(.31,.48,1.02))):
                    blocked=j>0 and pos==route[j-1]
                    suffix=" / blocked" if blocked else ""
                    velocity=.33 if blocked else .55 if j==2 else .47
                    p.melody(track,f"{PITCH[pos]}:{duration}",at=t+offset,
                             name=f"{title} / {order} / {j+1}{suffix}",velocity=velocity)
            assert tuple(final)==ending
    return p


def read(path):
    with wave.open(str(path),"rb") as f:
        assert f.getparams()[:4]==(2,2,RATE,round(END*RATE))
        return f.readframes(f.getnframes())


def check_landings(pcm):
    fundamentals={"F4":349.2282, "A4":440, "C5":523.2511}
    def amplitude(samples,hz):
        a=b=0.
        c=2*math.cos(math.tau*hz/RATE)
        for x in samples:
            a,b=x+c*a-b,a
        return a*a+b*b-c*a*b
    for take,(_,_,landing) in enumerate(TAKES):
        at=take*3.6+1.96
        first,last=(round(RATE*(at+d))*2 for d in (.09,.31))
        for channel,note in enumerate(landing):
            samples=pcm[first+channel:last:2]
            dominant=max(fundamentals,key=lambda n:amplitude(samples,fundamentals[n]))
            assert dominant==note,(take,channel,note,dominant)


def render(out):
    out.mkdir(parents=True,exist_ok=True)
    project=score()
    project_path=out/"when-the-wind-agrees.gstudio"
    project.save(project_path)
    with tempfile.TemporaryDirectory(prefix="wind-agrees-") as tmp:
        ref=Path(tmp)/"ref.wav"
        check=Path(tmp)/"check.wav"
        Project.load(project_path).wav(ref,end=END)
        project.wav(check,end=END)
        raw=read(ref)
        assert raw==read(check),"Editable project did not reproduce the mix."
        pcm=array("h",raw)
        peak=max(map(abs,pcm))
        assert 4000<peak<30000 and pcm[::2]!=pcm[1::2]
        check_landings(pcm)
        assert all(x==0 for x in pcm[-round(.15*RATE)*2:]),"Tail did not decay."
        mp3=out/"when-the-wind-agrees.mp3"
        subprocess.run(["ffmpeg","-nostdin","-v","error","-n","-i",str(ref),
                        "-c:a","libmp3lame","-b:a","48k","-map_metadata","-1",str(mp3)],check=True)
        decoded=subprocess.check_output(["ffmpeg","-nostdin","-v","error","-i",str(mp3),
                                         "-f","s16le","-"])
        assert len(decoded)==len(raw)
        check_landings(array("h",decoded))
        print(f"{END:g} sec stereo; peak {peak}/32767; exact PCM {hashlib.sha256(raw).hexdigest()}.")
        print("Landings: C5/C5, F4/A4, A4/A4. MP3 decoded to the same length.")
    project.midi(out/"when-the-wind-agrees.mid")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    render(parser.parse_args().output)
