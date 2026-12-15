"""Register explicitly matched sprite atlas frames in a layered GPT Paint file."""
import argparse
import json
import struct
from pathlib import Path
from image_tools import decode_png
from studio import Canvas

MAX_PIXELS=2_000_000
FIELDS={"name","sheet","rect","rotation","source","trim","pivot"}


def integers(value,n,key):
    if not isinstance(value,list) or len(value)!=n or any(type(x) is not int for x in value):
        raise ValueError(f"{key} needs {n} integers.")
    return value


def load_specs(source):
    def no_duplicates(pairs):
        obj={}
        for k,v in pairs:
            if k in obj:
                raise ValueError(f"Duplicate JSON field: {k}.")
            obj[k]=v
        return obj
    data=json.loads(source.read_text(),object_pairs_hook=no_duplicates)
    if not isinstance(data,dict) or set(data)!={"layers"}:
        raise ValueError("Expected one top-level layers list.")
    specs=data["layers"]
    if not isinstance(specs,list) or not 1<=len(specs)<=16:
        raise ValueError("Supply between one and 16 layers, original first.")
    return specs


def plan(specs,sheets):
    names=set()
    layers=[]
    bounds=[]
    for spec in specs:
        if not isinstance(spec,dict) or set(spec)!=FIELDS:
            raise ValueError("A layer needs name, sheet, rect, rotation, source, trim and pivot.")
        name=spec["name"]
        if not isinstance(name,str) or not name.strip() or name in names:
            raise ValueError("Layer names must be nonempty and distinct.")
        names.add(name)
        sw,sh,pixels=sheets(spec["sheet"])
        x,y,w,h=integers(spec["rect"],4,"rect")
        a,b=integers(spec["source"],2,"source")
        dx,dy=integers(spec["trim"],2,"trim")
        px,py=integers(spec["pivot"],2,"pivot")
        rotation=spec["rotation"]
        if rotation not in ("none","cw"):
            raise ValueError(f"{name}: rotation must be 'none' or 'cw'.")
        if not (w>0 and h>0 and 0<=x<=sw-w and 0<=y<=sh-h):
            raise ValueError(f"{name}: stored rectangle outside sheet.")
        tw,th=(w,h) if rotation=="none" else (h,w)
        if not (0<=dx<=a-tw and 0<=dy<=b-th):
            raise ValueError(f"{name}: unrotated pixels exceed untrimmed source.")
        if not (0<=px<=a and 0<=py<=b):
            raise ValueError(f"{name}: pivot outside source canvas.")
        layers.append((name,sw,pixels,x,y,tw,th,rotation,dx-px,dy-py))
        bounds.append((-px,-py,a-px,b-py))
    left=min(z[0] for z in bounds); top=min(z[1] for z in bounds)
    width=max(z[2] for z in bounds)-left; height=max(z[3] for z in bounds)-top
    if width*height*len(layers)>MAX_PIXELS:
        raise ValueError("Layer stack exceeds the pixel budget.")
    return (width,height),(-left,-top),layers


def assemble(specs,sheets):
    (width,height),(ax,ay),layers=plan(specs,sheets)
    canvas=Canvas(width,height,"#0000")
    canvas.layers[0]["name"]=layers[0][0]
    report=dict(size=[width,height],pivot=[ax,ay],layers=[])
    for i,(name,sw,src,x,y,w,h,rotation,dx,dy) in enumerate(layers):
        if i:
            canvas.add_layer(name)
            canvas.configure(visible=False)
        u,v=ax+dx,ay+dy
        dst=canvas.pixels
        for j in range(h):
            for k in range(w):
                sx,sy=(k,j) if rotation=="none" else (h-1-j,k)
                a=4*((y+sy)*sw+x+sx)
                b=4*((v+j)*width+u+k)
                dst[b:b+4]=src[a:a+4]
        report["layers"].append(dict(name=name,restored_rect=[u,v,w,h],visible=i==0))
    canvas.active=0
    return canvas,report


def build(manifest,out):
    root=manifest.resolve().parent
    cache={}
    decoded_pixels=0
    def sheets(name):
        nonlocal decoded_pixels
        if not isinstance(name,str) or not name or Path(name).is_absolute():
            raise ValueError("Use a relative sheet path.")
        path=(root/name).resolve()
        if not path.is_relative_to(root):
            raise ValueError("Sheet must stay within the manifest directory.")
        if path not in cache:
            if path.stat().st_size>16_000_000:
                raise ValueError("PNG exceeds the input size budget.")
            with path.open("rb") as f:
                prefix=f.read(24)
            if len(prefix)!=24 or prefix[:16]!=b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR":
                raise ValueError("Expected a PNG sheet with an IHDR header.")
            width,height=struct.unpack_from(">II",prefix,16)
            pixels=width*height
            if not (0<pixels<=4_000_000 and decoded_pixels+pixels<=8_000_000):
                raise ValueError("PNG sheets exceed the decoded pixel budget.")
            cache[path]=decode_png(path)
            decoded_pixels+=pixels
        return cache[path]
    canvas,report=assemble(load_specs(manifest),sheets)
    out.mkdir(parents=True,exist_ok=False)
    path=out/"stack.gpaint"
    canvas.save(path)
    loaded=Canvas.load(path)
    assert loaded.render()==canvas.render()
    assert all(a["pixels"]==b["pixels"] and a["visible"]==b["visible"]
               for a,b in zip(canvas.layers,loaded.layers))
    (out/"alignment.json").write_text(json.dumps(report,indent=2)+"\n")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest",type=Path)
    p.add_argument("out",type=Path,help="new output directory")
    a=p.parse_args()
    try:
        build(a.manifest,a.out)
    except (OSError,ValueError) as e:
        p.exit(1,f"{e}\n")
