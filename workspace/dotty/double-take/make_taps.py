"""Render Double Take: GPT Studio makes one tap, copied without variation."""
import argparse
import cmath
from pathlib import Path
import struct
import subprocess
import tempfile
import wave

from search import search

RATE, TICK, LEAD, TAP, LENGTH = 24000, 3840, 2880, 1920, 48960


def stamp(root):
    from studio import Project
    p=Project(120,RATE,1,"Double Take wood tap")
    p.settings(master=.84)
    p.instrument("Wood","marimba",oscillators=[
        {"wave":"sine","gain":.78}, {"wave":"sine","ratio":2.71,"gain":.25},
        {"wave":"sine","ratio":4.03,"gain":.13}],adsr=[.001,.025,.03,.024])
    p.track("Tap","Wood")
    p.melody("Tap","C5:0.08",at=0,velocity=.85)
    wav=root/"stamp.wav"
    p.wav(wav,tail=.12)
    with wave.open(str(wav),"rb") as r:
        assert (r.getframerate(),r.getnchannels(),r.getsampwidth())==(RATE,2,2)
        stereo=list(struct.iter_unpack("<hh",r.readframes(r.getnframes())))
    assert all(a==b for a,b in stereo), "Tap was not centred"
    assert not any(a for a,_ in stereo[TAP:]), "Clipped the tap tail"
    mono=[a for a,_ in stereo[:TAP]]
    assert len(mono)==TAP and 4000<max(map(abs,mono))<30000
    return mono


def verify_export(streams, grids, tap):
    for by in streams:
        assert len(by)==LENGTH*2
    tones=[tuple(i[0] / 32768 for i in struct.iter_unpack("<h",by)) for by in streams]
    assert tones[0]!=tones[1]
    for pcm,grid in zip(tones,grids):
        detected=[]
        for k in range(12):
            first=LEAD+k*TICK
            segment=pcm[first:first+TICK]
            if any(segment):
                detected.append(k)
                assert segment[:TAP]==tuple(x/32768 for x in tap)
                assert not any(segment[TAP:])
        assert tuple(detected)==tuple(grid)
        assert not any(pcm[:LEAD])
    powers, difference, varying = 0.0,0.0,False
    for hz in (0,43,97,139,199,261,523,601,887,1549,2197,3337,4601,5957,7993,10501):
        a,b=(sum(v*cmath.exp(-2j*cmath.pi*hz*n/RATE) for n,v in enumerate(pcm) if v)
                 for pcm in tones)
        powers=max(powers,abs(a)**2,abs(b)**2)
        difference=max(difference,abs(abs(a)**2-abs(b)**2))
        varying=varying or abs(a-b)>.1
    assert powers>1 and difference/powers<1e-10 and varying
    return difference/powers


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    span,_,pairs=search()
    assert span==11 and len(pairs)==1
    grids=pairs[0]
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)
        tap=stamp(root)
        streams=[]
        for title,grid in zip(("three-first","two-first"),grids):
            pcm=[0]*LENGTH
            for slot in grid:
                base=LEAD+slot*TICK
                pcm[base:base+TAP]=tap
            raw=struct.pack("<"+"h"*len(pcm),*pcm)
            wav=root/(title+".wav")
            with wave.open(str(wav),"wb") as w:
                w.setparams((1,2,RATE,0,"NONE","not compressed"))
                w.writeframes(raw)
            output=out/(title+".flac")
            subprocess.run(["ffmpeg","-v","error","-nostdin","-y","-i",str(wav),
                            "-map_metadata","-1","-c:a","flac",str(output)],check=True)
            decoded=subprocess.check_output(["ffmpeg","-v","error","-nostdin","-i",
                                             str(output),"-f","s16le","-"])
            if decoded!=raw:
                raise AssertionError("FLAC export changed PCM")
            streams.append(decoded)
        error=verify_export(streams,grids,tap)
        print(f"Both {LENGTH/RATE:.2f} s, 6 exact taps each, maximum normalized power error {error:.2g}; phases differ.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    build(p.parse_args().out)
