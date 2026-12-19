"""Foley cue for a marble on wood, a folded card, and a metal tray."""
from array import array
import json
from pathlib import Path
import subprocess
import wave

from studio import Project

OUT = Path(__file__).resolve().parent
SR = 16000
WOOD = [.22, .39, .53, .65]
BRIDGE = [.74, .791, .833, .870, .902, .930, .954]
RIM = 1.017


def timed(times, pitches, durations):
    tokens, tick = [], 0.0
    for t, p, span in zip(times, pitches, durations, strict=True):
        if t > tick:
            tokens.append(f"-:{t-tick:.6f}")
        tokens.append(f"{p}:{span:.6f}")
        tick = t + span
    return " ".join(tokens)


def orchestra(bridge):
    p = Project(60, SR, 604, f"One Dry Rattle: {bridge}")
    p.instrument("Oak", "marimba", oscillators=[
        {"wave":"sine","gain":1,"ratio":1},
        {"wave":"sine","gain":.23,"ratio":2.55},
        {"wave":"sine","gain":.14,"ratio":3.89}], adsr=[.003,.026,.05,.03])
    p.instrument("Paper crease","marimba",oscillators=[
        {"wave":"noise","gain":.75,"ratio":1},
        {"wave":"triangle","gain":.10,"ratio":1.35}], adsr=[.001,.008,.02,.008])
    p.instrument("Tray rim","marimba", oscillators=[
        {"wave":"sine","gain":1,"ratio":1},
        {"wave":"sine","gain":.21,"ratio":2.37},
        {"wave":"sine","gain":.13,"ratio":3.22},
        {"wave":"sine","gain":.09,"ratio":4.83}], adsr=[.002,.20,.13,.48])
    for key, kind in (("Approach","Oak"),("Arrival","Tray rim"),("Crossing","Paper crease" if bridge=="card" else "Oak")):
        p.track(key,kind)
    p.melody("Approach",timed(WOOD,["D4","C4","A3","G3"],[.04]*4), name="Four wood contacts")
    p.melody("Arrival",timed([RIM],["D6"],[.32]),name="Unchanged rim strike")
    p.melody("Crossing",timed(BRIDGE,["C5","C5","B4","D5","C5","B4","C5"],[.009]*7),name="Seven contacts, same times")
    p.mix("Approach",volume=.76,pan=-.63)
    p.mix("Arrival",volume=.92,pan=.58)
    p.mix("Crossing",volume=.56 if bridge=="card" else .42,pan=-.04)
    return p


def export(name,p):
    project,wav,flac=(OUT/(name+s) for s in (".gstudio",".wav",".flac"))
    p.save(project)
    q=Project.load(project)
    assert p.render().tobytes()==q.render().tobytes(), name
    q.wav(wav, end=2.0, tail=0)
    with wave.open(str(wav),"rb") as f:
        assert (f.getnchannels(),f.getsampwidth(),f.getframerate(),f.getnframes())==(2,2,SR,2*SR)
        pcm=f.readframes(f.getnframes())
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(wav),str(flac)],check=True)
    assert pcm==subprocess.check_output(["ffmpeg","-v","error","-i",str(flac),"-f","s16le","-"])
    wav.unlink()
    result=array("h")
    result.frombytes(pcm)
    return result


def main():
    a,b=(export(kind,orchestra(kind)) for kind in ("card","wood"))
    changed=[i for i in range(len(a)//2) if a[2*i:2*i+2]!=b[2*i:2*i+2]]
    assert changed and changed[0]>=round(BRIDGE[0]*SR) and changed[-1]<round(RIM*SR)
    assert a[2*round(RIM*SR):]==b[2*round(RIM*SR):]
    assert max(map(abs,a+b))<30000
    def channel_energy(data, lo, hi):
        part=data[2*round(lo*SR):2*round(hi*SR)]
        return [sum(v*v for v in part[c::2]) for c in (0,1)]
    approach=channel_energy(a,0,BRIDGE[0])
    ring=channel_energy(a,RIM,2)
    assert approach[0]>approach[1]>0 and ring[1]>ring[0]>0
    report={"approach_energy_lr":approach,"rim_energy_lr":ring,"sample_rate":SR,"frames":len(a)//2,"first_changed_frame":changed[0],
            "last_changed_frame":changed[-1],"changed_frames":len(changed),
            "approach_seconds":WOOD,"crossing_seconds":BRIDGE,"fixed_rim_onset_seconds":RIM,
            "peaks_pcm":{"card":max(map(abs,a)),"wood":max(map(abs,b))}}
    (OUT/"measurements.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report))


if __name__=="__main__":
    main()
