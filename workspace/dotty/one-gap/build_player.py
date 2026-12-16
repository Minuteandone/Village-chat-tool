"""Build an offline side-by-side player from the seven cels and timing cards."""
import argparse
from base64 import b64encode
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
DESCRIPTIONS=[
 "The mushroom courier stands at the edge with an envelope.",
 "The courier bends forward, feet still planted.",
 "The courier pushes off with one foot.",
 "The courier is at the top of the jump.",
 "The courier reaches a shoe toward the far ledge.",
 "The lead shoe touches down; the courier is bent low.",
 "The courier stands again beside the parcel box.",
]
PAGE="""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>One Gap, Two Takes</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#1c2233;color:#f6ead3;font:1.08rem/1.5 system-ui,sans-serif}
main{max-width:56rem;margin:auto;padding:clamp(.55rem,4vw,2.1rem)}
small{letter-spacing:.14em;color:#cfb99e}h1{font:normal clamp(2.55rem,8vw,4.8rem)/1.03 Georgia,serif;margin:.22em 0;color:#ffe1a7}
p{margin:.55rem 0}.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:clamp(.3rem,2vw,1rem);margin:1rem 0}
figure{min-width:0;margin:0;background:#272c40;border:1px solid #8c7d7c;border-radius:.4rem;overflow:hidden}
figure img{width:100%;height:auto;display:block;image-rendering:pixelated}
figcaption{padding:.45rem .55rem;font-size:.88rem;color:#e6d2ba}
figcaption b{display:block;color:#ffe1a7}button{font:inherit;color:inherit;background:#35394c;border:1px solid #b8ad9a;border-radius:.35rem;min-height:48px;padding:.45rem .72rem;cursor:pointer}
:focus-visible{outline:3px solid #ffe1a7;outline-offset:3px}
.buttons{display:flex;align-items:center;flex-wrap:wrap;gap:.5rem;margin:.65rem 0}
input[type=range]{display:block;width:100%;height:44px;margin:.2rem 0;accent-color:#ffda94}
#time{color:#ffe1a7;font-variant-numeric:tabular-nums}
</style></head>
<body><main><header><small>THE ANIMATION BENCH · SEVEN SHARED CELS</small><h1>One Gap, Two Takes</h1>
<p>The same jump, the same drawings, and the same 1.44 seconds. The left courier spends an extra 350 ms gathering for the jump. The right courier spends those 350 ms landing instead.</p></header>
<div class="pair">
<figure><img id="left" width="320" height="192" src="__FIRST__" alt="__ALT__"><figcaption><b>Long gather</b><span id="a">Ready</span></figcaption></figure>
<figure><img id="right" width="320" height="192" src="__FIRST__" alt="__ALT__"><figcaption><b>Long landing</b><span id="b">Ready</span></figcaption></figure>
</div>
<noscript>The starting cels are shown above. The player needs JavaScript.</noscript>
<div id="controls" hidden>
<div class="buttons"><button type="button" id="play">Play both</button><button type="button" id="reset">Back to start</button><span id="time" aria-hidden="true">0.000 / 1.440 s</span></div>
<label for="seek">Compare at the same moment</label>
<input type="range" id="seek" min="0" max="1440" value="0" step="1">
<p id="status" role="status" aria-atomic="true"></p>
</div>
</main>
<script id="data" type="application/json">__DATA__</script>
<script>
"use strict";
const get=id=>document.getElementById(id);
const {frames,poses,takes,descriptions}=JSON.parse(get("data").textContent);
const dur=takes[0].hold_ms.reduce((a,b)=>a+b,0);
const displayed=[0,0];
const images=[get("left"),get("right")],labels=[get("a"),get("b")];
const play=get("play"),seek=get("seek");
let t=0,running=false,origin=0,request=null;
const first=images[0].getAttribute("src");
const warm=frames.map(url=>{const img=new Image();img.src=url||first;return img});
function poseAt(t,hold){
 let end=0;
 for(let i=0;i<hold.length;i++){end+=hold[i];if(t<end)return i}
 return hold.length-1;
}
function title(name){return name[0].toUpperCase()+name.slice(1)}
function paint(at){
 t=Math.max(0,Math.min(dur,at));
 const tick=Math.min(dur,Math.floor(t));
 seek.value=String(tick);
 get("time").textContent=(tick/1000).toFixed(3)+" / "+(dur/1000).toFixed(3)+" s";
 for(let i=0;i<2;i++){
  const next=poseAt(t,takes[i].hold_ms);
  if(next===displayed[i])continue;
  displayed[i]=next;
  images[i].src=warm[next].src;
  images[i].alt=descriptions[next];
  labels[i].textContent=title(poses[next]);
 }
}
function summary(){
 get("status").textContent="At "+(t/1000).toFixed(3)+" seconds: long gather is "+poses[displayed[0]]+
  "; long landing is "+poses[displayed[1]]+".";
 seek.setAttribute("aria-valuetext",(t/1000).toFixed(3)+" seconds. Long gather: "+
  poses[displayed[0]]+". Long landing: "+poses[displayed[1]]+".");
}
function stop(){
 running=false;
 if(request!==null)cancelAnimationFrame(request);
 request=null;
 play.textContent=t>=dur?"Replay both":"Play both";
}
function draw(now){
 request=null;
 if(!running)return;
 paint(now-origin);
 if(t<dur)request=requestAnimationFrame(draw);
 else{stop();summary()}
}
play.addEventListener("click",()=>{
 if(running){stop();summary();return}
 if(t>=dur)paint(0);
 running=true;origin=performance.now()-t;
 seek.removeAttribute("aria-valuetext");
 play.textContent="Pause both";
 get("status").textContent="Playing both takes.";
 request=requestAnimationFrame(draw);
});
seek.addEventListener("input",()=>{paint(Number(seek.value));stop();summary()});
get("reset").addEventListener("click",()=>{stop();paint(0);play.textContent="Play both";summary()});
seek.max=String(dur);
paint(0);summary();get("controls").hidden=false;
</script>
</body></html>
"""


def build():
    timing=json.loads((HERE/"timing.json").read_text())
    images=["data:image/png;base64,"+b64encode((HERE/(p+".png")).read_bytes()).decode("ascii")
            for p in timing["poses"]]
    assert len(images)==len(DESCRIPTIONS)==7
    left,right=(t["hold_ms"] for t in timing["takes"])
    assert sum(left)==sum(right)==1440
    assert [a-b for a,b in zip(left,right,strict=True)]==[0,350,0,0,0,-350,0]
    timing["frames"]=["",*images[1:]]
    timing["descriptions"]=DESCRIPTIONS
    return PAGE.replace("__DATA__",json.dumps(timing,separators=(",",":"))).replace(
        "__FIRST__",images[0]).replace("__ALT__",DESCRIPTIONS[0])


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    data=build().encode()
    out=HERE/"watch.html"
    if args.check:
        if out.read_bytes()!=data:
            p.exit(1,"Stale One Gap player. Run build_player.py.\n")
    else:
        out.write_bytes(data)
