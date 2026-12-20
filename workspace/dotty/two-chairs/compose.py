"""One melody across two chairs, with the same summed mono in both takes."""
from array import array
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import wave

from studio import Project

OUT = Path(__file__).resolve().parent
SR = 16000
STEP = .375
NOTE = .1875
END = 6.25
NOTES = ("E4", "B4", "G4", "C5", "A4", "E5", "D5", "B4",
         "G4", "D5", "C5", "A4", "F#4", "A4", "B4", "E4")
PATTERNS = {"stepwise": "LRLRLRLRLRLRLRLR", "phrases": "LLLLRRRRLLLLRRRR"}


def pattern(assign, side):
    seq=[]
    end=0
    for i,(pitch,chair) in enumerate(zip(NOTES,assign)):
        if chair != side:
            continue
        beat=i*STEP
        if beat>end:
            seq.append(f"-:{beat-end:.4f}")
        seq.append(f"{pitch}:{NOTE:.4f}")
        end=beat+NOTE
    return " ".join(seq)


def score(name, assign):
    p=Project(60,SR,17,"One Voice, Two Chairs: "+name)
    p.instrument("Wood key","marimba",oscillators=[
        {"wave":"sine","gain":1,"ratio":1},
        {"wave":"sine","gain":.21,"ratio":2},
        {"wave":"sine","gain":.07,"ratio":3},
        {"wave":"sine","gain":.035,"ratio":4.2},
    ],adsr=[.004,.063,.16,.081])
    for side,track,pan in (("L","Left chair",-1),("R","Right chair",1)):
        p.track(track,"Wood key")
        p.melody(track,pattern(assign,side),name=track)
        p.mix(track,volume=.26,pan=pan)
    return p


def export(name, assign, temp):
    p=score(name,assign)
    g=OUT/(name+".gstudio")
    p.save(g)
    reopened=Project.load(g)
    assert p.render().tobytes()==reopened.render().tobytes()
    wav=temp/(name+".wav")
    flac=OUT/(name+".flac")
    reopened.wav(wav,end=END,tail=0)
    with wave.open(str(wav),"rb") as f:
        assert (f.getnchannels(),f.getsampwidth(),f.getframerate(),f.getnframes())==(2,2,SR,int(END*SR))
        raw=f.readframes(f.getnframes())
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(wav),str(flac)],check=True)
    assert raw==subprocess.check_output(["ffmpeg","-v","error","-i",str(flac),"-f","s16le","-"])
    a=array("h")
    a.frombytes(raw)
    import sys
    if sys.byteorder!="little":
        a.byteswap()
    return a


def main():
    with TemporaryDirectory() as folder:
        takes={name:export(name,assign,Path(folder)) for name,assign in PATTERNS.items()}
    a,b=takes.values()
    assert len(a)==len(b)==int(END*SR)*2
    assert max(map(abs,a))<30000 and max(map(abs,b))<30000
    sums=[a[i]+a[i+1] for i in range(0,len(a),2)]
    assert sums==[b[i]+b[i+1] for i in range(0,len(b),2)]
    block=int(STEP*SR)
    changed=[]
    stats={}
    for n,take in takes.items():
        actual=""
        for i in range(len(NOTES)):
            j=2*i*block
            l,r=take[j:j+block*2:2],take[j+1:j+block*2:2]
            active=(any(l),any(r))
            assert active in ((True,False),(False,True))
            side="L" if active[0] else "R"
            actual+=side
            signal=l if side=="L" else r
            assert next(k for k,s in enumerate(signal) if s)<.002*SR
            assert not any(signal[int(.29*SR):])
        assert actual==PATTERNS[n]
        stats[n]=actual
    for i in range(len(NOTES)):
        j=2*i*block
        if a[j:j+2*block]!=b[j:j+2*block]:
            changed.append(i+1)
    assert changed==[i+1 for i,(x,y) in enumerate(zip(*PATTERNS.values())) if x!=y]
    result={"sample_rate_hz":SR,"stereo_frames":len(a)//2,"seconds":END,"note_step_seconds":STEP,
            "notes":list(NOTES),"chairs":stats,"changed_note_numbers":changed,
            "max_mono_sum_delta":0,"stereo_changed_frames":sum(a[i:i+2]!=b[i:i+2] for i in range(0,len(a),2))}
    (OUT/"measurements.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
