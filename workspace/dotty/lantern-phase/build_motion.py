"""Build the offline viewer from the unfiltered GPT Paint PNG."""
import argparse
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path
from struct import unpack
from zlib import decompress

HERE=Path(__file__).resolve().parent
PAGE="""<!doctype html><html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lantern Phase: Move the Light</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#182327;color:#f3e9d1;font:1rem/1.5 system-ui,sans-serif}
main{max-width:45rem;margin:auto;padding:clamp(.7rem,4vw,2rem)}
small{letter-spacing:.14em;color:#afc6bd}h1{font:normal clamp(2.55rem,8vw,4.5rem)/1 Georgia,serif;color:#ffd690;margin:.25em 0}
p{margin:.55rem 0}.compare{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.6rem;margin:1rem 0}
figure{margin:0;min-width:0;border:1px solid #799183;border-radius:.35rem;overflow:hidden;background:#263636}
canvas{display:block;width:100%;height:auto;image-rendering:pixelated}
figcaption{padding:.5rem .55rem;color:#ffe1a9;font-weight:600}
.axes{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.6rem}
input[type=range]{display:block;width:100%;height:44px;margin:.2rem 0;accent-color:#ffd690}
button{min-height:48px;padding:.42rem .72rem;font:inherit;color:inherit;background:#304642;border:1px solid #93a79a;border-radius:.35rem;cursor:pointer}
button[aria-disabled=true]{color:#b7c8bb;background:#233330;cursor:default}
.actions{display:flex;flex-wrap:wrap;gap:.45rem;margin:.5rem 0}.check{display:flex;align-items:center;gap:.5rem;min-height:44px}.check input{width:1.2rem;height:1.2rem;accent-color:#ed719a}
:focus-visible{outline:3px solid #ffd690;outline-offset:2px}#status{color:#e6d7b8}
canvas{cursor:crosshair}h2{font-size:1.3rem;color:#ffe1a9;margin:1.1rem 0 .4rem}
.loupe{border-top:1px solid #7b9188;margin-top:1rem;padding-top:.2rem}
.picker{display:flex;align-items:end;gap:.5rem;flex-wrap:wrap}
input[type=number]{display:block;width:5rem;min-height:48px;padding:.4rem;color:inherit;background:#263636;border:1px solid #93a79a;border-radius:.35rem;font:inherit}
.neighborhood{display:grid;grid-template-columns:repeat(5,1fr);max-width:10rem;padding:.3rem;gap:2px;margin:.25rem auto}
.dot{aspect-ratio:1;background:#1b252d}.dot.on{background:#ffd690}.dot.void{opacity:.24}
.dot.center{outline:2px solid #ed719a;outline-offset:-2px}
#pixel-report{color:#e6d7b8}
</style></head>
<body><main><header><small>THE PIXEL BENCH · 4×4 SCREEN</small><h1>Lantern Phase</h1>
<p>Move both lanterns together. On the left, the gold pattern moves with the lantern. On the right, the lantern moves through a grid that stays put.</p></header>
<noscript>The interactive lanterns need JavaScript.</noscript>
<div id="app" hidden>
<div class="compare">
<figure><canvas id="ride" width="72" height="72" role="img" aria-label="Lantern with grid moving along with it"></canvas><figcaption>Grid moves with lantern</figcaption></figure>
<figure><canvas id="fixed" width="72" height="72" role="img" aria-label="Lantern moving through a fixed grid"></canvas><figcaption>Grid stays fixed</figcaption></figure>
</div>
<div class="axes">
<label>Horizontal offset<input type="range" id="x" min="-7" max="7" value="0" step="1"></label>
<label>Vertical offset<input type="range" id="y" min="-7" max="7" value="0" step="1"></label>
</div>
<div class="actions" role="group" aria-label="Move one pixel">
<button type="button" id="left" aria-label="Move left one pixel">←</button>
<button type="button" id="right" aria-label="Move right one pixel">→</button>
<button type="button" id="up" aria-label="Move up one pixel">↑</button>
<button type="button" id="down" aria-label="Move down one pixel">↓</button>
<button type="button" id="reset">Back to origin</button>
</div>
<label class="check"><input id="diff" type="checkbox">Mark changed pixels in pink</label>
<p id="status" role="status" aria-atomic="true"></p>
<section class="loupe" aria-labelledby="loupe-title">
<h2 id="loupe-title">Pixel loupe</h2>
<p>Tap a lantern pixel, enter its local coordinates, or jump to the next changed pixel. The outline marks the same source pixel in both grids.</p>
<div class="picker">
<label>Local x<input type="number" id="px" min="0" max="55" step="1" value="28"></label>
<label>Local y<input type="number" id="py" min="0" max="55" step="1" value="28"></label>
<button type="button" id="find">Find next changed pixel</button>
</div>
<div class="compare" aria-hidden="true">
<figure><div id="close-ride" class="neighborhood"></div><figcaption>Moving grid, 5×5</figcaption></figure>
<figure><div id="close-fixed" class="neighborhood"></div><figcaption>Fixed grid, 5×5</figcaption></figure>
</div>
<p id="pixel-report" role="status" aria-atomic="true"></p>
</section>
<details><summary>What counts as a changed pixel?</summary><p>We compare corresponding spots on the lantern, not their screen coordinates. Moving a gold dot without changing its place on the lantern does not count. Both patterns line up again after a multiple of four pixels on each axis.</p></details>
</div>
</main>
<script id="mask" type="application/json">__MASK__</script>
<script>
"use strict";
const get=id=>document.getElementById(id);
const gray=Uint8Array.from(atob(JSON.parse(get("mask").textContent)),c=>c.charCodeAt(0));
const width=56,height=56,world=72,margin=8;
const grid=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]];
const dark=[27,37,45,255],gold=[255,214,144,255],pink=[237,113,154,255];
const axes=[get("x"),get("y")], diff=get("diff");
const steps={left:[-1,0],right:[1,0],up:[0,-1],down:[0,1]};
let x=0,y=0,px=28,py=28;
function threshold(i,dx,dy){
 return 8+16*grid[((i/width|0)+dy)&3][((i%width)+dx)&3];
}
function phase(dx,dy){return gray.map((v,i)=>Number(v>=threshold(i,dx,dy)))}
function facts(i,dx,dy){
 const shade=gray[i],ride=threshold(i,0,0),fixed=threshold(i,dx,dy);
 return {shade,ride,fixed,onRide:shade>=ride,onFixed:shade>=fixed};
}
const base=phase(0,0);
const baseLit=base.reduce((a,b)=>a+b,0);
function view(canvas,dx,dy,bits,highlight){
 const ctx=canvas.getContext("2d");
 const pixels=ctx.createImageData(world,world);
 for(let i=0;i<world*world;i++)pixels.data.set(dark,4*i);
 for(let i=0;i<width*height;i++){
  const off=4*((margin+dy+(i/width|0))*world+margin+dx+i%width);
  if(highlight&&bits[i]!==base[i])pixels.data.set(pink,off);
  else if(bits[i])pixels.data.set(gold,off);
 }
 ctx.putImageData(pixels,0,0);
}
function neighborhood(bits){
 let out="";
 for(let j=-2;j<=2;j++)for(let i=-2;i<=2;i++){
  const a=px+i,b=py+j,inside=a>=0&&a<width&&b>=0&&b<height;
  const classes=["dot"];
  if(!inside)classes.push("void");
  else if(bits[b*width+a])classes.push("on");
  if(i===0&&j===0)classes.push("center");
  out+='<span class="'+classes.join(" ")+'"></span>';
 }
 return out;
}
function updateLoupe(active=phase(x,y),changed=active.some((v,i)=>v!==base[i])){
 const f=facts(py*width+px,x,y);
 get("close-ride").innerHTML=neighborhood(base);
 get("close-fixed").innerHTML=neighborhood(active);
 get("find").setAttribute("aria-disabled",String(!changed));
 const state=on=>on?"gold":"dark";
 const text="Local pixel ("+px+", "+py+"). Brightness "+f.shade+
   ". Moving grid threshold "+f.ride+": "+state(f.onRide)+
   ". Fixed grid threshold "+f.fixed+": "+state(f.onFixed)+
   ". "+(f.onRide!==f.onFixed?"The threshold moved across the same brightness.":"The pixel stayed the same.");
 if(get("pixel-report").textContent!==text)get("pixel-report").textContent=text;
}
function probe(a,b){
 px=Number.isFinite(a)?Math.min(width-1,Math.max(0,Math.round(a))):0;
 py=Number.isFinite(b)?Math.min(height-1,Math.max(0,Math.round(b))):0;
 get("px").value=String(px);get("py").value=String(py);updateLoupe();
}
function render(){
 const active=phase(x,y);
 let changed=0,lit=0;
 for(let i=0;i<active.length;i++){changed+=active[i]!==base[i];lit+=active[i]}
 view(get("ride"),x,y,base,false);
 view(get("fixed"),x,y,active,diff.checked);
 const text="Offset "+x+" horizontal, "+y+" vertical. Moving grid: "+baseLit+
   " gold pixels, 0 local changes. Fixed grid: "+lit+" gold pixels, "+changed+" local changes.";
 if(get("status").textContent!==text)get("status").textContent=text;
 updateLoupe(active,changed!==0);
 for(const [id,[dx,dy]] of Object.entries(steps)){
  get(id).setAttribute("aria-disabled",String(Math.abs(x+dx)>7||Math.abs(y+dy)>7));
 }
}
function clamp(n){return Number.isFinite(n)?Math.max(-7,Math.min(7,Math.round(n))):0}
function go(dx,dy){
 x=clamp(dx);y=clamp(dy);axes[0].value=String(x);axes[1].value=String(y);render();
}
for(const a of axes)a.addEventListener("input",()=>go(Number(axes[0].value),Number(axes[1].value)));
for(const [id,[dx,dy]] of Object.entries(steps))get(id).addEventListener("click",()=>{
 if(Math.abs(x+dx)<=7&&Math.abs(y+dy)<=7)go(x+dx,y+dy);
});
get("reset").addEventListener("click",()=>go(0,0));
diff.addEventListener("change",render);
for(const id of ["px","py"])
 get(id).addEventListener("change",()=>probe(Number(get("px").value),Number(get("py").value)));
for(const id of ["ride","fixed"])get(id).addEventListener("click",e=>{
 const box=get(id).getBoundingClientRect();
 if(!box.width||!box.height)return;
 const a=Math.floor(world*(e.clientX-box.left)/box.width)-margin-x;
 const b=Math.floor(world*(e.clientY-box.top)/box.height)-margin-y;
 if(a>=0&&a<width&&b>=0&&b<height)probe(a,b);
});
get("find").addEventListener("click",()=>{
 const bits=phase(x,y),start=py*width+px;
 for(let step=1;step<=bits.length;step++){
  const i=(start+step)%bits.length;
  if(bits[i]!==base[i]){probe(i%width,i/width|0);break}
 }
});
get("px").value=String(px);get("py").value=String(py);
render();
get("app").hidden=false;
</script>
</body></html>
"""


def mask():
    png=(HERE/"lantern-gray.png").read_bytes()
    assert png[:8]==b"\x89PNG\r\n\x1a\n"
    assert unpack(">IIBBBBB",png[16:29])==(56,56,8,6,0,0,0)
    i=8
    chunks=[]
    while i<len(png):
        n=int.from_bytes(png[i:i+4],"big")
        if png[i+4:i+8]==b"IDAT":
            chunks.append(png[i+8:i+8+n])
        i+=12+n
    pixels=decompress(b"".join(chunks))
    assert len(pixels)==56*225
    assert pixels[::225]==bytes(56), "Expected an unfiltered GPT Paint PNG"
    rgba=b"".join(pixels[i+1:i+225] for i in range(0,len(pixels),225))
    assert all(r==g==b and a==255 for r,g,b,a in zip(rgba[::4],rgba[1::4],rgba[2::4],rgba[3::4]))
    data=rgba[::4]
    assert sha256(data).hexdigest()==json.loads((HERE/"phases.json").read_text())["mask_sha256"]
    return data


def build():
    return PAGE.replace("__MASK__",json.dumps(b64encode(mask()).decode("ascii")))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    out=HERE/"motion.html"
    data=build().encode()
    if args.check:
        if out.read_bytes()!=data:
            p.exit(1,"Stale Lantern Phase viewer. Run build_motion.py.\n")
    else:
        out.write_bytes(data)
