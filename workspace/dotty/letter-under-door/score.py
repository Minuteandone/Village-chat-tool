"""Build Letter Under the Door with GPT Studio, then pack exact PCM mid/side."""
import hashlib
import json
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory
import wave

from studio import Project

RATE, BPM, BEATS = 16000, 120, 16
TAPS = (6.25, 7.5, 8.25, 9.5, 10.25, 11.5, 12.25, 13.5, 14.25, 15.5)
MELODY = (
    (0,"F4",.52),(.75,"A4",.38),(1.5,"G4",.75),(2.75,"D4",.66),
    (4,"F4",.46),(4.75,"C5",.57),(5.75,"Bb4",.35),(6.5,"A4",.43),
    (7.25,"G4",.62),(8.5,"D5",.4),(9,"C5",.57),(10,"A4",.64),
    (11.5,"G4",.45),(12.25,"E4",.58),(13.25,"F4",.46),(14,"A4",.68),
    (15,"F4",.84),
)


def project(side):
    p=Project(BPM,RATE,511,'Letter Under the Door')
    voices=(
        ("Paper reed",[(1,.53,"sine"),(2.002,.19,"sine"),(3.01,.1,"triangle")],[.014,.07,.48,.07],.62),
        ("Lamp bass",[(1,.6,"sine"),(2.01,.24,"sine")],[.04,.14,.43,.08],.37),
    ) if not side else (
        ("Door tap",[(1,.54,"sine"),(2.79,.23,"sine"),(5.19,.13,"triangle")],[.001,.036,.14,.037],.54),
    )
    with p.transaction():
        p.settings(master=.78)
        for label,oscs,env,volume in voices:
            p.instrument(label,"flute",
                         oscillators=[dict(wave=w,ratio=k,gain=g) for k,g,w in oscs],
                         adsr=env,vibrato=0)
            p.track(label,label)
            p.mix(label,volume=volume,pan=0)
            p.pattern(label,length=BEATS)
            p.place(label,label)
        if side:
            for i,b in enumerate(TAPS):
                p.note("Door tap","C4" if i%2 else "F3",b,.065,velocity=.65 if i%2 else .9)
        else:
            for t,n,duration in MELODY:
                p.note("Paper reed",n,t,duration,velocity=.75)
            for t,ns in [(0,("F2","C3")),(4,("Bb2","F3")),(8,("D3","A3")),(12,("F2","C3"))]:
                for n in ns:
                    p.note("Lamp bass",n,t,3.55,velocity=.61)
        p.marker("First tap",TAPS[0])
    return p


def data(path,channels):
    with wave.open(str(path),"rb") as source:
        assert (source.getframerate(),source.getnchannels(),source.getsampwidth())==(RATE,channels,2)
        return source.readframes(source.getnframes())


def write(path,channels,body):
    with wave.open(str(path),"wb") as target:
        target.setparams((channels,2,RATE,0,"NONE",""))
        target.writeframes(body)


def render(p,root,name,tmp):
    native=root/(name+".gstudio")
    p.save(native)
    sound=tmp/(name+".wav")
    p.wav(sound,tail=.25)
    raw=data(sound,2)
    clone=Project.load(native)
    clone.wav(sound,tail=.25)
    assert clone.data==p.data and data(sound,2)==raw
    frames=list(struct.iter_unpack("<hh",raw))
    assert all(l==r for l,r in frames)
    return [l for l,_ in frames]


def packs(root,tmp,m,s):
    assert len(m)==len(s)
    mono=struct.pack(f"<{len(m)}h",*m)
    combined=bytearray()
    for a,b in zip(m,s):
        combined.extend(struct.pack("<hh",a+b,a-b))
    sources={"room-stereo":(2,bytes(combined)),"one-speaker":(1,mono)}
    restored={}
    for label,(channels,raw) in sources.items():
        wav=tmp/"pack.wav"
        write(wav,channels,raw)
        flac=root/(label+".flac")
        subprocess.run(["ffmpeg","-y","-v","error","-i",str(wav),"-map_metadata","-1",
                        "-compression_level","12",str(flac)],check=True)
        restored[label]=subprocess.check_output(["ffmpeg","-v","error","-i",str(flac),"-f","s16le","-"])
        assert restored[label]==raw
    return restored


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as temp:
        tmp=Path(temp)
        m=render(project(False),out,"melody-and-bass",tmp)
        s=render(project(True),out,"door-taps",tmp)
        restored=packs(out,tmp,m,s)
    stereo=list(struct.iter_unpack("<hh",restored["room-stereo"]))
    mono=list(v for v, in struct.iter_unpack("<h",restored["one-speaker"]))
    assert len(mono)==len(stereo)==132000
    assert mono==m and all(l+r==2*v for (l,r),v in zip(stereo,mono))
    assert all(l-r==2*v for (l,r),v in zip(stereo,s))
    assert max(max(abs(l),abs(r)) for l,r in stereo)<26000
    starts=[round(t*RATE*60/BPM) for t in TAPS]
    assert all(v==0 for v in s[:starts[0]])
    for start in starts:
        assert any(v!=0 for v in s[start:start+RATE//100])
        assert not any(s[start+RATE//9:start+RATE//5])
    outside=[v for i,v in enumerate(s) if not any(0<=i-start<RATE//9 for start in starts)]
    assert not any(outside)
    stats={"frames":len(mono),"sample_rate":RATE,"tap_frames":starts,
           "unequal_stereo_frames":sum(l!=r for l,r in stereo),
           "tap_sample_peak":max(abs(v) for v in s),
           "pcm_sha256":{k:hashlib.sha256(v).hexdigest() for k,v in restored.items()}}
    (out/"timing.json").write_text(json.dumps(stats,indent=2)+"\n")
    print(stats)


if __name__=="__main__":
    import sys
    build(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent)
