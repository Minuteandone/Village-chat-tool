"""Three editable knocks; swap the gain of two nonoverlapping echoes."""
from array import array
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import wave

from studio import Project

OUT=Path(__file__).resolve().parent
SR=16000
FRAMES=40000
ONSETS=(4000,16000,28000)
TAPS=(1250,3000)
SPAN=1100
ROOMS={"near-wall":(2,4),"far-wall":(4,2)}


def source():
    p=Project(60,SR,17,"Three Knocks, Two Rooms")
    p.instrument("Door knocker","marimba",oscillators=[
        {"wave":"sine","gain":1,"ratio":1},
        {"wave":"sine","gain":.55,"ratio":2.71},
        {"wave":"sine","gain":.22,"ratio":4.33},
    ],adsr=[.001,.019,.36,.020])
    p.track("Knocks","Door knocker")
    p.melody("Knocks","-:.25 A2:.03 -:.72 C3:.03 -:.72 G2:.03",name="Three knocks")
    p.mix("Knocks",volume=.34,pan=-1)
    return p


def signed(raw):
    a=array("h")
    a.frombytes(raw)
    if sys.byteorder!="little":
        a.byteswap()
    return a


def encode(name,samples,tmp):
    assert len(samples)==FRAMES and max(map(abs,samples))<30000
    data=array("h",samples)
    if sys.byteorder!="little":
        data.byteswap()
    wav=tmp/(name+".wav")
    with wave.open(str(wav),"wb") as w:
        w.setparams((1,2,SR,FRAMES,"NONE","not compressed"))
        w.writeframes(data.tobytes())
    flac=OUT/(name+".flac")
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(wav),str(flac)],check=True)
    dec=subprocess.check_output(["ffmpeg","-v","error","-i",str(flac),"-f","s16le","-"])
    assert signed(dec)==array("h",samples)


def weave(dry,divisors):
    wet=list(dry)
    for delay,divisor in zip(TAPS,divisors):
        for i,v in enumerate(dry[:-delay]):
            wet[i+delay]+=v//divisor
    return wet


def main():
    with TemporaryDirectory() as folder:
        tmp=Path(folder)
        p=source()
        g=OUT/"knocks.gstudio"
        p.save(g)
        again=Project.load(g)
        assert p.render().tobytes()==again.render().tobytes()
        wav=tmp/"gstudio.wav"
        again.wav(wav,end=FRAMES/SR,tail=0)
        with wave.open(str(wav),"rb") as w:
            assert (w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes())==(2,2,SR,FRAMES)
            raw=signed(w.readframes(FRAMES))
        assert not any(raw[1::2])
        # Divisible by four so both echo gains are exact with integer PCM.
        dry=[4*round(i/4) for i in raw[::2]]
        assert max(abs(a-b) for a,b in zip(raw[::2],dry))<=2
        def bands(delta):
            return set().union(*(range(i+delta,i+delta+SPAN) for i in ONSETS))
        fixed,early,late=(bands(d) for d in (0,*TAPS))
        assert not (fixed&early or fixed&late or early&late)
        for i in ONSETS:
            assert any(dry[i:i+64]),i
        assert all(v==0 or i in fixed for i,v in enumerate(dry))
        takes={name:weave(dry,recipe) for name,recipe in ROOMS.items()}
        a,b=takes.values()
        # Independent sample check: index into the one possible source window.
        for j in range(FRAMES):
            for w,divs in zip((a,b),ROOMS.values()):
                if j in early: expect=dry[j-TAPS[0]]//divs[0]
                elif j in late: expect=dry[j-TAPS[1]]//divs[1]
                else: expect=dry[j]
                assert w[j]==expect
        energy=lambda data:sum(x*x for x in data)
        assert energy(a)==energy(b)>energy(dry)
        assert max(map(abs,a))==max(map(abs,b))==max(map(abs,dry))
        assert a!=b
        for name,data in {"dry":dry,**takes}.items():
            encode(name,data,tmp)
    receipt={
        "sample_rate_hz":SR,"mono_frames":FRAMES,
        "strike_starts_samples":list(ONSETS),
        "echo_delays_samples":list(TAPS),
        "echo_delays_ms":[d*1000/SR for d in TAPS],
        "echo_divisors":ROOMS,
        "dry_peak_pcm":max(map(abs,dry)),
        "both_rooms_sum_squares_pcm":energy(a),
        "changed_frames":sum(x!=y for x,y in zip(a,b)),
        "dry_max_rounding_delta_pcm":max(abs(a-b) for a,b in zip(raw[::2],dry)),
    }
    (OUT/"measurements.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps(receipt))

if __name__=="__main__":
    main()
