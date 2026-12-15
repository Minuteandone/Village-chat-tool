"""Read WAV sample counts and BWF time references without reading PCM payloads."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import struct


class InvalidWave(ValueError):
    pass


def parse(f, size):
    head=f.read(12)
    if len(head)!=12 or head[:4]!=b"RIFF" or head[8:]!=b"WAVE":
        raise InvalidWave("Expected little-endian RIFF/WAVE (not RF64).")
    end=8+struct.unpack_from("<I",head,4)[0]
    if not 12<=end<=size:
        raise InvalidWave("RIFF size exceeds the file or omits its WAVE type.")
    fields={}
    pos=12
    while pos<end:
        if end-pos<8:
            raise InvalidWave("Incomplete chunk header.")
        f.seek(pos)
        name,n=struct.unpack("<4sI",f.read(8))
        payload=pos+8
        pos=payload+n+(n&1)
        if pos>end:
            raise InvalidWave("Chunk payload or padding exceeds the RIFF boundary.")
        if name not in (b"fmt ",b"data",b"bext"):
            continue
        if name in fields:
            raise InvalidWave("Repeated "+name.decode("ascii").strip()+" chunk.")
        if name==b"fmt ":
            if n<16:
                raise InvalidWave("Incomplete fmt chunk.")
            tag,channels,rate,byterate,align,bits=struct.unpack("<HHIIHH",f.read(16))
            if tag not in (1,3) or bits not in ((8,16,24,32) if tag==1 else (32,64)):
                raise InvalidWave("Expected basic PCM or IEEE-float WAV.")
            if channels<1 or rate<1 or align!=channels*(bits//8) or byterate!=align*rate:
                raise InvalidWave("Inconsistent WAV rate or frame size.")
            fields[name]=(tag,channels,rate,align,bits)
        elif name==b"bext":
            if n<602:
                raise InvalidWave("Incomplete bext fixed fields.")
            f.seek(payload+320)
            date=f.read(10).decode("ascii",errors="replace").rstrip("\x00 ")
            time=f.read(8).decode("ascii",errors="replace").rstrip("\x00 ")
            lo,hi,version=struct.unpack("<IIH",f.read(10))
            fields[name]=dict(time_reference_samples=(hi<<32)|lo,version=version,
                              origination_date=date or None,origination_time=time or None)
        else:
            fields[name]=n
    if b"fmt " not in fields or b"data" not in fields:
        raise InvalidWave("Missing fmt or data chunk.")
    tag,channels,rate,align,bits=fields[b"fmt "]
    frames,partial=divmod(fields[b"data"],align)
    if partial:
        raise InvalidWave("Audio data ends in a partial sample frame.")
    return dict(format="PCM" if tag==1 else "IEEE float",channels=channels,
                file_sample_rate=rate,bits_per_sample=bits,frames=frames,
                duration_seconds=str(Fraction(frames,rate)),bext=fields.get(b"bext"),
                trailing_bytes=size-end)


def inspect(path,reference_rate=None):
    with path.open("rb") as f:
        size=f.seek(0,2)
        f.seek(0)
        row=parse(f,size)
    row["file"]=str(path)
    if row["bext"] is not None:
        samples=row["bext"]["time_reference_samples"]
        row["bext"]["seconds_at_file_rate"]=str(Fraction(samples,row["file_sample_rate"]))
        if reference_rate is not None:
            row["bext"]["hypothesis_rate"]=reference_rate
            row["bext"]["seconds_at_hypothesis_rate"]=str(Fraction(samples,reference_rate))
    return row


def report(paths,reference_rate=None,same_clock=False):
    rows=[]
    for path in paths:
        try:
            rows.append(inspect(path,reference_rate))
        except (OSError,ValueError,struct.error) as exc:
            rows.append(dict(file=str(path),error=str(exc)))
    result=dict(files=rows)
    if same_clock:
        usable=[r for r in rows if r.get("bext") is not None]
        if usable:
            key="seconds_at_file_rate" if reference_rate is None else "seconds_at_hypothesis_rate"
            anchor=min(Fraction(r["bext"][key]) for r in usable)
            result["assumed_shared_clock"]={
                "basis":"file sample rates" if reference_rate is None else f"explicit {reference_rate} Hz hypothesis",
                "anchor_seconds":str(anchor)}
            for r in usable:
                offset=Fraction(r["bext"][key])-anchor
                r["relative_start_seconds"]=str(offset)
                r["relative_end_seconds"]=str(offset+Fraction(r["duration_seconds"]))
        else:
            result["assumed_shared_clock"]=None
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("wav",type=Path,nargs="+")
    p.add_argument("--reference-rate",type=int,help="Also show a hypothetical original clock in Hz.")
    p.add_argument("--same-clock",action="store_true",help="Show offsets assuming all time references share one origin.")
    args=p.parse_args()
    if args.reference_rate is not None and args.reference_rate<1:
        p.error("reference rate must be positive")
    data=report(args.wav,args.reference_rate,args.same_clock)
    print(json.dumps(data,indent=2))
    return int(any("error" in r for r in data["files"]))


if __name__=="__main__":
    raise SystemExit(main())
