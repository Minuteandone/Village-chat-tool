"""Make original test pulses with known metadata, then audition two interpretations."""
import argparse
from fractions import Fraction
import json
from math import pi, sin
from pathlib import Path
import struct
import subprocess
import wave
from inspect_wav import report

OUT_RATE=24000
# Name, WAV rate, stored reference, frequency.
EVENTS=(("wood",48000,0,294),("glass",24000,24000,659),
        ("reed",48000,36000,392),("unplaced",24000,None,523))
WANT={
    "file-rate":{"wood":0,"reed":18000,"glass":24000},
    "48k-hypothesis":{"wood":0,"glass":12000,"reed":18000},
}


def chunk(name,data):
    return struct.pack("<4sI",name,len(data))+data+(b"\0" if len(data)%2 else b"")


def tone(freq,rate,phase=0):
    n=rate//8
    return [round(8500*sin(pi*i/(n-1))**2*(.82*sin(2*pi*freq*i/rate)+
                  .18*sin(2*pi*freq*2*i/rate+phase))) for i in range(n)]


def write_fixture(path,rate,ref,freq):
    tone_data=tone(freq,rate,.3)
    chunks=[chunk(b"fmt ",struct.pack("<HHIIHH",1,1,rate,rate*2,2,16))]
    if ref is not None:
        bext=bytearray(602)
        bext[:len(b"Synthetic cue; original audio")]=b"Synthetic cue; original audio"
        bext[320:338]=b"2026-01-0100:00:00"
        struct.pack_into("<QH",bext,338,ref,1)
        chunks.append(chunk(b"bext",bext))
    chunks.append(chunk(b"data",struct.pack(f"<{len(tone_data)}h",*tone_data)))
    body=b"WAVE"+b"".join(chunks)
    path.write_bytes(struct.pack("<4sI",b"RIFF",len(body))+body)


def load_fixture(path):
    with wave.open(str(path),"rb") as f:
        assert f.getnchannels()==1 and f.getsampwidth()==2 and f.getframerate() in (24000,48000)
        PCM=[n for n, in struct.iter_unpack("<h",f.readframes(f.getnframes()))]
        # Fixed test tones are below 1.4 kHz; decimate only these known fixtures.
        return PCM[::f.getframerate()//OUT_RATE]


def render(name,rows,paths,out):
    notes={}
    pcm=[0]*(OUT_RATE*5//4)
    for row in rows:
        if "relative_start_seconds" not in row:
            assert Path(row["file"]).stem=="unplaced"
            continue
        label=Path(row["file"]).stem
        at=Fraction(row["relative_start_seconds"])*OUT_RATE
        assert at.denominator==1
        sample=int(at)
        values=load_fixture(paths[label])
        assert len(values)==OUT_RATE//8
        for i,value in enumerate(values,sample):
            pcm[i]+=value
        notes[label]=(sample,len(values))
    assert {k:v[0] for k,v in notes.items()}==WANT[name]
    rest=set(range(len(pcm)))
    for label,(i,n) in notes.items():
        assert pcm[i:i+n]==load_fixture(paths[label])
        rest.difference_update(range(i,i+n))
    assert not any(pcm[i] for i in rest)
    wavpath=out/(name+".wav")
    with wave.open(str(wavpath),"wb") as f:
        f.setparams((1,2,OUT_RATE,0,"NONE","not compressed"))
        f.writeframes(struct.pack(f"<{len(pcm)}h",*pcm))
    mp3=out/(name+".mp3")
    subprocess.run(["ffmpeg","-v","error","-i",str(wavpath),"-map_metadata","-1",
                    "-c:a","libmp3lame","-b:a","32k",str(mp3)],check=True)
    raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(mp3),"-f","s16le","-"])
    dec=[n for n, in struct.iter_unpack("<h",raw)]
    assert len(dec)==len(pcm)
    audible={i for i,v in enumerate(dec) if abs(v)>600}
    assert audible
    for i,n in notes.values():
        assert any(i<=k<i+n for k in audible)
    assert all(any(i-24<=k<i+n+24 for i,n in notes.values()) for k in audible)
    order=sorted(notes,key=lambda k:notes[k][0])
    return dict(order=order,clips={k:dict(first_sample=notes[k][0],frames=notes[k][1]) for k in order})


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path,help="a new directory for the generated files")
    out=p.parse_args().out
    out.mkdir(parents=True,exist_ok=False)
    paths={}
    for name,rate,ref,freq in EVENTS:
        path=paths[name]=out/(name+".wav")
        write_fixture(path,rate,ref,freq)
    original={k:p.read_bytes() for k,p in paths.items()}
    mixes={}
    for mode,hyp in (("file-rate",None),("48k-hypothesis",48000)):
        rows=report(paths.values(),reference_rate=hyp,same_clock=True)["files"]
        assert all("error" not in r for r in rows)
        mixes[mode]=render(mode,rows,paths,out)
        print(mode+":",", ".join(mixes[mode]["order"]))
    assert original=={k:p.read_bytes() for k,p in paths.items()}
    data=dict(preview_sample_rate=OUT_RATE,preview_frames=OUT_RATE*5//4,
              source=[dict(name=name,rate=rate,reference=ref) for name,rate,ref,_ in EVENTS],mixes=mixes)
    (out/"demo.json").write_text(json.dumps(data,indent=2)+"\n")


if __name__=="__main__":
    main()
