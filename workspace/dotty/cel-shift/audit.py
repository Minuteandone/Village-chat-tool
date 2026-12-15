"""Read PNG cels and tell exact integer shifts from pixel changes."""
import argparse
from dataclasses import dataclass
import json
from pathlib import Path
from struct import error as StructError
from zlib import error as ZlibError


@dataclass(frozen=True)
class Cel:
    width: int
    height: int
    rgba: bytes
    rect: tuple | None
    alpha_shape: bytes
    ink: bytes
    coverage: int


def cel(width, height, rgba):
    if width<=0 or height<=0 or len(rgba)!=width*height*4:
        raise ValueError("Invalid RGBA raster dimensions")
    rgba=bytearray(rgba)
    left,top,right,bottom=width,height,-1,-1
    coverage=0
    for i,a in enumerate(rgba[3::4]):
        if not a:
            rgba[4*i:4*i+3]=b"\0\0\0"
            continue
        y,x=divmod(i,width)
        left=min(left,x); right=max(right,x)
        top=min(top,y); bottom=max(bottom,y)
        coverage+=1
    rect=None
    crop=b""
    if coverage:
        rect=(left,top,right+1,bottom+1)
        crop=b"".join(rgba[4*(y*width+left):4*(y*width+right+1)]
                      for y in range(top,bottom+1))
    return Cel(width,height,bytes(rgba),rect,crop[3::4],crop,coverage)


def compare(a,b):
    if (a.width,a.height)!=(b.width,b.height):
        raise ValueError("The canvas size changed; export both cels at the same size")
    same_origin_changes=sum(a.rgba[i:i+4]!=b.rgba[i:i+4] for i in range(0,len(a.rgba),4))
    delta=None
    same_alpha=0
    if a.rect is None or b.rect is None:
        kind=("blank" if a.rect is None and b.rect is None else
              "appeared" if a.rect is None else "vanished")
    else:
        dx,dy=b.rect[0]-a.rect[0],b.rect[1]-a.rect[1]
        aw,ah=a.rect[2]-a.rect[0],a.rect[3]-a.rect[1]
        bw,bh=b.rect[2]-b.rect[0],b.rect[3]-b.rect[1]
        if (aw,ah)!=(bw,bh) or a.alpha_shape!=b.alpha_shape:
            kind="alpha edit"
        else:
            delta=(dx,dy)
            same_alpha=sum(a.ink[i:i+3]!=b.ink[i:i+3] for i in range(0,len(a.ink),4))
            if not same_alpha:
                kind="shift" if delta!=(0,0) else "same"
            else:
                kind="shift and repaint" if delta!=(0,0) else "repaint"
    return dict(kind=kind,delta=delta,changed_rgba_at_canvas=same_origin_changes,
                changed_rgb_after_alpha_alignment=same_alpha if delta is not None else None,
                from_box=a.rect,to_box=b.rect,visible_before=a.coverage,visible_after=b.coverage)


def read(path):
    try:
        from image_tools import decode_png
    except ImportError as exc:
        raise ValueError("Set PYTHONPATH to the GPT Paint source directory (image_tools.py)") from exc
    try:
        return cel(*decode_png(path))
    except (OSError,ValueError,KeyError,IndexError,StructError,ZlibError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def audit(files):
    frames=iter(files)
    prev=next(frames)
    a=read(prev)
    result=[]
    for path in frames:
        b=read(path)
        try:
            result.append(dict(source=prev.name,target=path.name,**compare(a,b)))
        except ValueError as exc:
            raise ValueError(f"{prev.name} → {path.name}: {exc}") from exc
        prev,a=path,b
    return dict(canvas=[a.width,a.height],transitions=result)


def main(argv=None):
    pa=argparse.ArgumentParser(description=__doc__)
    pa.add_argument("cels",nargs="+",type=Path,help="PNG files in playback order, or one directory")
    pa.add_argument("--json",action="store_true",help="emit a machine-readable report")
    args=pa.parse_args(argv)
    paths=args.cels
    if len(paths)==1 and paths[0].is_dir():
        paths=sorted(p for p in paths[0].iterdir() if p.is_file() and p.suffix.lower()==".png")
    if len(paths)<2 or any(p.suffix.lower()!=".png" for p in paths):
        pa.error("give at least two PNGs or a directory with at least two PNGs")
    try:
        report=audit(paths)
    except ValueError as exc:
        pa.error(str(exc))
    if args.json:
        print(json.dumps(report,indent=2))
    else:
        print(f'{report["canvas"][0]}×{report["canvas"][1]} pixels')
        for e in report["transitions"]:
            shift="" if e["delta"] is None else f' ({e["delta"][0]:+d}, {e["delta"][1]:+d})'
            colors="" if not e["changed_rgb_after_alpha_alignment"] else f'; {e["changed_rgb_after_alpha_alignment"]} recolored'
            print(f'{e["source"]} → {e["target"]}: {e["kind"]}{shift}{colors}; {e["changed_rgba_at_canvas"]} canvas pixels differ')


if __name__=="__main__":
    main()
